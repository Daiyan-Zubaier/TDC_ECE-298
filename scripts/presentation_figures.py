#!/usr/bin/env python3
"""Additional presentation plots from ngspice data and existing verification results."""
from pathlib import Path
import json,re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
ROOT=Path(__file__).resolve().parents[1]
W=ROOT/'reports/walkthrough';DATA=ROOT/'reports/data';WORK=ROOT/'build/walkthrough'
COLORS={'ff':'#3379a1','typical':'#218069','ss':'#bd643e'}

def raw_read(path):
    header,binary=path.read_bytes().split(b'Binary:\n',1)
    header=header.decode();assert 'Flags: real' in header
    nvars=int(re.search(r'No. Variables:\s*(\d+)',header)[1]);npoints=int(re.search(r'No. Points:\s*(\d+)',header)[1])
    names=re.findall(r'^\s*\d+\s+(\S+)\s+\S+',header.split('Variables:\n')[1],re.M)
    values=np.frombuffer(binary,dtype='<f8').reshape(npoints,nvars)
    assert len(names)==nvars and np.all(np.diff(values[:,0])>=0)
    return {n.lower():values[:,i] for i,n in enumerate(names)}

def save(fig,name):
    fig.savefig(W/name,dpi=170,bbox_inches='tight');plt.close(fig)

