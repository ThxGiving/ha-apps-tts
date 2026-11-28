#!/bin/bash
# Start script of the Pocket TTS Deutsch app: options from Home Assistant into
# the upstream server's environment, models and voices kept under /data, and
# the Wyoming service announced to Home Assistant once it accepts connections.
# The upstream server listens internally; stream_proxy.py in front of it adds
# text streaming (sentence by sentence) on the public port.
set -euo pipefail

OPTIONS=/data/options.json
PORT=10204           # public, announced to Home Assistant (stream_proxy.py)
UPSTREAM_PORT=10205  # Pocket TTS server, only on 127.0.0.1
opt() { jq -r --arg k "$1" --arg d "$2" '.[$k] // $d | tostring' "$OPTIONS" 2>/dev/null || echo "$2"; }

mkdir -p /data/models /data/voices

export POCKET_TTS_LANGUAGE=german
export POCKET_TTS_VOICE="$(opt voice juergen)"
export POCKET_TTS_SPEED="$(opt speed 1.0)"
export POCKET_TTS_THREADS="$(opt threads 2)"
export POCKET_TTS_QUANTIZE="$(opt quantize true)"
export POCKET_TTS_NORMALIZE="$(opt normalize true)"
export POCKET_TTS_NORMALIZER=safe
export POCKET_TTS_DOWNLOAD_VOICES=true
export POCKET_TTS_MODELS_DIR=/data/models
export POCKET_TTS_VOICES_DIR=/data/voices
export WYOMING_HOST=127.0.0.1
export WYOMING_PORT="$UPSTREAM_PORT"
export PROXY_PORT="$PORT"
export PROXY_VOLUME_DB="$(opt volume_db 14)"
export UPSTREAM_PORT
export RUST_LOG="$(opt log_level info)"
export SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt

echo "Pocket TTS Deutsch: Stimme ${POCKET_TTS_VOICE}, Tempo ${POCKET_TTS_SPEED}, ${POCKET_TTS_THREADS} Threads, Lautstärke +${PROXY_VOLUME_DB} dB"

announce() {
    # The first start downloads the model (several minutes): wait for the port.
    until (exec 3<>"/dev/tcp/127.0.0.1/${PORT}") 2>/dev/null; do sleep 5; done
    if [ -n "${SUPERVISOR_TOKEN:-}" ]; then
        curl -fsS -X POST "http://supervisor/discovery" \
            -H "Authorization: Bearer ${SUPERVISOR_TOKEN}" \
            -H "Content-Type: application/json" \
            -d "{\"service\":\"wyoming\",\"config\":{\"uri\":\"tcp://$(hostname):${PORT}\"}}" >/dev/null \
            && echo "Wyoming bei Home Assistant angemeldet: tcp://$(hostname):${PORT}" \
            || echo "Anmeldung bei Home Assistant fehlgeschlagen"
    fi
}
announce &

# Both processes belong together: if one ends, stop the other and let the app end.
/usr/local/bin/pocket-tts-wyoming &
UPSTREAM_PID=$!
python3 /stream_proxy.py &
PROXY_PID=$!
trap 'kill "$UPSTREAM_PID" "$PROXY_PID" 2>/dev/null' TERM INT
wait -n "$UPSTREAM_PID" "$PROXY_PID" || true
kill "$UPSTREAM_PID" "$PROXY_PID" 2>/dev/null || true
wait || true
exit 1
