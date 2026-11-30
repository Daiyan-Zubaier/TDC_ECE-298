#!/usr/bin/env python3
"""Create review-only Xschem graph pages; these are not circuit netlists."""

if __name__ == "__main__":
    raise SystemExit("Historical workflow retained for provenance. Use make help and docs/workflow.md for the authoritative Verilog workflow.")

from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'build/walkthrough'
HEADER='v {xschem version=3.4.4 file_version=1.2\n}\nG {}\nK {}\nV {}\nS {}\nE {}\n'
def text(label,x,y,size=.35):return f'T {{{label}}} {x} {y} 0 0 {size} {size} {{}}\n'
def graph(x,y,w,h,nodes,x1,x2,y1,y2,digital=False):
    return f'''B 2 {x} {y} {x+w} {y+h} {{flags=graph
y1={y1}
y2={y2}
ypos1={y1}
ypos2={y2}
divy=4
subdivy=1
unity=1
x1={x1}
x2={x2}
divx=5
subdivx=2
xlabmag=1
ylabmag=1
dataset=-1
unitx=1
logx=0
logy=0
color="4 7 6 9 10 11 12 13 14 15 16"
node="{chr(10).join(nodes)}"
digital={int(digital)}
rainbow={int(digital)}}}
'''
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    s=HEADER+text('ACTUAL NGSPICE TRANSIENT / INTERNAL VERNIER DEMO',0,-125,.45)
    s+=text('TT, 3.3 V core, VCTRL=2.8 V | saved raw file: tdc_demo.raw | no ideal timing substitution',0,-65,.26)
    s+=graph(0,0,1600,290,['launch','delayed','vctrl'],'4.5e-9','11e-9',0,3.6)
    s+=text('Rising-edge separation is about 943 ps. Voltages in V; horizontal axis is time in seconds.',0,325,.25)
    s+=graph(0,390,1600,420,[f'q[{i}]' for i in range(9)],'4.5e-9','11e-9',0,3.6,True)
    s+=text('Read settled comparator values: q[0..8]=000000111, so leading-zero count = 6.',0,855,.28)
    (OUT/'demo_waveforms.sch').write_text(s)
    s=HEADER+text('ACTUAL NGSPICE TRANSIENT / INDEPENDENT STAGE EXERCISE',0,-125,.45)
    s+=text('TT, 3.3 V, 25 C | medium input separation = 7 ns | fine input separation = 0.4 ns',0,-65,.29)
    s+=graph(0,0,790,330,['mstart','mstop','fstart','fstop'],0,'20e-9',0,3.6)
    s+=graph(830,0,790,330,['md[15]','md[12]','md[8]','md[4]','md[0]'],0,'20e-9',0,3.6)
    s+=text('Input voltages (V) versus time (s).',0,350,.27)
    s+=text('Representative medium tap voltages.',830,350,.27)
    s+=graph(0,420,790,350,[f'fd[{i}]' for i in reversed(range(9))],'4e-9','12e-9',0,3.6,True)
    s+=graph(830,420,790,350,['mcode[3:0];mcode[3],mcode[2],mcode[1],mcode[0]',
        'fcode[3:0];fcode[3],fcode[2],fcode[1],fcode[0]',
        'm_overflow','m_bubble','f_overflow','f_bubble'],0,'40e-9',0,3.6,True)
    s+=text('Original fine-comparator order: fd[8] first.',0,800,.27)
    s+=text('Settled values: medium=6, fine=2; flags low.',830,800,.27)
    s+=text('Initial storage is not a valid measurement. These are separate component tests, not a complete TDC shot.',0,860,.27)
    (OUT/'stage_waveforms.sch').write_text(s)
    for name,title,node,y1,y2,explanation in [
        ('inverter_dc','ACTUAL NGSPICE DC SWEEP / INVERTER','Vout',0,3.5,'Input swept 0 to 3.3 V. Output crosses half-supply near 1.67 V. Horizontal axis is voltage, not time.'),
        ('nfet_dc','ACTUAL NGSPICE DC SWEEP / NFET','i(vds)',-.00016,0,'VDS=3.3 V; VGS swept 0 to 3.3 V. I(Vds) is negative because the source delivers current. ID=-I(Vds).')]:
        s=HEADER+text(title,0,-115,.45)+text('GF180 3.3 V device component exercise | ngspice default temperature: 27 C',0,-55,.28)
        s+=graph(0,0,1600,600,[node],0,3.3,y1,y2)
        s+=text(explanation,0,650,.25)
        (OUT/f'{name}.sch').write_text(s)
    print('Prepared four review-only Xschem waveform pages.')
if __name__=='__main__':main()
