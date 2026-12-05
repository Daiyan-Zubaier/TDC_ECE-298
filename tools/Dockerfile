FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates git build-essential m4 pkg-config tcl-dev tk-dev \
    libx11-dev libxt-dev libcairo2-dev libglu1-mesa-dev libncurses-dev \
    xschem ngspice yosys iverilog verilator klayout python3 python3-numpy \
    python3-matplotlib python3-yaml python3-pytest xvfb xauth \
    && rm -rf /var/lib/apt/lists/*
ARG MAGIC_REV=2c6d97b2f21003fa1778d5658eb02b32724399ab
RUN git clone https://github.com/RTimothyEdwards/magic.git /tmp/magic \
    && cd /tmp/magic && git checkout "$MAGIC_REV" \
    && ./configure --prefix=/usr/local && make -j4 && make install \
    && rm -rf /tmp/magic
ARG NETGEN_REV=d47b7f0ca64360fba13e2034f60134e466dd8f9a
RUN git clone https://github.com/RTimothyEdwards/netgen.git /tmp/netgen \
    && cd /tmp/netgen && git checkout "$NETGEN_REV" \
    && ./configure --prefix=/usr/local && make -j4 && make install \
    && rm -rf /tmp/netgen
ENV PDK_ROOT=/pdk PDK=gf180mcuD
# Xschem's interactive ngspice command runs inside xterm.
RUN apt-get update && apt-get install -y --no-install-recommends python3-venv python3-dev xterm xfonts-base \
    && python3 -m venv --system-site-packages /opt/tdc-venv \
    && /opt/tdc-venv/bin/pip install --no-cache-dir cocotb==2.1.0 pytest==8.4.2 \
    && rm -rf /var/lib/apt/lists/*
ENV PATH=/opt/tdc-venv/bin:$PATH
WORKDIR /work
