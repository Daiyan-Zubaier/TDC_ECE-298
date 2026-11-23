# Waveforms, data sources and reproduction

> Historical/reference document retained from the inspected revision. Use [workflow.md](workflow.md), [components.md](components.md) and [validation.md](validation.md) for the current shared-circuit workflow and evidence. See [legacy.md](legacy.md) for reproduction of these older figures.

This supplement applies to the raw four-bit converter. Start with [simulation_walkthrough.md](simulation_walkthrough.md) for the system explanation and [validation.md](validation.md) for the test summary.

For the purpose of each schematic, symbol and digital test, including the VCD electrical-check messages, see [schematic_checks.md](schematic_checks.md).

## Actual ngspice waveforms in Xschem

![Internal-demo waveforms loaded in Xschem](../reports/walkthrough/08_demo_waveforms_xschem.png)

Source: `schem/tdc_demo.sch`, TT, 3.3 V core, 25 °C, VCTRL=2.8 V. The upper plot shows launch, restored delayed edge and control supply. The approximately 943 ps separation is measured at half the core supply. The lower rows show nine comparator voltages; the settled physical sequence `000000111` gives fine bin 6. Vertical offsets separate traces and do not represent different supply rails.

![Independent stage waveforms loaded in Xschem](../reports/walkthrough/09_stages_waveforms_xschem.png)

Source: `schem/tdc_stages.sch`. Separate ideal stimulus pairs exercise a 7 ns medium interval and a 0.4 ns fine interval. The settled encoders produce medium=6 and fine=2 with flags clear. These are component exercises, not a complete START-to-STOP conversion.

![Independent stage inputs, tap voltages, encoders and four-bit counter](../reports/walkthrough/10_stage_transient.png)

The heatmaps show actual sampled voltages, not ideal binary timestamps. The bottom-right graph shows the independent **four-bit** counter reset to zero and then counting to one. Clock/reset are divided by 3.3 V for plotting on the count axis. This standalone counter has synchronous reset and counts rising edges; the top-level interval counter uses falling edges and the controller's arm/reset signal. The teaching medium chain also has different loading from the two-cell-per-region STOP endpoint and is not its calibration source.

## DC component checks

![Inverter DC transfer curve in Xschem](../reports/walkthrough/11_inverter_dc_xschem.png)

![NFET DC sweep in Xschem](../reports/walkthrough/12_nfet_dc_xschem.png)

![DC sweeps with labeled axes](../reports/walkthrough/13_dc_sweeps.png)

Horizontal axes are input/gate voltage, not time. At the 3.3 V test supply, the inverter crosses half-supply near 1.67 V. The NFET test uses VDS=3.3 V and reports about 143 µA at VGS=3.3 V, using ngspice's default 27 °C. Drain current is plotted as −I(Vds), because the supplying voltage source has negative current in ngspice's sign convention. These checks confirm model loading and component behavior; they do not measure propagation delay or a pad-current limit.

## Supply-current measurements

![Control-source peak currents and settled core current](../reports/walkthrough/16_supply_currents.png)

This is the retained 20-point characterization of the unchanged internal generator and loaded fine chain. Solid traces show peak draw from VCTRL, and negative dashed traces show brief current returned to the ideal source. These are instantaneous extrema, not average power. At low VCTRL, the core-powered restoring buffer can draw extra static current while its input is high. The maximum sampled VCTRL draw is approximately 219.8 µA across these conditions. Package/pad/switch parasitics and source impedance are excluded; this is not a declared GF26c current rating.

## Whole-core reset and integration setup

![Current raw core reset operating point](../reports/walkthrough/17_reset_operating_point.png)

This plot comes from the updated mapped-core transistor reset OP. Data and status are low; with `ena=1`, only UIO output-enable bits 0–2 are high. A reset OP is a single equilibrium state, not a transaction simulation.

![Current Xschem integration simulation commands](../reports/walkthrough/18_sim_setup_xschem.png)

The setup includes the current mapped hierarchy and records the single raw byte at two times to check stability. There is no high/low byte selection. The whole-system transient remains an optional slow experiment; it is not part of the reported transaction evidence.

## Data and provenance

| Artifact | Meaning |
|---|---|
| `reports/validation.json` | Current test summaries, placement/timing, source hashes and limits |
| `reports/data/cm_endpoint_sweeps.json` | 14 transistor STOP endpoint phase/PVT points for the four-bit endpoint |
| `reports/data/cm_endpoint_boundaries.json` | Six additional capture-boundary points |
| `reports/data/raw_replay.json` | 120 host conversions with constructed whole periods; no RTL arithmetic |
| `reports/data/cm_coefficients.json` | Retained loaded linear medium-scale characterization |
| `reports/data/internal_demo.json` | Retained 20-point loaded internal-demo PVT/control-supply characterization |
| `reports/data/demo_schematic_results.json` | Rechecked demo schematic at TT/VCTRL=2.8 V |
| `reports/data/spice_assertions.json` | Current independent stage/DC assertions |
| `reports/data/system_op_results.json` | Current complete-core reset OP |
| `reports/data/presentation_waveforms.json` | Fresh small-bench deck/raw hashes for the displayed waveforms |
| `reports/walkthrough/figures.json` | Figure provenance and image hashes |
| `reports/walkthrough/provenance.json` | Report inputs, source hashes and placement checkpoint |
| `reports/data/architecture_baseline.json` | Compact historical specifications/area metrics, used only for comparison |

Report generation does not rerun tests. Source hashes describe files at report generation; the report records existing evidence and its hashes. The unchanged internal-demo sweep is reused explicitly, rather than represented as a new full-chip simulation. See [reports/data/README.md](../reports/data/README.md) for the data index.

## Reproduction

Run from the repository root with Docker available:

```sh
make setup
make validate
make demo-sweep
make endpoint-sweep boundary-sweep replay
make layout-start
make test-placed
make walkthrough
```

`make walkthrough` regenerates the small-bench raw files and nine real Xschem screenshots under Xvfb, then rebuilds figures, HTML and the review ZIP. `make report` reuses existing evidence/screenshots and only rebuilds documentation artifacts. The saved raw files are under `build/walkthrough`; graph-only `.sch` files there are viewing pages, while the actual circuits remain in `schem/`.

The ZIP includes review sources and compact results, not the PDK, tool containers, large raw simulation files or placement databases. Run the commands above in the repository to recreate those. Extract the ZIP before opening Markdown; the HTML embeds its images and can be viewed independently, while supporting links resolve within the extracted directory tree.

Obsolete plots and report bundles have been removed. [architecture_changes.md](architecture_changes.md) and the [compact baseline](../reports/data/architecture_baseline.json) retain the design comparison; the active report contains current figures only.
