# 5. Integrate the real macro and route the chip

## 5.1 Know what the existing command does

`make layout-start` prepares `src/config_merged.json`, then runs LibreLane only through `OpenROAD.ResizerTimingPostCTS`. It creates a new run and updates `build/layout/latest`. It does not finish routing, construct the VCTRL island, or establish tapeout readiness.

You should arrive here with a real VCTRL GDS/LEF and a placement plan for the measurement cells. The sequence is: integrate the real macro, obtain a matching pre-CTS state, apply the plan, rebuild CTS, route, then inspect the actual exported geometry. Do not try to complete the chip around the empty reservation and call that the final layout.

The preparer now creates reservation files **only when they are absent**. It preserves existing `layout/tdc_vcd/` files, including your placement file. Without `macro.json`, it still uses the reservation configuration and supplies no real macro GDS. Creating a file named GDS is not sufficient: review it first.

## 5.2 Select a completed macro explicitly

After completing and reviewing chapter 3:

```sh
cp docs/layout_guide/examples/macro.json.example layout/tdc_vcd/macro.json
```

Edit the paths to your actual reviewed artifacts. They are relative to the repository root. Keep `module` as `tdc_vcd`. The default example selects:

```json
{
  "module": "tdc_vcd",
  "lef": "layout/tdc_vcd/final/tdc_vcd.lef",
  "gds": "layout/tdc_vcd/final/tdc_vcd.gds",
  "lib": "layout/tdc_vcd/final/tdc_vcd.lib",
  "spice": "synth/tdc_vcd.spice",
  "placement": "layout/tdc_vcd/placement.cfg"
}
```

The preparer requires every selected file to exist and be nonempty inside the checkout. It passes those views as `EXTRA_LEFS`, `EXTRA_GDS`, `EXTRA_LIBS`, `EXTRA_SPICE_MODELS` and the macro placement configuration. It does not certify their contents. The SPICE selection remains the **authoritative reference** for LVS, rather than an extracted netlist compared against itself.

The original placement entry is `stimulus 30 240 N`: instance name, x, y, orientation. Open the parent floorplan and check the real macro's outline at that location. If its reviewed width, height or pin locations differ from the reservation, update the LEF and placement file together. In the generated `src/config_merged.json`, verify that `EXTRA_GDS` points to your real GDS, the LEF/Liberty paths point to the same revision, and `stimulus` is still the selected macro instance.

Archive `macro.json`, the placement CSV/Tcl and the resolved configuration with the candidate's notes. That tells you which physical inputs produced the run; a screenshot alone cannot reproduce it.

Confirm that there is one macro definition and one standard-cell definition per circuit in the resulting LVS sources. Keep the generated Verilog macro interface, physical top cell, LEF macro name and SPICE name identical. Read the generated config; do not edit it as the persistent source.

## 5.3 Review boundary and power integration

1. Preserve the pinned analog 1×2 DEF boundary and all fixed pin locations. The inspected footprint is 346.64×325.36 µm. It is not a generic SKY130 tile.
2. Keep one allocated analog signal: UA0 carries VCTRL. Extra UA shapes in the template do not allocate extra external pins.
3. Check the actual macro orientation and accessible pins against `placement.cfg`. The current `stimulus 30 240 N` is a reservation placement, not an approved final location.
4. Keep `PDN_MACRO_CONNECTIONS` limited to the macro's VPWR/VGND pins. VCTRL must remain a separate route from UA0. Inspect both the ODB connection and the physical metal/well result.
5. Confirm the macro LEF obstructs all occupied routing areas, while exposing the real pins. Inspect the merged GDS to make sure every child has geometry, not empty cells or black boxes.
6. Keep the current signal routing limit (`Metal4`) and pinned technology/template settings unless a reviewed shuttle requirement demands a change. Do not import another process's metal or pad rules.

Treat VCTRL routing as a supply-current path even though the parent sees a macro pin. Inspect its width, vias, route length and voltage drop under the extracted load. A connection in the database establishes connectivity; it does not establish that the route supplies the required current with acceptable resistance.

## 5.4 Run a new placement and audit it

```sh
TDC_RUN_TAG=layout_macro_v1 make layout-start NETLISTS=prebuilt
make physical-check layout-audit power-check test-placed NETLISTS=prebuilt
```

Choose a new tag each time; do not overwrite the earlier audited run. These checks cover cell/connectivity preservation, digital timing, abstract power connectivity and functional protocol. Inspect warnings and remember that placed functional tests use timing surrogates.

Apply the reviewed fixed-cell plan to the pre-CTS checkpoint using chapter 4. A durable flow must replay fixed placement before CTS, then preserve and recheck it afterward. Do not reuse an already built clock tree after moving its loads.

## 5.5 Continue a reviewed candidate toward routing

First prepare a new state file whose `odb` and `def` point to your candidate. This example copies the matching **pre-CTS** state used by `open_pre_cts.tcl`:

```sh
python3 - <<'PY'
import json
from pathlib import Path
root = Path.cwd()
run = (root/'build/layout/latest').resolve().parent
stages = list(run.glob('*-openroad-detailedplacement/state_out.json'))
assert len(stages) == 1, stages
state = json.loads(stages[0].read_text())
prefix = root/'build/layout_candidate/placement_v1'
for kind in ('odb', 'def'):
    path = prefix.with_suffix('.' + kind)
    assert path.is_file(), path
    state[kind] = str(path)
(prefix.parent/'state.json').write_text(json.dumps(state, indent=2)+'\n')
PY
```

