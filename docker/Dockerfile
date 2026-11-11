# syntax=docker/dockerfile:1
# The source commit, base digest and individual Conda artifact hashes are fixed.
# GitHub and Conda channels remain external services: fixed artifacts can vanish.
# The Dockerfile frontend is a moving major tag; record its resolved identity in
# build receipts. This is not a permanent offline or bit-for-bit rebuild promise.
# On fetch failures, distinguish network/TLS errors, missing artifacts and
# changed/truncated content. Restore only trusted bytes matching the recorded
# source/base/lock identity; never bypass verification or blindly regenerate locks.
# New artifacts require provenance/license review and a new validated candidate.
FROM scratch AS upstream
ADD --checksum=sha256:cfad52c16656c28384e15ce7e2ed667fff7433efca90e6c4ccefd82b55ae0b3e https://codeload.github.com/oushujun/EDTA/tar.gz/1863b320bd4a219ed21249fa1e7a2ed9b0446487 /source.tar.gz

FROM mambaorg/micromamba:2.10.0@sha256:e1476182cd40eb1f7c0cfae4adec9bfd78f3d7f05c61368306abfdc8939c1198
USER root
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
ARG TARGETARCH
ENV PATH="/usr/local/bin:/opt/edta/bin:/opt/EDTA/bin:${PATH}" \
    PYTHONNOUSERSITE=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    MPLBACKEND=Agg \
    TAFFISH_ENV=TAFFISH \
    TAFFISH_NAME=edta
COPY --chmod=0644 docker/locks/linux-64.lock /usr/local/share/taffish/edta/linux-64.lock
COPY --chmod=0644 docker/install.py /usr/local/share/taffish/edta/install.py
COPY --from=upstream /source.tar.gz /tmp/edta-source.tar.gz
# Installation and cache removal stay in one layer. Keep models/reference data;
# only remove build-only compiler payloads and static archives after saving notices.
# Full annotation, CPU model inference and plotting are runtime acceptance gates,
# not environment-sensitive Docker build assertions.
# linux-64.lock pins URLs plus SHA256 for the full Conda closure, not just package
# names. If a locked build disappears, use an identity-matching trusted copy or
# stop; changing a package build is an update requiring fresh backend validation.
RUN set -eu; \
    test "$TARGETARCH" = amd64; \
    micromamba --no-rc create --yes --prefix /opt/edta \
      --file /usr/local/share/taffish/edta/linux-64.lock; \
    mkdir -p /opt/EDTA; \
    tar -xzf /tmp/edta-source.tar.gz --strip-components=1 -C /opt/EDTA; \
    python3 /usr/local/share/taffish/edta/install.py; \
    micromamba clean --all --yes; \
    rm -f /tmp/edta-source.tar.gz; \
    perl -c /opt/EDTA/EDTA.pl; \
    python3 -c 'import ast; ast.parse(open("/opt/EDTA/lib-test.py").read())'; \
    test -x /opt/edta/bin/grfmite-rs; \
    test -s /opt/edta/lib/tir-learner4/cnn0912/cnn0912.keras

# COPY file modes must not leave newly created metadata parents unsearchable.
RUN chmod 0755 /usr/local/share/taffish /usr/local/share/taffish/edta
COPY --chmod=0755 docker/edta-smoke.py /usr/local/bin/edta-smoke.py
COPY --chmod=0755 docker/tir-runtime.py /usr/local/bin/TIR-Learner
WORKDIR /root
ENTRYPOINT []
CMD ["EDTA.pl", "-h"]
