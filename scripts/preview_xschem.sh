#!/usr/bin/env bash
# Optional real GUI preview of authoritative benches; requires Xvfb and Pillow.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
root=$PWD
mkdir -p build/xschem-preview reports/current/xschem
for bench in fine medium system; do
    test -s "build/simulations/$bench/$bench.raw" || {
        echo "Run make sim-components sim-system first."
        exit 1
    }
done
export TDC_PREVIEW_ROOT=$root
xvfb-run -a -s '-screen 0 1900x1100x24 -nolisten tcp' bash <<'INNER'
set -euo pipefail
cd "$TDC_PREVIEW_ROOT"
for bench in fine medium system; do
    if [[ $bench == system ]]; then box='550 -60 1750 850'; else box='1150 -60 2350 1150'; fi
    cat > build/xschem-preview/capture.tcl <<EOF
wm geometry . 1900x1100+0+0
update
xschem raw_read {$TDC_PREVIEW_ROOT/build/simulations/$bench/$bench.raw} tran
xschem zoom_box $box
update
after 1200 {
 exec python3 -c {from PIL import ImageGrab; import os; ImageGrab.grab(xdisplay=os.environ["DISPLAY"]).save(os.environ["TDC_PREVIEW_ROOT"]+"/reports/current/xschem/$bench.png")}
 exit
}
EOF
    "${XSCHEM:-xschem}" --rcfile schem/xschemrc --script "$TDC_PREVIEW_ROOT/build/xschem-preview/capture.tcl" \
        "$TDC_PREVIEW_ROOT/schem/testbenches/$bench.sch" > "build/xschem-preview/$bench.log" 2>&1
done
INNER
printf '%s\n' 'Generated real Xschem waveform previews in reports/current/xschem/'
