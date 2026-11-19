# Beginning the 1×2 analog layout

See [configuration.md](configuration.md) for every change to `src/config.json`, the template warning, and how the helper builds the actual analog layout configuration. The 20 ns reference period is unchanged from the template.

Run `make layout-start`. The script uses the pinned GF180 **analog** 1×2 DEF, rather than the digital 1×2 or the superseded 3×2 footprint. The die is 346.64 × 325.36 µm. The current checkpoint is linked at `build/layout/latest` after each successful run. The current placement is shown in [reports/placement.png](../reports/placement.png).

The checkpoint contains **1,336 instances**, **19,809.2 µm² instance area** and **18.35% reported utilization**. The preceding eight-bit checkpoint used 79,380.3 µm²; [architecture_changes.md](architecture_changes.md) defines the comparison. Setup/hold slack is positive at TT/FF/SS, with one fanout violation per corner and nine SS slew violations still to resolve.

The delay generator is a **40 × 40 µm reservation**, placed at (30,240) µm. `layout/tdc_vcd/tdc_vcd.lef` defines proposed pin access and routing obstructions. Its Liberty file intentionally has no analog delay arcs; placement and digital timing cannot validate its voltage-controlled behavior. There is no macro GDS yet.

Start from `schem/tdc_vcd.sch` and `synth/tdc_vcd.spice`. The generator is now an assembly of **two PDK dlya_1 cells plus one PDK buf_4**; no new MOS device design is needed. The two delay cells share the adjustable VCTRL rail and well bias. The buffer uses VPWR. Do not abut their different supply rails or merge the differently biased n-wells. Route common ground, isolate the control supply, and preserve the proposed macro interfaces. The individual PDK cell geometries exist; the island routing, well separation and macro export still need DRC/LVS and extraction.

The ua[0] route now carries cell supply current, rather than just MOS-gate bias. Characterize the external source impedance, analog switch and pad parasitics before selecting local decoupling or declaring a pin-current budget. Sweep the extracted island with its actual supply path, then regenerate the macro LEF/GDS and repeat the loaded Vernier tests.

The raw revision retains one 54-cell STOP endpoint and the 27-cell Vernier chain; START uses a synchronous request register and a four-bit counter.

Group the medium chain in stage order with short repeated interconnect. Place the slow/fast Vernier chains side by side in matching stage order; keep comparator loading and routes consistent. Automatic placement preserves cells/connectivity but does **not** establish matched delay or a usable resolution after extraction. The final stage has the original terminal loading, so do not assume every bin has identical width.

Only the 50 MHz reference is a CTS clock. Delay-cell paths measure propagation time and must not be resized, buffered or balanced as ordinary data paths. `scripts/check_physical.py` checks the preserved endpoint and Vernier cell types and internal connectivity. `src/tdc.sdc` bounds held snapshot transfers separately from asynchronous comparisons. `build/layout_audit/timing.json` contains the digital timing audit; analog timing is outside that Liberty abstraction.

Finish routing and power integrity checks, characterize extracted delay/temperature/supply behavior, check input apertures and metastability statistics, and run whole-chip DRC/LVS and Tiny Tapeout precheck. Match the final shuttle allocation and analog pin limits before hardware operation. The custom-GDS GitHub workflow is manual until real top-level GDS and LEF files exist.

Upstream references: [GF180 analog template](https://github.com/TinyTapeout/ttgf-analog-template), [analog DEF templates](https://github.com/TinyTapeout/tt-support-tools/tree/main/tech/gf180mcuD/def/analog). The [public analog limits page](https://tinytapeout.com/specs/analog/) labels its 4 mA limit as SKY130-specific; it has not been applied to GF26c here.

`src/tapeout_interface.v` is an interface-only view with explicit power pins for the custom-GDS artifact. It is intentionally separate from the functional RTL and is not included in simulation/synthesis source lists. The physical implementation must come from the final checked GDS.
