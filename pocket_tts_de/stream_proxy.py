#!/usr/bin/env python3
"""Wyoming text-streaming front for the Pocket TTS server.

The upstream server streams its audio but takes text only as one complete
`synthesize` event (supports_synthesize_streaming=false). This proxy listens on
the public port, advertises text streaming, and turns a text stream
(synthesize-start / synthesize-chunk ... / synthesize / synthesize-stop) into
one upstream `synthesize` per sentence as soon as the sentence is complete. The
audio of all sentences goes back as one stream: a single audio-start, the
chunks, a single audio-stop, then synthesize-stopped. Everything else
(describe, plain synthesize) is passed through unchanged.

Only the Python standard library is used.
"""
import array
import asyncio
import json
import logging
import math
import os
import re
import sys

LISTEN_PORT = int(os.environ.get("PROXY_PORT", "10204"))
UPSTREAM = ("127.0.0.1", int(os.environ.get("UPSTREAM_PORT", "10205")))
# A sentence ends at . ! ? ; or a line break when whitespace follows; "22:28" and
# "21,3" stay whole. Very short pieces wait for more text (better prosody).
SENTENCE_END = re.compile(r"[.!?;]+[\"'»“”)]*\s+|\n+")
MIN_CHARS = int(os.environ.get("PROXY_MIN_CHARS", "12"))
# Pocket TTS speaks quietly (about -31 LUFS, peaks near -11 dBFS) while music is
# mastered at -8 to -14 LUFS. Every audio chunk gets this gain; a soft limiter
# above LIMIT_AT of full scale keeps the peaks from clipping.
VOLUME_DB = float(os.environ.get("PROXY_VOLUME_DB", "0"))
GAIN = 10 ** (VOLUME_DB / 20)
LIMIT_AT = 0.75
CEILING = 0.9  # about -1 dBFS: room for the peaks between samples
FADE_SECONDS = float(os.environ.get("PROXY_FADE_SECONDS", "0.1"))
FADE_IN_SECONDS = float(os.environ.get("PROXY_FADE_IN_SECONDS", "0.06"))

log = logging.getLogger("stream_proxy")


def _limited(x):
    """x (gain applied, full scale = 1.0) bent smoothly under CEILING above LIMIT_AT."""
    m = abs(x)
    if m <= LIMIT_AT:
        return x
    head = CEILING - LIMIT_AT
    m = LIMIT_AT + head * math.tanh((m - LIMIT_AT) / head)
    return m if x > 0 else -m


