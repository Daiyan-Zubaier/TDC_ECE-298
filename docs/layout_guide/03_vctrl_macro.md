# 3. Build the voltage-controlled supply island

**Completed local example:** [the routed macro record](../../layout/tdc_vcd/README.md) contains this project's finished 40×40 µm candidate, the seven original DRC markers and their fixes, the routing Tcl, and repeatable verification commands. Use `make vctrl-open` to inspect it. The tutorial below remains useful for understanding or revising that implementation.

This is the first real custom-layout task. Keep the circuit in [tdc_vcd.v](../../src/tdc_vcd.v) unchanged. Your job is to realize its existing cells and connections physically. The generated [tdc_vcd.spice](../../synth/tdc_vcd.spice) is the electrical reference.

## 3.1 Write down the connections before drawing

| Instance | Master | I | Z | VDD and VNW | VSS and VPW |
|---|---|---|---|---|---|
| `delay_1` | `gf180mcu_fd_sc_mcu7t5v0__dlya_1` | `I` | `delayed_1` | `VCTRL` | `VGND` |
| `delay_2` | `gf180mcu_fd_sc_mcu7t5v0__dlya_1` | `delayed_1` | `delayed_2` | `VCTRL` | `VGND` |
| `restore_level` | `gf180mcu_fd_sc_mcu7t5v0__buf_4` | `delayed_2` | `Z` | `VPWR` | `VGND` |

The macro exports exactly **I, VCTRL, Z, VPWR, VGND**; read the generated `.subckt` header for the current ordering. Do not rename VCTRL to VDD or make it a global core-power label. Keep VCTRL and VPWR separate in layout, extracted SPICE and LEF.

Before opening the editor, make a one-page worksheet in `layout/tdc_vcd/work/notes.md`. Record the three instance names above, their master names, the five exported ports, and your revision name. Add a sketch showing the two supply regions and the input-to-output direction. Keep this next to Magic while you work.

```mermaid
flowchart LR
  I --> A[delay_1: dlya_1]
  A --> B[delay_2: dlya_1]
  B --> C[restore_level: buf_4]
  C --> Z
  VCTRL --> A
  VCTRL --> B
  VPWR --> C
```

The drawing omits ground and body wiring for readability; the table is the complete supply/body specification.

## 3.2 Inspect the real cell geometry and plan isolation

1. Open both masters in Magic and inspect their N-well, power rails, tap locations and actual geometry extents. Use full `mag` or imported GDS geometry, never a LEF/maglef rectangle for extraction.
2. Read the pinned cell LEF dimensions and the corresponding GDS. Wells can extend beyond a LEF placement boundary, so a gap between rectangles is not necessarily the same gap between wells.
3. Sketch two voltage domains: the two delay cells on VCTRL and the restorer on VPWR. Both use VGND for the p-side body/ground connections.
4. Plan how each well is physically contacted, how the common substrate is tied, and how supply tracks enter without crossing into the wrong rail.
5. Have the isolation/tap/guard-ring plan reviewed against the actual PDK rules before routing the island into a normal core-power row.

The library's [physical specification](https://gf180mcu-pdk.readthedocs.io/en/latest/digital/standard_cells/gf180mcu_fd_sc_mcu7t5v0/spec/physical.html) identifies 5 V devices and the outside-deep-N-well option. The [N-well rules](https://gf180mcu-pdk.readthedocs.io/en/latest/physical_verification/design_manual/drm_07_05.html) give a **1.7 µm different-potential outside-DNWELL N-well spacing for the 5 V/6 V case**. This is a well-edge rule, not a complete cell-spacing recipe. Other tap, implant, diffusion, latch-up and reliability rules still apply. A common enclosing deep N-well can electrically join N-wells; it must not be assumed to isolate VCTRL from VPWR.

Ordinary filler or endcap insertion can reconnect wells/rails across the isolation gap. Select any physical-only cells deliberately, connect their taps, and include their geometry in extraction. Do not add an arbitrary deep well or cut pieces out of a standard-cell master to make the picture look isolated.

Use this inspection table rather than selecting coordinates by eye:

