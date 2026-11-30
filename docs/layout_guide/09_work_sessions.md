# 9. Work through the project in small sessions

Use this as the practical checklist alongside the chapters. A session is a unit of work, not a promised duration. Keep a revision folder and notes so you can stop and resume without losing which geometry belongs to which result.

## Session A: Learn the full loop on one cell

Read chapters 1–2 and run chapter 8 through the timestep comparison. Keep the library GDS, LVS report, RC netlist, both waveform tables and `comparison.json`.

You are ready to move on when you can point to the input/output pins in the layout, find the same ports in SPICE, identify the RC entries, and explain the measured timing difference. This is the point where you have actually done parasitic extraction and simulation; you need not wait for the full TDC.

## Session B: Build the VCTRL block

Use chapter 3's three-cell connection table and geometry worksheet. Place the cells and ties, check supply/well isolation, route one net at a time, and label the five ports. Save editable geometry and the placement/routing notes in `layout/tdc_vcd/work/`.

Use chapter 6 for DRC/LVS and chapter 8 for RC extraction plus the standalone `vcd` comparison. Then check the actual Vernier/status load in a copied bench. Export a consistent GDS/LEF pair only after resolving the relevant errors. Create the integration selection `macro.json` with those reviewed paths.

Deliverable: a real supply island and its evidence, replacing the empty reservation. The guide does not supply final well/tap geometry: your PDK-based layout choices must realize the specified two supply domains.

## Session C: Plan the measurement cells

Generate the inventory and 85-cell worksheet in chapter 4. Inspect the old branch's placement ideas without switching your current branch. Account for the extra medium delay per tap and the different output names.

Draw stage groups, find legal rows/free intervals, and fill in `fixed_cells.csv`. Check grid alignment, whole-cell boxes, taps, macro clearance, and event/capture fanout. Apply the plan to a fresh pre-CTS candidate. Read the legality report and inspect the positions in the GUI.

Deliverable: the exact CSV/Tcl, candidate ODB/DEF, and a sketch of the expected routes. A CSV copied from the original placement is an inventory, not evidence of a new ordered layout.

## Session D: Integrate and route

Follow chapter 5 with the real macro selected. Use matching state/configuration files, resume before CTS, and let the flow rebuild the clock tree and routes. Inspect congestion and pin access as they arise. Keep the final state and exported views under a new revision name.

Deliverable: a routed top-level GDS with real child geometry. Check the retained measurement cell types/connections and actual supply routing. Do not substitute the old `build/layout/latest` checkpoint when inspecting final artifacts.

## Session E: Measure what the routing changed

Run DRC/LVS on the final merged GDS. Extract the measurement paths, including their routed wires and receiving loads. Use the component comparisons to isolate problems; extend the bench to observe internal stage arrival times where needed.

Sweep interval and operating conditions. For each code transition, save the interval bracket and sampled bits. Inspect bubbles, saturation, ambiguous captures and any slow/fast order changes. Halve the timestep where it could affect conclusions.

Deliverable: RC netlists, waveforms, stage/bin measurements and a list of layout changes or accepted results. When you change a route, repeat extraction and the affected tests on the new revision.

## Session F: Complete the system evidence

Connect the final extracted top to a separate system bench using section 6.5's port/node mapping checklist. Run normal and demo modes, repeat/rearm, reset/disable, invalid captures and timeout cases. Regenerate calibration from the extracted data and check reconstruction error.

Keep final digital timing reports that actually use the routed SPEF, plus the geometry and electrical checks from this same revision. Use chapter 7 to assemble the release bundle.

Deliverable: a checked system candidate. A full-system extracted runner is still a project-specific integration task; the supplied component runner and the separate prelayout regression do not automatically provide it.

## If you get stuck

| Symptom | Bring back to the previous step |
|---|---|
| No physical child geometry after GDS import | Macro/library GDS paths and selected top cell |
| Supply or body mismatch in LVS | Chapter 3 net table, well/tap geometry and labels |
| Placement overlap | Current rows, fixed tap/macro boxes and the exact CSV row |
| Unrouted macro pin | LEF pin rectangle/layer, obstruction and surrounding clearance |
| No R/C in extracted SPICE | Extraction log, selected full geometry and RC settings |
| Runner rejects ports | Actual `.subckt` header and canonical-to-extracted mapping |
| Simulator produces no measurements | `simulation.log`, model includes and actual waveform transitions |
| DRC/LVS pass but codes are wrong | RC loading, stage arrival order, capture aperture and timestep |

Save the smallest failing example, its command and its log. That makes the next fix a specific layout or circuit decision.
