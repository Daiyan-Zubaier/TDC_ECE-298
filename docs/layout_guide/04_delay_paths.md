# 4. Place and route the measurement paths deliberately

This chapter's main path uses the individual medium/fine standard cells already present in OpenROAD. You will supply their placement coordinates, keep them fixed through the flow, and inspect the resulting routes. You do not need to turn those lines into Magic macros to use this path.

## 4.0 What to reuse from `medium-line-layout`

The saved `origin/medium-line-layout` branch contains Magic, GDS, LEF and placement scripts for medium/fine blocks. Inspect it without switching branches or disturbing your current edits:

```sh
git show origin/medium-line-layout:layout/medium_line/place_medium.tcl
git show origin/medium-line-layout:layout/medium_line/sch_lvs.spice
git show origin/medium-line-layout:layout/fine_line/place_fine.tcl
```

| Old block | Current circuit | Consequence |
|---|---|---|
| Medium: 16 `dlyc_1` and 16 captures | 32 `dlyc_1` and 16 captures | Add a second delay per tap; old GDS is not a replacement for current RTL |
| Medium first physical tap labeled `D15` | First tap is `therm[0]` | Explicitly map labels when comparing or wrapping the macro |
| Fine: nine slow/fast/comparator stages, first output `D8` | Same basic stage types/count, first output `fine[0]` | Recheck connectivity, output ordering and loading against the current circuit |

The old scripts are useful examples of repeated cells, row orientation and fill/tie placement. Their saved verification is evidence about their old circuits. An updated macro needs fresh DRC/LVS/extraction.

If you choose to reuse finished delay-line macros, the flow also needs their LEF/GDS, electrical reference, interfaces, and macro placement configuration. You must replace the corresponding RTL implementations with macro views for physical synthesis; otherwise the design contains separate standard cells as well as an unused macro. The current `prepare_analog_layout.py` only integrates VCTRL as a macro, so adding medium/fine macros is a separate flow change. Finish one integration approach before mixing the two.

## 4.1 Inspect what actually exists

```sh
make layout-openroad
```

Use the instance search/selection controls to locate `stimulus`, `demo_vernier`, `stop_endpoint` and the four `boundary_*` buffers. Fit the chip, then zoom into a selected instance. Toggle routing layers and the row/instance displays to distinguish cells from wires. The current checkpoint is post-CTS, before completed signal routing: a connection line in the viewer can be a logical flyline, not fabricated metal.

![Actual preliminary OpenROAD placement](images/preliminary_placement.png)

This is the existing placement/CTS checkpoint. The large island rectangle is an abstract and the view is not completed mask geometry.

Export the exact names, positions, sizes, pins and rows:

```sh
./tools/layout openroad -exit docs/layout_guide/examples/export_inventory.tcl
```

Read `build/layout_tools/instances.csv`, `pins.csv` and `rows.csv`. The inspected rows have 0.56 µm sites and 3.92 µm height; use the values in your current database. Alternating rows have different orientation to align power rails. Copy exact instance names from the CSV, including escaped brackets. A guessed Verilog name may not be the OpenDB name.

The inventory is read-only. Keep your new placement plans under `layout/placement/`.

Create a worksheet containing only the 85 protected measurement cells. It starts at their current positions; it is not yet an improved placement plan:

```sh
mkdir -p layout/placement
python3 - <<'PY'
import csv
from pathlib import Path
rows = list(csv.DictReader(Path('build/layout_tools/instances.csv').open()))
critical = [r for r in rows if r['instance'].startswith(
    ('stop_endpoint/', 'demo_vernier/', 'boundary_'))]
assert len(critical) == 85, 'Check hierarchy/counts before using this worksheet'
fields = ['instance', 'x_um', 'y_um', 'orientation']
with Path('layout/placement/current_cells_v1.csv').open('x', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
    writer.writeheader()
    writer.writerows(critical)
PY
```

Keep that snapshot. Copy it to `fixed_cells.csv` for editing only after checking that you have not already created a plan with that name. Copy exact instance text, including literal backslashes before brackets. The inventory's `pins.csv` maps instance pins to nets; it does not contain pin rectangles. Inspect pin geometry in the OpenROAD GUI or cell LEF.

## 4.2 Make a placement sketch

