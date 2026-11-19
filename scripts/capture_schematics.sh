#!/usr/bin/env bash
# Real Xschem GUI screenshots. Invoke through tools/run with DISPLAY unset.
set -euo pipefail
mkdir -p build/walkthrough reports/walkthrough
python3 scripts/prepare_waveform_views.py
for name in tdc_demo tdc_stages inv_test dc_sweep; do
    test -s "build/walkthrough/$name.raw" || { echo "Run make waveform-data first." >&2; exit 1; }
done
Xvfb :77 -screen 0 1900x1020x24 -nolisten tcp -ac > build/walkthrough/xvfb.log 2>&1 &
tdc_xvfb_pid=$!
trap 'kill "$tdc_xvfb_pid" 2>/dev/null || true' EXIT
sleep 1
export DISPLAY=:77
capture() {
    local name=$1 schematic=$2 box=$3 raw=${4:-} analysis=${5:-tran}
    if [[ "$schematic" != /* ]]; then schematic="/work/schem/$schematic.sch"; fi
    cat > build/walkthrough/capture.tcl <<EOF
wm geometry . 1900x1020+0+0
update
EOF
    if [[ -n "$raw" ]]; then
        printf 'xschem raw_read {%s} %s\n' "$raw" "$analysis" >> build/walkthrough/capture.tcl
    fi
    cat >> build/walkthrough/capture.tcl <<EOF
xschem zoom_box $box
update
after 1000 {
 exec python3 -c {from PIL import ImageGrab; import os; ImageGrab.grab(xdisplay=os.environ["DISPLAY"]).save("/work/reports/walkthrough/$name.png")}
 exit
}
EOF
    xschem --rcfile /work/schem/xschemrc --script /work/build/walkthrough/capture.tcl \
        "$schematic" > "build/walkthrough/$name.log" 2>&1
}
capture 01_top_xschem tdc '-1030 -600 1050 340'
capture 02_fine_cells_xschem fine_delay_line '-700 -370 750 360'
capture 03_vcd_xschem tdc_vcd '-240 -360 780 310'
capture 04_demo_xschem tdc_demo '-650 -460 900 260'
capture 08_demo_waveforms_xschem /work/build/walkthrough/demo_waveforms.sch '-100 -180 1720 920' /work/build/walkthrough/tdc_demo.raw
capture 09_stages_waveforms_xschem /work/build/walkthrough/stage_waveforms.sch '-100 -180 1720 920' /work/build/walkthrough/tdc_stages.raw
capture 11_inverter_dc_xschem /work/build/walkthrough/inverter_dc.sch '-100 -180 1720 740' /work/build/walkthrough/inv_test.raw dc
capture 12_nfet_dc_xschem /work/build/walkthrough/nfet_dc.sch '-100 -180 1720 740' /work/build/walkthrough/dc_sweep.raw dc
capture 18_sim_setup_xschem tdc '-880 340 1750 1100'
echo 'Captured nine real Xschem windows, including four loaded ngspice waveform views.' 
