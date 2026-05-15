FROM quay.io/biocontainers/edta:2.3.0--hdfd78af_0@sha256:6dfb5313b05caf4d6cafa724d6c5a95365e0471adee29005c42a338dfdf358c5

USER root

ENV PYTHONNOUSERSITE=1

WORKDIR /root

ENTRYPOINT []

RUN set -eu; \
    edta_bin="$(dirname "$(readlink -f "$(command -v EDTA.pl)")")"; \
    edta_share="${edta_bin%/bin}/share/EDTA"; \
    rm -f "${edta_bin}/panEDTA.sh"; \
    printf '%s\n' \
      '#!/usr/bin/env bash' \
      "exec bash \"${edta_share}/panEDTA.sh\" \"\$@\"" \
      > "${edta_bin}/panEDTA.sh"; \
    chmod +x "${edta_bin}/panEDTA.sh"; \
    EDTA.pl -h >/dev/null; \
    EDTA.pl --check_dependencies >/dev/null; \
    EDTA_raw.pl -h 2>&1 | grep -i 'Obtain raw TE libraries' >/dev/null; \
    EDTA_processK.pl -h 2>&1 | grep -i 'Perform EDTA' >/dev/null; \
    lib-test.pl -h 2>&1 | grep -i 'To test' >/dev/null; \
    panEDTA.sh 2>&1 | grep -i 'Pan-genome' >/dev/null

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=edta