Your plan must preserve:

| Structure | Exact functional cells | Placement/routing objective |
|---|---|---|
| Medium | 32 `dlyc_1`, two per tap; 16 `dffq_1` captures | Propagation order, short repeated tap-to-D routes, consistent loading |
| Fine | Nine `dlya_4` slow, nine `dlya_1` fast, nine `dffq_1` comparators | Paired stage geometry and comparable route environments |
| Other endpoint captures | Two `dffrnq_4`, four coarse `dffq_1` | Short reviewed event/capture paths and retained fanout |
| Boundary drivers | Four fixed `buf_4` | Retain type, connectivity and intended load |

For the fine chain, sketch nine adjacent stage regions. Put slow stage i, fast stage i and comparator i near each other. Feed the comparator CLK from slow and D from fast. Keep corresponding interstage routes on comparable layers with comparable via counts and neighbors. The slow and fast cell widths are different; equal cell-center spacing does not imply equal pin-to-pin wire length.

For the medium chain, place each pair of delay cells in order with its capture close to the tap. Avoid a serpentine layout that gives alternating taps very different routes unless extraction demonstrates acceptable bins. Keep the captured outputs' paths to the encoder sensible, but do not optimize them by changing capture-cell strength.

Leave room for power rails, well/tap rules and routable pin access. Keep the VCTRL island and its routes away from the normal VPWR row abutment. Keep fast clock/control routes from running alongside a measurement wire for long distances. Shielding also adds capacitance, so document and simulate any shielding choice.

### Turn the sketch into a repeatable stage pattern

For a medium stage, your repeating group contains `medium_a`, `medium_b`, and `medium_sample`. Trace these four connections on the sketch:

```text
previous stage → medium_a.I → medium_a.Z → medium_b.I
medium_b.Z → medium_sample.D
medium_b.Z → next stage's medium_a.I
captured   → medium_sample.CLK
```

For a fine stage, place `slow_cell`, `fast_cell`, and `compare` as a group. The previous slow/fast outputs feed their respective next cells. `slow_cell.Z` clocks `compare.CLK`; `fast_cell.Z` feeds `compare.D`. Draw these two paths separately so a D/CLK swap is visible before routing.

A three-row sketch is a useful first experiment: one row for each delay chain/cell role and one for captures. The inspected medium delays are 14.00 µm wide; captures are 16.24 µm. A 17.36 µm column pitch fits those cell widths, but **does not account for existing taps, blockages or route access**. Sixteen such columns span about 278 µm; nine span about 156 µm. These are packing calculations, not approved placement coordinates.

For example, the inspected checkpoint has taps at x=22.96, 62.16, … µm on y=50.96 µm and staggered taps at x=42.56, 81.76, … µm on the next row. A regular pattern beginning at x=22.4 µm would collide immediately. Inspect the current inventory, choose free intervals, and account for the tap pattern. Do not delete taps to make the sketch fit. Options include adjusting the stage pattern, using more rows, or revisiting floorplanning/tap insertion with the applicable rules.

Plan every stage, including transitions between row groups. A folded layout can have a long route at the fold; measure that stage explicitly after extraction. Also place the launch/capture cells and boundary buffers sensibly relative to the chains. Freezing those ten cells at their old positions while moving all 75 chain cells can create long new event/capture wires.

## 4.3 Use legal, repeatable coordinates

1. Start from actual row origins, orientations and site pitches in `rows.csv`.
2. Choose available row regions that fit the cell bounding boxes without overlap, including existing taps/macros and routing clearance.
3. Assign each critical instance a lower-left bounding-box coordinate and compatible orientation. Do not rotate standard cells by 90° to squeeze them in.
4. Save a CSV with the following header and one row per planned cell:

```text
instance,x_um,y_um,orientation
```

Use the exact exported instance name; the numeric coordinates must come from your plan, not from a generic tutorial. Include all critical cells in the eventual plan, not just the first stage. The original last stages have different loading: preserve that topology and characterize the result rather than adding unrequested dummy loads.

For each row, legal x positions follow `row_origin_x + k × site_width` for integer k. With a 3.36 µm row origin and 0.56 µm site, x=22.4 µm is on-grid because `(22.4−3.36)/0.56 = 34`. That only proves grid alignment; you still need the entire cell box to fit without overlap. Use the selected row's y and orientation, and inspect the resulting power-rail alignment.