def extra_figures(endpoints,replay,demo):
    DATA.mkdir(parents=True,exist_ok=True)
    d=raw_read(WORK/'tdc_stages.raw');t=d['time']*1e9
    v=lambda name:d[f'v({name})']
    code=lambda bus,n:sum((v(f'{bus}[{i}]')>1.65).astype(int)<<i for i in range(n))
    i20,i39,i11=[np.argmin(abs(t-x)) for x in (20,39,11)]
    assert code('mcode',4)[i20]==6 and code('fcode',4)[i20]==2
    assert code('count',4)[i11]==0 and code('count',4)[i39]==1
    assert all(v(n)[i20]<.66 for n in ('m_overflow','m_bubble','f_overflow','f_bubble'))
    fig,axs=plt.subplots(3,2,figsize=(12,9),layout='constrained')
    for ax,signals,title,limits in [(axs[0,0],('mstart','mstop'),'Independent medium input: 7 ns',(4,14)),(axs[0,1],('fstart','fstop'),'Independent fine input: 0.4 ns',(4.8,6.2))]:
        for n in signals:ax.plot(t,v(n),label=n)
        ax.set(title=title,xlim=limits,ylabel='Voltage (V)');ax.legend(frameon=False)
    for ax,bus,n,limits in [(axs[1,0],'md',16,(4,20)),(axs[1,1],'fd',9,(4,12))]:
        rows=np.array([v(f'{bus}[{i}]') for i in reversed(range(n))])
        ax.pcolormesh(t,np.arange(n),rows,cmap='Blues',vmin=0,vmax=3.3,shading='nearest',rasterized=True)
        ax.set(xlim=limits,ylim=(n-.5,-.5),yticks=range(n),yticklabels=[f'{bus}[{i}]' for i in reversed(range(n))],title='Actual tap voltages: white ≈ 0 V, blue ≈ 3.3 V')
        ax.tick_params(axis='y',labelsize=8)
    for bus in ('mcode','fcode'):axs[2,0].step(t,code(bus,4),where='post',label=bus)
    axs[2,0].axvspan(0,15,color='#999999',alpha=.12);axs[2,0].set(xlim=(0,25),ylim=(-.5,16),ylabel='Decoded integer',title='Read settled results: medium=6, fine=2');axs[2,0].legend(frameon=False)
    for n in ('clk','rst_n'):axs[2,1].plot(t,v(n)/3.3,label=n+' / 3.3 V')
    axs[2,1].step(t,code('count',4),where='post',label='count');axs[2,1].set(xlim=(0,40),ylim=(-.1,1.3),title='Separate counter resets to 0, then counts to 1');axs[2,1].legend(fontsize=8)
    for ax in axs.flat:ax.set_xlabel('Time (ns)')
    fig.suptitle('Independent component bench · TT / 3.3 V / 25 °C · not a whole-TDC transaction')
    save(fig,'10_stage_transient.png')
    inv=raw_read(WORK/'inv_test.raw');nfet=raw_read(WORK/'dc_sweep.raw')
    fig,axs=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    axs[0].plot(inv['v(vin)'],inv['v(vout)'],color=COLORS['typical']);axs[0].axhline(1.65,color='gray',ls=':')
    axs[0].set(xlabel='Input voltage (V)',ylabel='Output voltage (V)',title='Inverter transfer curve; crossing ≈1.67 V')
    axs[1].plot(nfet['v(vgs)'],-nfet['i(vds)']*1e6,color=COLORS['ff'])
    axs[1].set(xlabel='Gate–source voltage (V)',ylabel='Drain current (µA)',title='NFET at VDS=3.3 V; ID(3.3 V)≈143 µA')
    fig.suptitle('Component DC sweeps · horizontal axes are voltage, not time')
    save(fig,'13_dc_sweeps.png')
    fig,ax=plt.subplots(figsize=(10,8),layout='constrained')
    order={'ff':0,'typical':1,'ss':2};ep=sorted(endpoints,key=lambda r:(order[r['corner']],r['phase_ns']))
    ax.imshow(np.array([r['medium'] for r in ep]),aspect='auto',cmap=ListedColormap(['#edf2f5','#3379a1']),vmin=0,vmax=1)
    ax.set(xticks=range(16),xticklabels=[f'M{i}' for i in range(16)],yticks=range(len(ep)),yticklabels=[f"{r['corner']:7s}  φ={r['phase_ns']:4g} ns  C={r['coarse']}  M={r['region']:2}" for r in ep],xlabel='Tap order: first sampled region → last sampled region',title='20 real coarse-medium endpoint snapshots\nBlue=1, light=0; C identifies reference-capture deferral')
    ax.tick_params(axis='y',labelsize=9);save(fig,'14_endpoint_snapshots.png')
    fig,axs=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    for c in COLORS:
        valid=[r for r in replay if r['corner']==c and not r['invalid']]
        axs[0].scatter([r['true_ps']/1000 for r in valid],[r['estimate_ps']/1000 for r in valid],s=18,alpha=.4,color=COLORS[c],label=c)
        near=[r for r in replay if r['corner']==c and r['true_ps']>=270000]
        offset={'ff':-.04,'typical':0,'ss':.04}[c]
        axs[1].scatter([r['true_ps']/1000 for r in near],[int(not r['invalid'])+offset for r in near],s=18,alpha=.5,color=COLORS[c],label=c)
    axs[0].plot([0,300],[0,300],ls=':',color='#555',label='Ideal reference')
    axs[0].set(xlabel='Constructed interval (ns)',ylabel='Host estimate (ns)',title='Accepted sampled STOP records');axs[0].legend(fontsize=8)
    axs[1].axvline(300,color='#555',ls='--',label='Capture edge 15')
    axs[1].set(xlabel='Constructed interval (ns)',yticks=[0,1],yticklabels=['Rejected','Accepted'],ylim=(-.2,1.2),title='Capture must occur by edge 15; phase matters')
    axs[1].legend(fontsize=8)
    fig.suptitle(f'Four-bit raw converter · {len(replay)} host replays · no on-chip arithmetic')
    save(fig,'15_range_replay.png')
    fig,axs=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    for c in COLORS:
        rs=sorted([r for r in demo if r['corner']==c],key=lambda r:r['control_v']);x=[r['control_v'] for r in rs]
        axs[0].plot(x,[r['control_draw_peak_a']*1e6 for r in rs],'o-',color=COLORS[c],label=c+' draw')
        axs[0].plot(x,[-r['control_return_peak_a']*1e6 for r in rs],'o--',color=COLORS[c],alpha=.7)
        axs[1].plot(x,[r['core_current_output_high_a']*1e6 for r in rs],'o-',color=COLORS[c],label=c)
    axs[0].axhline(0,color='#555',lw=.7);axs[0].set(xlabel='VCTRL (V)',ylabel='Control-source current (µA)',title='Peak draw (+); brief return current (−)');axs[0].legend(fontsize=8)
    axs[1].set(xlabel='VCTRL (V)',ylabel='Settled core-supply current (µA)',title='Restoring buffer draws extra current at low VCTRL');axs[1].legend(fontsize=8)
    fig.suptitle('Ideal-source transistor simulation · not a GF26c pad-current rating')
    save(fig,'16_supply_currents.png')
    op=json.loads((ROOT/'build/sim/system_op_results.json').read_text())['system_op']
    fig,axs=plt.subplots(1,3,figsize=(11,3.5),layout='constrained')
    for ax,bus in zip(axs,('uo','uio_out','uio_oe')):
        ax.bar(range(8),[op[f'{bus}[{i}]'] for i in range(8)],color='#218069')
        ax.set(xticks=range(8),xlabel='Bit index',ylabel='Voltage (V)',ylim=(-.15,3.6),title=bus)
    fig.suptitle('Complete mapped-core reset operating point · one DC state, not a conversion waveform')
    save(fig,'17_reset_operating_point.png')
    for name in ('cm_coefficients','internal_demo','cm_endpoint_sweeps','cm_endpoint_boundaries','raw_replay'):
        (DATA/f'{name}.json').write_bytes((ROOT/f'build/characterization/{name}.json').read_bytes())
    for name in ('demo_schematic_results','spice_assertions','system_op_results'):
        (DATA/f'{name}.json').write_bytes((ROOT/f'build/sim/{name}.json').read_bytes())
    (DATA/'presentation_waveforms.json').write_bytes((WORK/'presentation_data.json').read_bytes())
    return dict(waveform_checks={'stage_medium':6,'stage_fine':2,'counter_reset':0,'counter_after_clock':1},raw_manifest=json.loads((WORK/'presentation_data.json').read_text()))