| Record for each master | How it affects your layout |
|---|---|
| Cell width/height and permitted orientation | Placement origin and bounding box |
| N-well edge on every side | Actual spacing between VCTRL and core-power wells |
| VDD/VNW and VSS/VPW contact locations | Where rails and body ties must physically connect |
| I/Z pin rectangles and metal layers | Signal-route landing areas and via stacks |
| Existing taps/endcaps and their connections | Whether abutment preserves the intended supply domain |

The two delay cells may share their VCTRL supply region; the restorer belongs to VPWR. For a first sketch, put the delays together and the restorer across a deliberate separation. Measure that separation between the actual well edges, then check the other applicable rules. A numeric gap between LEF boxes is not enough information to approve this arrangement.

## 3.3 Create your parent cell and place instances

```sh
mkdir -p layout/tdc_vcd/work
./tools/layout --workdir layout/tdc_vcd/work magic
```

In Magic, start a new parent named `tdc_vcd`. Use the box to position each cell and `getcell` to instantiate its library master. For example, the following shows the **editing operation**, not approved final coordinates:

```tcl
load tdc_vcd
box values 5um 5um 5um 5um
getcell gf180mcu_fd_sc_mcu7t5v0__dlya_1
identify delay_1
```

Repeat for `delay_2` and `restore_level`, using coordinates from your reviewed floorplan. `identify` names the selected instance. `select top cell`, `expand`, `view` reveal the parent and children. Verify which cell is being edited before painting; keep edits in the parent so the library masters remain intact.

Build incrementally:

1. Place `delay_1`, expand it, and identify each physical pin.
2. Place `delay_2`. Check well/rail continuity within the VCTRL region before adding signal metal.
3. Place `restore_level` in the VPWR region. Inspect the isolation gap with wells and metal visible separately.
4. Save the parent as a new revision and run DRC. Resolve placement/abutment problems before wiring.
5. Record each instance's coordinate and orientation in your notes or a Tcl placement script. Reopening the saved parent must reproduce what you inspected.

Do not rename a saved revision and then accidentally export the wrong top cell. Editable backups can have revision suffixes; the final integrated macro must still export the physical top `tdc_vcd`.

The existing 40×40 µm reservation and parent position `(30,240)` are starting assumptions. Check whether the actual isolation, wires and pin access fit. If they do not, revise the macro outline and parent placement together within the same 1×2 tile; do not silently scale geometry or claim another tile allocation.

## 3.4 Route and label one net at a time

1. Connect `delay_1.Z` to `delay_2.I` and `delay_2.Z` to the restorer input with short, direct signal routes. Keep the input/output routes away from noisy clock/control wires where possible.
2. Route VCTRL to **both VDD and VNW** of the two delay cells. Route VPWR to both VDD and VNW of the restorer. Route every VSS/VPW and required ground tap to VGND.
3. Add actual contacts/vias with the required enclosure at each layer change. A label touching an abstract pin does not guarantee a physical connection to the transistor.
4. After each small routing change, run DRC and use connectivity selection to inspect the connected region. If selecting VCTRL lights up the VPWR metal, find the short immediately. Also inspect well continuity; metal-only tracing is not sufficient.
5. Make five clearly accessible top-level pin shapes. Label them `I`, `VCTRL`, `Z`, `VPWR`, `VGND` and turn the labels into ports. Explicit port indices can match the SPICE ordering, but always inspect the extracted header; never assume drawing order is netlist order.
6. Save your `.mag` and placement/routing notes. Record any added taps/filler in the verification notes; do not change the three functional cells.

Use a port's direction/class and LEF `USE` consistently. VCTRL carries analog supply current; it must not enter the parent's VPWR power-grid connection. The original LEF's signal/power positions are proposals, not geometry that your finished macro is required to fake.

For each connection, zoom into the source pin, identify its actual layer, draw a legal-width route, and overlap the destination pin with the required contact/via enclosure. Use the chapter 2 wire/via exercise as the editing pattern; substitute coordinates and widths taken from your real pins and the PDK. Then select the connected net and inspect both ends. A different-colored overlap with no via is an open connection.

Keep a short net-by-net checklist:

| Net | Required endpoints | Quick visual check |
|---|---|---|
| I | Input port → `delay_1.I` | Port reaches the real cell pin |
| delayed_1 | `delay_1.Z` → `delay_2.I` | Exactly those signal pins |
| delayed_2 | `delay_2.Z` → `restore_level.I` | Crosses the supply-region gap without joining rails |
| Z | `restore_level.Z` → output port | Accessible to the parent router |
| VCTRL | VDD and VNW of both delays | No VPWR metal or well connection |
| VPWR | VDD and VNW of restorer | No VCTRL metal or well connection |
| VGND | All VSS/VPW pins and required ground ties | No missing body connection |

Visual inspection helps find mistakes; extraction/LVS decides whether the physical connections actually match this table.

## 3.5 Verify and export the real macro

Follow [chapter 6](06_verification.md) for separate DRC, extracted LVS and parasitic extraction. Inspect both supply domains in the extracted circuit. Check for absent or shorted body pins, unmatched devices, undefined cells and accidentally global supply labels.

Create `layout/tdc_vcd/final/` only for a reviewed candidate. It should contain:

- `tdc_vcd.gds`: real geometry with the correct top cell and all needed children.
- `tdc_vcd.lef`: actual outline, accessible pins and complete routing obstructions derived from that geometry.
- `tdc_vcd.lib`: reviewed flow interface, with its analog timing limitations stated. The placeholder file has no characterized arcs and cannot establish analog timing closure.
- DRC/LVS logs, extraction settings, file hashes and electrical results, or an index pointing to them.

To assign a port's properties in Magic, put the box over its label and use `port class input` / `output` / `inout`, then `port use signal` / `analog` / `power` / `ground` as appropriate. I is input/signal, Z is output/signal, VCTRL is inout/analog, VPWR is inout/power, and VGND is inout/ground. Check the exported LEF rather than relying only on the displayed text.

Create the output directory from a terminal, then export from the Magic session working in `layout/tdc_vcd/work`:

```sh
mkdir -p layout/tdc_vcd/final
```

```tcl
load tdc_vcd
save tdc_vcd
gds write ../final/tdc_vcd.gds
lef write ../final/tdc_vcd.lef
```

Read the LEF's `SIZE`, `PIN`, `PORT` and `OBS` sections. Compare them with the actual GDS in KLayout. Ensure the macro outline covers the real geometry, pins are reachable on the specified layers, and obstructions prevent the parent router from shorting hidden internal wires. `lef write` is an initial abstract generator, not proof that the result is ready for routing. If setting a fixed outline in Magic, calculate it in the active technology's units and check all geometry against it; never shrink the outline to make an oversized macro appear to fit.

For early integration experiments, the existing `layout/tdc_vcd/tdc_vcd.lib` can serve as an explicitly **interface-only** starting file. Copy it into the candidate directory, retain its uncharacterized-model warning, and update area/pin information to match the candidate after review. Its placeholder capacitances and absent analog timing arcs are not measured values. Extract and characterize actual loading, and use electrical simulation for the VCTRL-dependent path; do not fabricate Liberty arcs or claim timing closure through the analog island.

The standard library GDS is available under `libs.ref/gf180mcu_fd_sc_mcu7t5v0/gds/`. Inspect that geometry in KLayout as well. Compare streamed-out cell geometry against the pinned original, especially if Magic reported mask-hint/import warnings. Do not blindly replace vendor cell geometry with an unverified regenerated version.

Finally simulate the extracted island loaded by the actual Vernier path. Sweep VCTRL and PVT, measure both supplies, and include pad/switch/source impedance when it is available. The restoring buffer is not a qualified level shifter: output voltage alone does not establish acceptable leakage/current. Do not derive a safe external voltage/current range from the ideal-source plots.

Start with [chapter 8's standalone VCTRL comparison](08_extracted_simulation.md#86-run-a-tdc-component-comparison) to debug basic operation at the same 5 fF load as the reference. Then replace that artificial load in a copied bench with the Vernier/status inputs and their wires. The standalone result is useful for debugging, but it is not the loaded system result.

Before chapter 5, collect the actual GDS/LEF, LVS log, DRC reports, extraction command file, and comparison directory. Check that the GDS top, LEF macro, Verilog interface and SPICE reference are all named `tdc_vcd` and that each file corresponds to the same revision.

Proceed to [measurement-path placement](04_delay_paths.md) and then [macro integration](05_integration.md).