def louder(data, payload):
    """An audio-chunk payload with the volume gain applied (16-bit PCM only)."""
    if GAIN == 1.0 or not payload or int(data.get("width", 2)) != 2:
        return payload
    samples = array.array("h")
    samples.frombytes(payload[: len(payload) // 2 * 2])
    if sys.byteorder != "little":
        samples.byteswap()
    for i, s in enumerate(samples):
        samples[i] = int(_limited(s * GAIN / 32768.0) * 32767)
    if sys.byteorder != "little":
        samples.byteswap()
    return samples.tobytes()


async def read_event(reader):
    line = await reader.readline()
    if not line:
        return None
    header = json.loads(line)
    data = header.get("data") or {}
    if header.get("data_length"):
        data.update(json.loads(await reader.readexactly(header["data_length"])))
    payload = await reader.readexactly(header["payload_length"]) if header.get("payload_length") else b""
    return header["type"], data, payload


def write_event(writer, kind, data=None, payload=b""):
    body = json.dumps(data or {}, ensure_ascii=False).encode()
    header = {"type": kind, "data_length": len(body)}
    if payload:
        header["payload_length"] = len(payload)
    writer.write(json.dumps(header).encode() + b"\n" + body + payload)


async def upstream_info():
    reader, writer = await asyncio.open_connection(*UPSTREAM)
    try:
        write_event(writer, "describe")
        await writer.drain()
        while True:
            event = await read_event(reader)
            if event is None:
                raise ConnectionError("upstream closed during describe")
            if event[0] == "info":
                return event[1]
    finally:
        writer.close()


def faded(data, payload, seconds, at_end):
    """payload with its first (at_end False) or last seconds faded from or to
    silence (raised cosine). The server leaves a short tick at the start and
    at the end of every synthesis, heard between the sentences of a streamed
    answer; both lie in the quiet around the speech (16-bit PCM only)."""
    if not payload or seconds <= 0 or int(data.get("width", 2)) != 2:
        return payload
    samples = array.array("h")
    samples.frombytes(payload[: len(payload) // 2 * 2])
    if sys.byteorder != "little":
        samples.byteswap()
    channels = max(1, int(data.get("channels", 1)))
    frames = min(len(samples) // channels, int(seconds * int(data.get("rate", 24000))))
    first = len(samples) // channels - frames if at_end else 0
    for f in range(frames):
        g = 0.5 * (1 - math.cos(math.pi * f / max(1, frames)))  # 0 -> 1
        if at_end:
            g = 1 - g
        for c in range(channels):
            i = (first + f) * channels + c
            samples[i] = int(samples[i] * g)
    if sys.byteorder != "little":
        samples.byteswap()
    return samples.tobytes()


def faded_out(data, payload):
    return faded(data, payload, FADE_SECONDS, True)


async def synthesize_upstream(text, voice, client, state):
    """One upstream synthesis; its audio is forwarded into the client's stream,
    its first FADE_IN_SECONDS faded in and the last FADE_SECONDS held back and
    faded out (see faded)."""
    reader, writer = await asyncio.open_connection(*UPSTREAM)
    held, fmt, opened = bytearray(), {}, False
    try:
        data = {"text": text}
        if voice:
            data["voice"] = voice
        write_event(writer, "synthesize", data)
        await writer.drain()
        while True:
            event = await read_event(reader)
            if event is None:
                break
            kind, data, payload = event
            if kind == "audio-start":
                if not state["started"]:
                    write_event(client, kind, data)
                    state["started"] = True
            elif kind == "audio-chunk":
                fmt = {k: data[k] for k in ("rate", "width", "channels") if k in data}
                held += louder(data, payload)
                per_second = int(fmt.get("rate", 24000)) * int(fmt.get("width", 2)) * int(fmt.get("channels", 1))
                keep = int(FADE_SECONDS * per_second)
                if not opened:
                    if len(held) < keep + int(FADE_IN_SECONDS * per_second):
                        continue
                    held[:] = faded(fmt, bytes(held), FADE_IN_SECONDS, False)
                    opened = True
                if len(held) > keep:
                    cut = len(held) - keep
                    cut -= cut % (int(fmt.get("width", 2)) * int(fmt.get("channels", 1)))
                    write_event(client, kind, fmt, bytes(held[:cut]))
                    del held[:cut]
                    await client.drain()
            elif kind == "audio-stop":
                break
            elif kind == "error":
                log.warning("upstream error for %r: %s", text[:40], data)
                break
        if held:
            if not opened:
                held[:] = faded(fmt, bytes(held), FADE_IN_SECONDS, False)
            write_event(client, "audio-chunk", fmt, faded_out(fmt, bytes(held)))
            await client.drain()
    finally:
        writer.close()


async def passthrough(kind, data, payload, client):
    """A plain request: relay it and its reply events, the first audio chunk
    faded in (the start tick, see faded)."""
    reader, writer = await asyncio.open_connection(*UPSTREAM)
    first = True
    try:
        write_event(writer, kind, data, payload)
        await writer.drain()
        while True:
            event = await read_event(reader)
            if event is None:
                break
            kind, data, payload = event
            if kind == "audio-chunk":
                payload = louder(data, payload)
                if first:
                    payload = faded(data, payload, FADE_IN_SECONDS, False)
                    first = False
            write_event(client, kind, data, payload)
            await client.drain()
            if event[0] in ("audio-stop", "error", "info"):
                break
    finally:
        writer.close()


async def handle(reader, client):
    info_cache = None
    session = None  # streaming session: {"voice", "buffer", "queue", "worker", "state"}

    async def worker(s):
        while True:
            text = await s["queue"].get()
            if text is None:
                break
            await synthesize_upstream(text, s["voice"], client, s["state"])
        if not s["state"]["started"]:  # nothing was said: still a valid, empty stream
            write_event(client, "audio-start", {"rate": 24000, "width": 2, "channels": 1})
        write_event(client, "audio-stop")
        write_event(client, "synthesize-stopped")
        await client.drain()

    def take_sentences(s, final=False):
        pieces = []
        while True:
            match = None
            for m in SENTENCE_END.finditer(s["buffer"]):
                if m.end() >= MIN_CHARS:
                    match = m
                    break
            if not match:
                break
            pieces.append(s["buffer"][: match.end()].strip())
            s["buffer"] = s["buffer"][match.end():]
        if final and s["buffer"].strip():
            pieces.append(s["buffer"].strip())
            s["buffer"] = ""
        for piece in pieces:
            if piece:
                s["queue"].put_nowait(piece)

    try:
        while True:
            event = await read_event(reader)
            if event is None:
                break
            kind, data, payload = event
            if kind == "describe":
                if info_cache is None:
                    info_cache = await upstream_info()
                    for program in info_cache.get("tts", []):
                        program["supports_synthesize_streaming"] = True
                write_event(client, "info", info_cache)
                await client.drain()
            elif kind == "synthesize-start":
                session = {"voice": data.get("voice"), "buffer": "", "queue": asyncio.Queue(),
                           "state": {"started": False}}
                session["worker"] = asyncio.create_task(worker(session))
            elif kind == "synthesize-chunk" and session:
                session["buffer"] += data.get("text", "")
                take_sentences(session)
            elif kind == "synthesize" and session:
                pass  # the full text, sent only for clients without streaming
            elif kind == "synthesize-stop" and session:
                take_sentences(session, final=True)
                session["queue"].put_nowait(None)
                await session["worker"]
                session = None
            else:
                await passthrough(kind, data, payload, client)
    except (ConnectionError, asyncio.IncompleteReadError) as err:
        log.debug("client gone: %s", err)
    finally:
        if session:
            session["worker"].cancel()
        client.close()


async def main():
    logging.basicConfig(level=os.environ.get("PROXY_LOG", "INFO"), format="stream_proxy: %(message)s")
    # Listen only once the upstream answers, so Home Assistant never sees a half-ready service.
    while True:
        try:
            await upstream_info()
            break
        except OSError:
            await asyncio.sleep(2)
    server = await asyncio.start_server(handle, "0.0.0.0", LISTEN_PORT)
    log.info("Text-Streaming aktiv auf Port %s (Pocket TTS intern auf %s)", LISTEN_PORT, UPSTREAM[1])
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(0)
