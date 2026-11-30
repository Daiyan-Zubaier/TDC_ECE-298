# 7. Before tapeout, and when something goes wrong

## Candidate review record

Make one record per candidate revision. Start from [review_record.md](examples/review_record.md). Fill in actual filenames, hashes, logs and unresolved findings rather than only marking boxes.

| Checkpoint | Required evidence |
|---|---|
| Circuit preserved | Same functional cell types/connectivity, bus/pin ordering and two independent modes |
| Macro real | Actual GDS with all child geometry; LEF pins/outline/obstructions agree |
| Supply island | Reviewed physical VCTRL/VPWR isolation, body contacts, taps and substrate strategy |
| Delay geometry | Reviewed ordered placement, route/via/loading comparison, no unintended resizing/buffering |
| Power | Correct supplies at each physical pin, connected rails and reviewed current/voltage-drop capacity |
| DRC | Applicable rule decks run on exact final GDS, logs/markers reviewed, no unexplained violations |
| LVS | Exact final geometry matches intended devices/connections; no accidental black-box pass |
| Extraction | Documented settings, real R/C where required, no missing model or double-counted cell |
| Electrical tests | Extracted island, chains, capture and full-system cases across declared conditions |
| Calibration | LUTs/offsets regenerated from relevant extracted conditions, uncertainty and sampling bounds retained |
| Digital timing | Actual resolved constraints and routed parasitics; setup/hold/snapshot paths checked |
| Reliability | Applicable antenna, density, well/tap, pad current, supply sequencing and latch-up review |
| Integration | Correct GF180 analog template, 1×2 boundary, one UA0 allocation, correct top/module/ports |
| Release consistency | GDS, LEF, interface stub and reports all correspond to one reviewed revision |

A novice can follow the tool operations, but the voltage-isolation and reliability decisions deserve an experienced GF180/layout reviewer. In particular, the current restoring buffer's static current and analog pad/source impedance have not been qualified. Do not infer approval from a passing standard-cell LVS exercise.

## What is still unresolved in this repository

The real VCTRL island and complete parent block are now routed. The [routed evidence bundle](../../layout/routed/README.md) records clean local DRC/LVS/antenna checks, preserved placement/connectivity and nine-corner digital timing. The original 442 electrical cases remain **prelayout evidence**; routed results are reported separately.

- The repeated placement does not guarantee identical interconnect or equal bins. Dense extracted delay-bin, PVT/mismatch, aperture and metastability calibration remain.
- The capture signal intentionally retains 21 sinks. It passes routed slew/capacitance checks, but its capture skew/aperture still needs electrical characterization.
- Pad/switch/source impedance, supply sequencing, whole-block current and power-grid IR/EM need realistic integration models.
- Chip-level density/fill, current shuttle precheck and final reliability review remain before fabrication.

## Final file handoff

The existing manual GitHub flow expects:

```text
gds/tt_um_daiyan_elisa_tdc.gds
lef/tt_um_daiyan_elisa_tdc.lef
src/tapeout_interface.v
info.yaml
```

The first two must be the completed **top-level** layout, not just `tdc_vcd`, a DEF placeholder or a library test cell. Verify the actual shuttle rules/precheck revision before submission. The declared allocation remains 1×2 and one analog pin; neither this guide nor an extra template port grants more resources. The general [Tiny Tapeout analog page](https://tinytapeout.com/specs/analog/) includes process-specific sections; its SKY130 ratings and dimensions must not be applied to GF180.

Keep the guide's release record and underlying physical evidence with the project. Commit/push/publish only when you choose to do so; none of those actions is performed by the setup or practice commands.

## Troubleshooting

| Symptom | What to check next |
|---|---|
| Magic says `scmos` | Wrong rcfile/PDK path; reopen with `./tools/layout magic` |
| KLayout shows a startup Tip | Read/dismiss the dialog; it can block a startup script. This is not a failed tool install |
| Window cannot connect to display | Desktop `DISPLAY`, existing Xauthority cookie, SSH forwarding; see chapter 1 |
| Only a rectangle appears for a cell | Hierarchy may be collapsed, or you loaded LEF/maglef instead of transistor geometry |
| Geometry is 10× too large/small | Check file units, `magscale`, technology and explicit `um` coordinates; do not blindly rescale |
| Different nets highlight together | Same-layer metal short, overlapping vias, reused global labels, or joined wells |
| LVS says no devices | Wrong top cell, abstract-only view, missing children or incorrect technology extraction |
| LVS matches only a black box | Load full geometry/reference definitions and require device-level comparison |
| LVS reports pin mismatch | Compare the actual `.subckt` headers and physical port labels; bus/rail order matters |
| DRC passes but circuit fails | Run LVS, inspect supplies/body bias, then simulate extracted parasitics |
| Fine code changes with timestep | Treat it as numerical sensitivity; refine and compare before claiming resolution |
| Fixed cells move after rerun | The plan was only a global-placement hint, or it was never replayed into that run |
| Macro disappears in final GDS | Missing `EXTRA_GDS`, wrong top-cell name, empty hierarchy or an export-path mismatch |
| Power check passes but VCTRL is shorted | ODB checks see abstract pins; inspect/extract the real macro's wells and metal |
| `layout-start` ignores final files | Confirm `layout/tdc_vcd/macro.json` exists and selects the reviewed files |
| A tool exits zero but printed errors | Read the detailed log; Tcl and rule runners can report errors/violations without a failing shell status |

When asking a classmate or instructor for help, bring the smallest failing layout, exact tool/PDK versions, command, log, top-cell name and the intended connection table. “The picture looks wrong” is much harder to debug than a named DRC rule or mismatched net.
