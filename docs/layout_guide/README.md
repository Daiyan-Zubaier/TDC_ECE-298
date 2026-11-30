# Lay out this TDC, starting from zero

This guide walks through layout and parasitic simulation. The [VCTRL macro now has a completed local implementation](../../layout/tdc_vcd/README.md), with routing Tcl, real GDS/LEF and verification evidence. The [complete block is now routed and checked](../../layout/routed/README.md), with the exact rebuild commands and remaining analog/shuttle signoff listed there. The chapters below explain the operations used to build and revise those layouts.

It is written for this repository's **GF180MCU D, 7-track `gf180mcu_fd_sc_mcu7t5v0`, 1×2 tile, one-analog-pin TDC**. The reference clock remains 50 MHz. You will assemble existing standard cells, build the small VCTRL supply island, and control the geometry of the measurement paths. You do not need to redraw all the chip's transistors.

The older placement-only checkpoint is retained as history. `layout/routed/final/` contains the completed local route with the real macro, fixed measurement-cell placement and extracted interconnect. The real macro is selected through `layout/tdc_vcd/macro.json`.

## Read and do these in order

| Step | Chapter | What you should have when finished |
|---|---|---|
| 0 | [What layout means](00_basics.md) | An understanding of layers, cells, wells, routing, DRC, LVS and extraction |
| 1 | [Tools and installation](01_tools.md) | Working Magic, KLayout, Netgen and OpenROAD with the correct PDK |
| 2 | [First Magic session](02_magic_practice.md) | A saved wire/via exercise and an extracted library cell that passes LVS |
| 3 | [Build the VCTRL island](03_vctrl_macro.md) | A reviewed three-cell macro with separate supplies, geometry, ports and verification |
| 4 | [Place the measurement paths](04_delay_paths.md) | An explicit placement plan and reviewed routing for the medium/Vernier/capture structures |
| 5 | [Integrate and route the chip](05_integration.md) | A complete routed design using the real macro and unchanged Tiny Tapeout boundary |
| 6 | [Check and simulate the layout](06_verification.md) | DRC/LVS, extracted electrical results, calibrated data and timing reports |
| 7 | [Before tapeout; troubleshooting](07_checklist.md) | A reviewed release bundle and a clear record of unresolved issues |
| Worked example | [Extract a block and compare its timing](08_extracted_simulation.md) | Separate prelayout/RC simulations, waveforms, measurements and file hashes |
| Work sessions | [From first exercise to a completed candidate](09_work_sessions.md) | Small tasks, exact deliverables and checks before moving on |

[Command examples](examples/) accompany the chapters. [References](references.md) link to the tool authors and foundry documentation. Commands shown in a `sh` block go in a Linux terminal; commands shown in a `tcl` block go in the named tool's console unless a script filename is given. Run terminal commands from the repository root unless instructed otherwise. Do not type the Markdown backticks.

## What you can do now

After chapters 1–2, work through chapter 8 using the library delay cell. This completes the loop **geometry → LVS → RC extraction → ngspice → timing comparison** before you try to debug a custom layout. You can repeat this loop on a completed block without waiting for the whole chip.

The main integration path in this guide keeps the medium/fine cells inside OpenROAD and fixes their placement deliberately. Only VCTRL is a separate physical macro. The old `medium-line-layout` branch is useful reference work; its medium block has one delay cell per tap, whereas this design has two. Chapter 4 explains both that difference and what changes if you choose finished delay-line macros instead.

| Completed locally | Remaining signoff |
|---|---|
| Routed VCTRL macro, integrated parent DRC/LVS and macro RC comparisons | Realistic pad/switch/source impedance and power-grid IR/EM |
| Legal fixed placement for 85 measurement/boundary cells, with routed topology preserved | Extracted delay-bin, PVT/mismatch and aperture calibration |
| Complete routing, independent GDS checks and nine-corner digital timing | Current shuttle precheck, density/fill and assembly |
| Component PEX comparisons and routed transistor transaction benches | Production calibration and final reliability review |

Completion of a tool exercise means that operation works on its example. Completion of your TDC means the circuit, geometry and extracted results all belong to the same checked revision.

## Start here on this computer

```sh
make layout-doctor
make layout-smoke
make layout-final-open
```

The layout image and user-local `tdc-*` launchers were installed/checked while writing this guide. The image contains Magic **8.3.623**, KLayout **0.30.7**, Netgen **1.5.316**, and OpenROAD commit **dcf36133a369abc8f3c5e5738cd4d82e4903c0e0**. On a fresh machine run `make setup` for the existing project environment, then `make layout-tools`. See chapter 1 for a VM without Docker.

The automated practice check uses fresh directories under `build/layout_tools/`. It verified a wire/via GDS, zero Magic DRC errors for that exercise, KLayout GDS reading, extraction of `dlya_1`, an eight-transistor LVS match, and a read-only inventory of the current placed chip. These are tool exercises, not TDC signoff. Their current reports are `build/layout_tools/doctor.json` and `smoke.json`.

The [checked tool-verification record](tool_verification.json) also records the image identity, RC extraction exercise, zero-marker KLayout wire exercise, GUI checks, placement-helper check and three tests protecting manual macro files. Read the scope attached to each result.

## Where your work goes

```text
docs/layout_guide/           this guide and reusable examples
layout/practice/            your saved beginner exercises
layout/tdc_vcd/work/         your editable macro .mag and local scripts
layout/tdc_vcd/final/        reviewed macro GDS/LEF/Liberty, reports or report index
layout/tdc_vcd/macro.json    existing selection of the verified macro views
layout/placement/           your cell-coordinate/routing plans and scripts
layout/routed/final/        checked complete-block views and verification evidence
build/layout_tools/         disposable tool checks and exported inventory
build/layout/latest/        link to the selected OpenROAD checkpoint; use layout/routed/final for the checked route
src/runs/                   generated LibreLane runs; keep separate run names
```

Keep editable layout and placement scripts in `layout/`, not solely in ignored `build/` or `src/runs/`. Save revisions and keep backups. The guide does not automatically commit or publish anything. PDK files are mounted read-only by the launchers; instantiate library cells rather than editing the installed library.

The stages that need an experienced layout/PDK review are identified where they occur: well isolation, power/current limits, extracted aperture behavior and final rule/signoff interpretation. Those reviews involve circuit-specific decisions that an editor tutorial cannot certify.
