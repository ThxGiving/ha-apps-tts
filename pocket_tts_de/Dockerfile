# Home Assistant app around marco-taylor/pocket-tts-german-wyoming.
# UPSTREAM_IMAGE is the upstream "runtime" stage, built by CI from the pinned
# commit in upstream.env (target-cpu=gracemont: Intel N100/N150 and newer).
ARG UPSTREAM_IMAGE=pocket-tts-upstream:local
FROM ${UPSTREAM_IMAGE} AS upstream

# Same Debian release as the upstream build stage, so the glibc matches.
FROM debian:bookworm-slim
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl jq python3-minimal \
    && rm -rf /var/lib/apt/lists/*
COPY --from=upstream /usr/local/bin/pocket-tts-wyoming /usr/local/bin/pocket-tts-wyoming
COPY --from=upstream /usr/share/licenses /usr/share/licenses
COPY run.sh /run.sh
COPY stream_proxy.py /stream_proxy.py
RUN chmod 0755 /run.sh /stream_proxy.py

ARG BUILD_VERSION=dev
ARG UPSTREAM_REF=unknown
LABEL io.hass.type="addon" \
      io.hass.arch="amd64" \
      io.hass.version="${BUILD_VERSION}" \
      org.opencontainers.image.title="Pocket TTS Deutsch" \
      org.opencontainers.image.source="https://github.com/ThxGiving/ha-apps-tts" \
      org.opencontainers.image.licenses="MIT" \
      org.opencontainers.image.description="Home Assistant app for marco-taylor/pocket-tts-german-wyoming ${UPSTREAM_REF}"

ENTRYPOINT ["/run.sh"]