Use the pinned frontend and an explicit initial state. For a candidate requiring legalization and CTS replay:

```sh
export PATH="$HOME/.local/share/tdc-tools/venv/bin:$PATH"
export PDK_ROOT="${PDK_ROOT:-$HOME/.local/share/tdc-tools/pdk}"
librelane --docker-no-tty --dockerized --manual-pdk --pdk gf180mcuD \
  --pdk-root "$PDK_ROOT" --run-tag routed_candidate_v1 \
  --with-initial-state build/layout_candidate/state.json \
  --save-views-to build/layout_candidate/final_v1 \
  --from OpenROAD.DetailedPlacement -j 4 src/config_merged.json
```

This is a continuation recipe for your future candidate, **not a command whose successful full-chip signoff is claimed here**. Review the flow's resolved stage list and logs. The selected candidate must come from the pre-CTS state. Do not substitute the post-CTS `latest` database into this recipe; that could duplicate or retain a stale clock tree.

The existing template disables KLayout DRC/XOR. Finishing the default flow therefore does not mean those checks ran. Execute the applicable foundry/shuttle checks separately and record their scope. Run the actual merged-GDS comparison, rather than trusting the names of steps or the final “flow complete” line.

### What to inspect while the flow progresses

| Stage | What you inspect | If it fails |
|---|---|---|
| Detailed placement | Legal cells, requested critical coordinates retained, no tap/macro overlap | Fix the plan or surrounding floorplan; do not move/delete taps blindly |
| CTS and repair | Clock tree belongs to this placement; measurement cell types/connections retained | Check constraints and preservation settings before accepting repairs |
| Global routing | Congested regions, long detours, macro pin access | Revise spacing/placement or routing constraints; preserve circuit topology |
| Detailed routing | Unrouted nets, shorts, spacing/via violations | Inspect the actual markers and obstructed pins |
| Extraction/STA | Real routed parasitics, resolved capture-to-result paths, remaining violations | Use the reports for this candidate, not the old post-CTS checkpoint |
| Stream-out | Real VCTRL and library-cell geometry present in the top GDS | Fix macro view paths or hierarchy before final verification |

The installed `librelane --help` documents `--from`, `--to`, `--with-initial-state`, and `--save-views-to`. Use a new run tag/output directory for each revision. If a step fails, start with its own log and input state. Avoid rerunning from a later step using files left over from a different candidate.

### Find the final artifacts without guessing filenames

After the run, inspect its stage states:

```sh
python3 - <<'PY'
import json
from pathlib import Path
run = Path('src/runs/routed_candidate_v1')
states = sorted(run.glob('*-*/state_out.json'),
                key=lambda p: int(p.parent.name.split('-', 1)[0]))
assert states, 'No completed step states in this run'
path = states[-1]
state = json.loads(path.read_text())
print('Last completed state:', path)
for key in ('gds', 'lef', 'odb', 'def', 'nl', 'pnl', 'spef', 'sdf'):
    print(key, state.get(key))
PY
```

The last completed state might belong to a failed partial run. Confirm the flow log finished the intended steps and inspect whether the required views are present. SPEF can be a dictionary of corners rather than one filename. Keep its corner information.

Open the reported final GDS with `./tools/layout klayout <actual-gds-path>`. Expand the top hierarchy and inspect `stimulus` internally, each measurement chain, the fixed boundary pins and the supply routes. In OpenROAD, read the reported routed ODB rather than using `make layout-openroad`, whose default still points at the earlier checkpoint.

For structural checks, use the reported netlist/ODB paths explicitly:

```sh
make physical-check NETLISTS=prebuilt PLACED_NETLIST=src/runs/YOUR_RUN/YOUR_STAGE/tt_um_daiyan_elisa_tdc.pnl.v
TDC_CHECK_ODB=src/runs/YOUR_RUN/YOUR_STAGE/tt_um_daiyan_elisa_tdc.odb make power-check
```

Replace `YOUR_RUN/YOUR_STAGE` with paths printed by your state; they are placeholders, not executable filenames. The standard audit tools write into `build/layout_audit/`, so archive that directory by candidate before checking another revision. Their structural/power checks remain useful after routing. `scripts/layout_audit.py` currently invokes `OpenROAD.STAMidPNR`: its placement-oriented timing result does **not** replace final STA that actually reads the routed SPEF. Keep and inspect the resumed flow's final extraction/STA reports as well.

## 5.6 Preserve one coherent final candidate

Keep GDS, LEF, ODB/DEF, netlists, constraints, macro views, extraction outputs and reports together by revision. Record hashes of the files you checked. If you manually edit GDS after routing, extract and verify that edited GDS; the old ODB/SPEF no longer proves the final geometry. Never submit one revision's GDS with another revision's LEF or LVS report.

At this point you can say “I have a routed candidate” when the intended flow completed, the geometry is present and all nets are routed. You can say “the candidate is verified” only after chapter 6's physical checks and extracted electrical tests. Fixing a failing extracted result is part of layout work; it may send you back to chapter 3 or 4.

Continue with [verification](06_verification.md).
