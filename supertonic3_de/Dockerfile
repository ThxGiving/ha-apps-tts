# Home Assistant app around marco-taylor/supertonic3-tts-german-wyoming.
# UPSTREAM_IMAGE is the upstream's published image, pinned by digest in upstream.env.
ARG UPSTREAM_IMAGE=ghcr.io/marco-taylor/supertonic3-tts-german-wyoming:latest
FROM ${UPSTREAM_IMAGE}

USER root
# The upstream image pins a Debian snapshot whose Release files have expired.
RUN apt-get -o Acquire::Check-Valid-Until=false update \
    && apt-get -o Acquire::Check-Valid-Until=false install -y --no-install-recommends curl jq \
    && rm -rf /var/lib/apt/lists/*
COPY run.sh /run.sh
RUN chmod 0755 /run.sh

ARG BUILD_VERSION=dev
ARG UPSTREAM_REF=unknown
LABEL io.hass.type="addon" \
      io.hass.arch="amd64" \
      io.hass.version="${BUILD_VERSION}" \
      org.opencontainers.image.title="Supertonic 3 Deutsch" \
      org.opencontainers.image.source="https://github.com/ThxGiving/ha-apps-tts" \
      org.opencontainers.image.licenses="MIT" \
      org.opencontainers.image.description="Home Assistant app for marco-taylor/supertonic3-tts-german-wyoming ${UPSTREAM_REF}"

# The upstream healthcheck stays; the entrypoint becomes the app's start script.
ENTRYPOINT ["/run.sh"]