Review the CSV in stage order, not alphabetic order (`[10]` sorts before `[2]`). Mark the stage index, row group and intended neighboring stage in your notes. Record why any stage breaks the repeated pattern so you know which extracted results need extra attention.

## 4.4 Apply the plan to a separate candidate

Start a fresh OpenROAD session from the **pre-CTS** detailed-placement state of the same run. This avoids moving an already built clock tree:

```sh
./tools/layout openroad -gui docs/layout_guide/examples/open_pre_cts.tcl
```

In its console, the working directory is the repository root:

```tcl
source docs/layout_guide/examples/apply_fixed_plan.tcl
tdc_apply_fixed_plan layout/placement/fixed_cells.csv build/layout_candidate/placement_v1
```

This procedure checks names/duplicates/numeric coordinates, applies the plan, sets those instances to `FIRM`, checks placement and writes **new** `.odb`/`.def` files. It refuses to overwrite candidate files. It does not modify the original checkpoint on disk. If the legality report shows overlaps, off-site cells or row errors, fix the plan and reload the original database before retrying with a new candidate name. A geometry legality check does not evaluate matching quality.

Read the console report before using the candidate. The helper may write files even when the placement checker reports a problem; a saved ODB is not evidence that the plan is legal. Check overlaps against taps, macros and other fixed cells first. If only movable control cells occupy the planned region, the surrounding placement must be legalized in the continuation run; confirm that it succeeds and that the protected cells retain their requested coordinates.

The pinned LibreLane `MANUAL_GLOBAL_PLACEMENTS` option gives **unfixed, non-legalized** placement hints. It is useful for exploration, but cannot alone guarantee that the final chain geometry stays put. For final control, apply your reviewed fixed placement at the intended flow point and verify positions again after legalization, CTS and routing. A future clean-from-source run must replay your plan; manual changes in one GUI session are not a reproducible constraint.

To continue a candidate, make a *copy* of the matching run's `state_out.json`, replace its `odb` and `def` paths with the candidate's absolute paths, and resume at the placement stage that must recheck/legalize the surrounding cells. Do not combine a candidate with state/Liberty/constraints from another run. The concrete continuation command is in [chapter 5](05_integration.md).

## 4.5 Review the actual routes

Fixed placement does not force matching routes. After routing, inspect and record for every paired stage:

- Pin-to-pin routes, metal layers, via counts, total length and neighboring aggressors.
- Extracted capacitance and resistance, including the comparator load and branch at each tap.
- Arrival times and slow-minus-fast delay; stage order must retain the intended catch-up behavior.
- Any detours near blockages, CTS cells, power straps, taps or the macro boundary.

Where automatic routing produces unacceptable differences, use deliberate route guides/blockages or reviewed manual metal routing, then repeat DRC, LVS and extraction. Do not claim matched routing just because the two chains look parallel at low zoom. A manually edited final GDS must become the version used for verification and submission; rerunning stream-out from an older ODB would erase those edits.

Use one row per stage in a route-review spreadsheet:

```text
stage,slow_route_um,fast_route_um,slow_vias,fast_vias,slow_layer,fast_layer,slow_arrival_ps,fast_arrival_ps,notes
```

For medium stages, replace slow/fast with the two delay segments and record the tap-to-capture branch. Do not fill arrival columns from wire length alone: measure them in an extracted circuit. If the chain is integrated as individual cells, a standalone extraction must include its actual routed wires and loads; extracting pristine library cells separately misses the interconnect you are trying to evaluate. Use a complete merged-GDS extraction or a carefully defined block boundary, and document which external loads are supplied by the bench.

Only `clk` belongs to ordinary clock-tree synthesis. The STOP capture and fine comparator clocks are measurement paths. Preserve the current asynchronous constraints and keep the 29 held-capture-to-result paths constrained. Do not remove warnings by declaring everything a false path.

The current capture clock net drives 21 loads against a library limit of 10. Do not insert a new buffer just to make the warning disappear: it changes aperture/loading and requires explicit electrical review. See [the physical audit](../layout.md) for this and the analog-port slew warnings.

Continue with [integration and routing](05_integration.md).
