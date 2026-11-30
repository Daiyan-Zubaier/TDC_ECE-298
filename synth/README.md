# Generated electrical library

Run `make synth`; do not edit these definitions manually. `manifest.json` records the authoritative sources, PDK identity, preserved cell graphs, exact ports and node mappings. Each module has one `.spice` definition. `tdc_bundle.spice` includes all project definitions once; benches supply the PDK models separately. `tt_um_daiyan_elisa_tdc_syn.v` contains the complete mapped hierarchy. `tdc_vcd_blackbox.v` is **only** a placement interface for the unfinished physical macro.

`NETLISTS=prebuilt` checks source and artifact hashes and allows simulation without Yosys. See [workflow](../docs/workflow.md) and [environment](../docs/environment.md). Old independent synthesis views are preserved under `legacy/` and must never be mixed into the current circuit library.
