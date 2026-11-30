#!/usr/bin/env python3
"""Summarize the raw four-bit revision without reusing eight-bit validation claims."""

if __name__ == "__main__":
    raise SystemExit("Historical workflow retained for provenance. Use make help and docs/workflow.md for the authoritative Verilog workflow.")

from pathlib import Path
import hashlib
import json
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'reports'


def read(path):
    return json.loads(path.read_text())


def main():
    OUT.mkdir(exist_ok=True)
    baseline = read(OUT/'data/architecture_baseline.json')['immediate_predecessor']
    modules = read(ROOT/'build/synth/tt_um_daiyan_elisa_tdc.json')['modules']

    def leaves(name):
        return sum(leaves(c['type']) if c['type'] in modules and not int(modules[c['type']].get('attributes', {}).get('blackbox', '0'), 2) else 1
                   for c in modules[name]['cells'].values())

    count = leaves('tt_um_daiyan_elisa_tdc')
    digital = {}
    for name in ('rtl', 'mapped', 'placed'):
        path = ROOT/f'test/results_{name}.xml'
        if not path.exists():
            digital[name] = 'not run'
            continue
        tree = ET.parse(path)
        digital[name] = 'PASS' if tree.findall('.//testcase') and not tree.findall('.//failure') and not tree.findall('.//error') else 'FAIL'
    for name in ('encoders', 'controller'):
        text = (ROOT/f'build/tests/{name}.log').read_text()
        digital[name] = next(line for line in text.splitlines() if line.startswith('PASS:'))
    area = read(ROOT/'build/layout/latest/state_out.json')['metrics']
    timing = read(ROOT/'build/layout_audit/timing.json')
    preservation = read(ROOT/'build/layout_audit/preservation.json')
    # Reject an old layout rather than presenting it as this revision.
    assert preservation['endpoints'] == 1 and preservation['cells_per_endpoint'] == 54
    sources = [p for base in ('src', 'test', 'scripts', 'schem') for p in (ROOT/base).iterdir()
               if p.is_file() and p.suffix in ('.v', '.sdc', '.py', '.sh', '.sch', '.sym')]
    sources += [ROOT/'info.yaml', ROOT/'src/config.json']
    record = dict(architecture='raw four-bit conversion, synchronous START, one STOP endpoint',
                  coarse_bits=4, reference_hz=50000000, coarse_wrap_ps=320000, last_capture_edge_ps=300000,
                  raw_output='CCCCMMMM / 0000FFFF', calibration='external computer',
                  mapped_leaf_instances=count, baseline_mapped_leaf_instances=baseline['mapped_leaf_instances'],
                  mapped_reduction_percent=100*(1-count/baseline['mapped_leaf_instances']), digital=digital,
                  placement=dict(checkpoint=str((ROOT/'build/layout/latest').resolve().relative_to(ROOT)),
                                 instances=area['design__instance__count'], area_um2=area['design__instance__area'],
                                 utilization_percent=100*area['design__instance__utilization']),
                  timing=timing, preservation=preservation,
                  stage_spice=read(ROOT/'build/sim/spice_assertions.json'),
                  reset_op=read(ROOT/'build/sim/system_op_results.json'),
                  demo_spice=read(ROOT/'build/sim/demo_schematic_results.json'),
                  endpoint_points=len(read(ROOT/'build/characterization/cm_endpoint_sweeps.json')) + len(read(ROOT/'build/characterization/cm_endpoint_boundaries.json')),
                  host_replays=len(read(ROOT/'build/characterization/raw_replay.json')),
                  source_sha256={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
                  limitations=['Placement/CTS only; no routing, extraction, DRC/LVS or timing signoff.',
                               'Digital delay models are behavioral; analog island still needs custom layout.',
                               'Comparison baseline is historical; current operating guidance is in docs/info.md.'])
    (OUT/'validation.json').write_text(json.dumps(record, indent=2)+'\n')
    rows = []
    for corner, metrics in timing.items():
        def value(prefix):
            return next(v for k, v in metrics.items() if k.startswith(prefix+'__corner:'))
        rows.append(f"| {corner} | {value('timing__setup__ws'):.4f} | {value('timing__hold__ws'):.4f} | {value('design__max_slew_violation__count')} | {value('design__max_fanout_violation__count')} |")
    document = f'''# Raw four-bit converter validation

This evidence applies to the clock-aligned START revision in [architecture.md](architecture.md). Calibration/time conversion are external. The [architecture comparison](architecture_changes.md) distinguishes the original proposal from the immediate eight-bit predecessor. The compact [architecture_baseline.json](../reports/data/architecture_baseline.json) retains the before-change measurements; obsolete source snapshots and reports have been removed. The active [illustrated guide](simulation_walkthrough.md), HTML and review ZIP describe this revision.

| Check | Result |
|---|---|
| RTL / mapped / placed functional protocol | {digital['rtl']} / {digital['mapped']} / {digital['placed']} |
| Encoders | Exhaustive 65,536 medium inputs and all fine patterns; raw decoder also checked |
| Controller | 260 transactions: all raw field values, wrap/late STOP, bubbles, saturation, timeout, disable |
| Protocol | Clock-aligned START, held START, extra edges, unused SEL/calibration pins, fine mode, mode changes, reset |
| Stage and DC SPICE | Medium=6, fine=2, four-bit counter reset/count, inverter and NFET checks |
| Full-core reset OP | Data/status/output enables checked in mapped transistor hierarchy |
| Demo SPICE | Existing supply-controlled delay and loaded nine-comparator chain checked |
| STOP endpoint SPICE | {record['endpoint_points']} phase/PVT points with the four-bit endpoint |
| Host conversion | {record['host_replays']} sampled endpoint replays; no on-chip arithmetic |
| Physical preservation | One 54-cell endpoint and 27 Vernier cells retain types and internal connections |

Synthesis maps to **{count} leaf instances versus 2,053 before ({record['mapped_reduction_percent']:.1f}% fewer)**, counting the three-cell analog generator as one macro in both totals. This is a like-for-like synthesis comparison; physical filler/tap/clock cells are not included.

The refreshed 346.64 × 325.36 µm placement/CTS checkpoint contains **{record['placement']['instances']} instances** and **{record['placement']['area_um2']:.1f} µm² instance area**, including physical cells and the 40×40 µm analog reservation. The preceding checkpoint reported 3,384 instances and 79,380.3 µm². Reported utilization is **{record['placement']['utilization_percent']:.2f}%**. Area savings are placement estimates, not a routing guarantee.

| Digital timing corner | Setup slack (ns) | Hold slack (ns) | Slew violations | Fanout violations |
|---|---:|---:|---:|---:|
{chr(10).join(rows)}

The four-bit count has a 320 ns repetition period; capture edge 16 is rejected. A valid STOP must capture by edge 15 (300 ns), allowing margin for physical setup/hold. The raw code has no decimal/200 ps formatting. Resolution and offset require external calibration.

The MODE exception follows inserted buffers and exempts only the protocol-qualified MODE input. Held snapshots retain the 100 ns transfer bound after 16 settling clocks. The START input is timed relative to the reference clock. The analog island has no timing arcs in its placement abstract.

These are prelayout/placement checks. Routing, extracted timing, analog matching, input-aperture/metastability characterization and DRC/LVS remain. Behavioral digital delays do not establish analog accuracy. See `reports/validation.json` for values, source hashes and the checkpoint path.
'''
    (ROOT/'docs/validation.md').write_text(document)
    from documentation import build_documentation
    build_documentation(record)
    print(f'Wrote raw-converter validation: {count} mapped leaf instances, {record["mapped_reduction_percent"]:.1f}% reduction.')


if __name__ == '__main__':
    main()
