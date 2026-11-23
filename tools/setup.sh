#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tdc_data=${TDC_TOOLS_HOME:-$HOME/.local/share/tdc-tools}
tdc_backend=${TDC_BACKEND:-auto}
if [[ $tdc_backend == auto ]] && ! docker info >/dev/null 2>&1; then tdc_backend=native; fi
if [[ $tdc_backend == native ]]; then
    export TDC_BACKEND=native
    python3 -m venv "$tdc_data/venv"
    "$tdc_data/venv/bin/pip" install -r "$repo/tools/requirements.txt"
    echo 'Python environment ready. Set PDK_ROOT and install user-local EDA tools; see docs/environment.md.'
    exec "$repo/tools/run" python3 scripts/doctor.py
fi
command -v docker >/dev/null
docker info >/dev/null
mkdir -p "$tdc_data"
python3 -m venv "$tdc_data/venv"
tdc_tt_rev=9d13ff3e3e6202090740110438c6a10c1d62ca0f
tdc_tt_dir="$tdc_data/tt-support-tools-$tdc_tt_rev"
if [[ ! -d "$tdc_tt_dir/.git" ]]; then
    git clone https://github.com/TinyTapeout/tt-support-tools.git "$tdc_tt_dir"
    git -C "$tdc_tt_dir" checkout "$tdc_tt_rev"
fi
test "$(git -C "$tdc_tt_dir" rev-parse HEAD)" = "$tdc_tt_rev"
"$tdc_data/venv/bin/pip" install ciel==2.6.1 librelane==3.0.14 numpy matplotlib markdown-it-py Pillow "$tdc_tt_dir"
if [[ -e "$repo/tt" && ! -L "$repo/tt" ]]; then
    echo 'Existing tt directory retained. Remove or relocate it to use the pinned tool checkout.' >&2
else
    ln -sfn "$tdc_tt_dir" "$repo/tt"
fi
"$tdc_data/venv/bin/ciel" enable --pdk gf180mcu \
    --pdk-root "${PDK_ROOT:-$tdc_data/pdk}" 54435919abffb937387ec956209f9cf5fd2dfbee
docker build -t "${TDC_TOOLS_IMAGE:-tdc-tools:local}" -f "$repo/tools/Dockerfile" "$repo"
docker pull ghcr.io/librelane/librelane:3.0.14
echo 'Ready: make validate; make characterize; make endpoint-sweep; make xschem'
