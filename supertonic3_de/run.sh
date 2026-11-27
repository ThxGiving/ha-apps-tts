#!/bin/bash
# Start script of the Supertonic 3 Deutsch app: options from Home Assistant into
# the upstream server's environment, models and voices kept under /data, and
# the Wyoming service announced to Home Assistant once it accepts connections.
set -euo pipefail

OPTIONS=/data/options.json
PORT=10200
opt() { jq -r --arg k "$1" --arg d "$2" '.[$k] // $d | tostring' "$OPTIONS" 2>/dev/null || echo "$2"; }

mkdir -p /data/models /data/voices

export TTS_LANGUAGE=de
export TTS_VOICE="$(opt voice F1)"
export TTS_SPEED="$(opt speed 1.0)"
export TTS_STEPS="$(opt steps 5)"
export TTS_THREADS="$(opt threads 4)"
export TTS_STREAMING="$(opt streaming true)"
export TTS_STREAM_PREFILL_MS="$(opt prefill_ms 1000)"
export TTS_GERMAN_NORMALIZATION="$(opt german_normalization true)"
export TTS_CONCURRENT_REQUESTS=1
export MODEL_DIR=/data/models
export VOICE_DIR=/data/voices
export WYOMING_PORT="$PORT"
export HTTP_PORT=8881
export RUST_LOG="$(opt log_level info)"

echo "Supertonic 3 Deutsch: Stimme ${TTS_VOICE}, Tempo ${TTS_SPEED}, ${TTS_STEPS} Schritte, ${TTS_THREADS} Threads"

announce() {
    # The first start downloads ~380 MiB of models: wait for the port.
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

exec supertonic3-tts-german-wyoming
