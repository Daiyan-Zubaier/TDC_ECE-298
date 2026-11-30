#!/usr/bin/env python3
"""Generate the editable Xschem integration bench around the mapped GF180 core."""

if __name__ == "__main__":
    raise SystemExit("Historical workflow retained for provenance. Use make help and docs/workflow.md for the authoritative Verilog workflow.")

from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
header='v {xschem version=3.4.4 file_version=1.2\n}\nG {}\n'
fmt='@name @@UI[0:7] @@UO[0:7] @@UIO_IN[0:7] @@UIO_OUT[0:7] @@UIO_OE[0:7] @@UA[0:7] @@ENA @@CLK @@RST_N VDD VSS tt_um_daiyan_elisa_tdc'
s=header+'K {type=primitive\nformat="'+fmt+'"\ntemplate="name=XDUT"}\nV {}\nS {}\nE {}\n'
s+='B 4 -150 -180 150 180 {fill=false}\nT {GF180 RAW 4-BIT TDC} -135 -45 0 0 0.25 0.25 {}\nT {@name} -35 -205 0 0 0.25 0.25 {}\n'
pins=[('UI[0:7]','in',-170,-140),('UIO_IN[0:7]','in',-170,-80),('ENA','in',-170,20),('CLK','in',-170,80),('RST_N','in',-170,140),('UO[0:7]','out',170,-120),('UIO_OUT[0:7]','out',170,0),('UIO_OE[0:7]','out',170,120)]
for name,d,x,y in pins:
    end=-150 if x<0 else 150
    s+=f'L 4 {x} {y} {end} {y} {{}}\nB 5 {x-2.5} {y-2.5} {x+2.5} {y+2.5} {{name={name} dir={d}}}\n'
    tx=-140 if x<0 else 30
    s+=f'T {{{name}}} {tx} {y-8} 0 0 0.2 0.2 {{}}\n'
s+='L 4 0 180 0 220 {}\nB 5 -2.5 217.5 2.5 222.5 {name=UA[0:7] dir=inout}\nT {UA[0:7]} -45 160 0 0 0.2 0.2 {}\n'
(ROOT/'schem/tdc_core.sym').write_text(s)
s=header+'K {}\nV {}\nS {}\nE {}\n'
s+='T {TDC / GF26c SYSTEM INTEGRATION BENCH} -800 -520 0 0 0.6 0.6 {}\n'
s+='T {3.3 V GF180MCU D | 50 MHz | 47.4 ns START-to-STOP example} -800 -465 0 0 0.3 0.3 {}\n'
s+='T {4-bit interval counter + one STOP medium endpoint; time conversion and calibration are external.} -800 -420 0 0 0.22 0.22 {}\n'
s+='T {Run make synth before netlisting. This bench includes the mapped transistor-level core.} -800 -385 0 0 0.22 0.22 {}\n'
s+='T {make validate runs stage SPICE, encoder/controller tests and protocol simulations. Full-system SPICE is optional and slow.} -800 -350 0 0 0.22 0.22 {}\n'
s+='C {tdc_core.sym} 500 0 0 0 {name=XDUT}\nC {lab_pin.sym} 500 220 0 0 {name=LUA lab=ua[0:7]}\n'
labels={'UI[0:7]':'ui[0:7]','UIO_IN[0:7]':'uio_in[0:7]','ENA':'ena','CLK':'clk','RST_N':'rst_n','UO[0:7]':'uo[0:7]','UIO_OUT[0:7]':'uio_out[0:7]','UIO_OE[0:7]':'uio_oe[0:7]'}
for i,(name,d,x,y) in enumerate(pins):
    s+=f'C {{lab_pin.sym}} {x+500} {y} {2 if d=="out" else 0} 0 {{name=L{i} lab={labels[name]}}}\n'
stimuli=[('VDD','VDD','3.3'),('VSS','VSS','0'),('CLK','clk','PULSE(0 3.3 10n 100p 100p 10n 20n)'),('RST','rst_n','PWL(0 0 45n 0 45.1n 3.3)'),('ENA','ena','3.3'),('START','ui[0]','PULSE(0 3.3 600n 100p 100p 100n 10u)'),('STOP','ui[1]','PULSE(0 3.3 657.4n 100p 100p 100n 10u)')]
for i,(name,node,value) in enumerate(stimuli):
    x=-800+(i%2)*400;y=-200+(i//2)*120
    s+=f'C {{vsource.sym}} {x} {y} 0 0 {{name=V{name} value="{value}" format="@name @pinlist @value" savecurrent=false}}\n'
    s+=f'C {{lab_pin.sym}} {x} {y-30} 0 0 {{name=LS{i} lab={node}}}\nC {{gnd.sym}} {x} {y+30} 0 0 {{name=G{i} lab=GND}}\n'
# MODE defaults to external; all unused digital inputs are grounded.
code='.include pdk_models.spice\n.include system_models.spice\n'
for i in range(2,8):code+=f'VUI{i} ui[{i}] VSS 0\n'
code+='VCTRL ua[0] VSS 2.8\n'
for i in range(1,8):code+=f'VUA{i} ua[{i}] VSS 0\n'
for i in range(8):code+=f'VUIO{i} uio_in[{i}] VSS 0\n'
s+='C {code_shown.sym} -800 390 0 0 {name=MODELS only_toplevel=true value="'+code+'"}\n'
code='.temp 25\n.options klu\n.tran 50p 4.5u 0 50p\n.save v(clk) v(rst_n) v(ui[0]) v(ui[1]) v(ui[2])\n'
for bus in ['uo','uio_out','uio_oe']:code+='.save '+' '.join(f'v({bus}[{i}])' for i in range(8))+'\n'
code+='.control\nrun\nwrite tdc.raw\n'
for name,node,t in [('done','uio_out[0]','4u'),('busy','uio_out[1]','4u'),('error','uio_out[2]','4u')]:code+=f'meas tran {name}_final FIND v({node}) AT={t}\n'
for i in range(8):
    code+=f'meas tran raw_bit{i} FIND v(uo[{i}]) AT=4u\nmeas tran held_bit{i} FIND v(uo[{i}]) AT=4.4u\n'
code+='.endc'
s+='C {code_shown.sym} 180 390 0 0 {name=SIM only_toplevel=true value="'+code+'"}\n'
s+='T {Raw CCCCMMMM: host computes C * 20 ns - M * calibrated medium delay + offset. MODE=1 returns 0000FFFF.} -800 270 0 0 0.21 0.21 {}\n'
s+='T {DONE / BUSY / ERROR = UIO_OUT[0] / [1] / [2]. UI[6]=MODE; UI[2:5] unused. START sampled on rising CLK.} -800 305 0 0 0.21 0.21 {}\n'
(ROOT/'schem/tdc.sch').write_text(s)
