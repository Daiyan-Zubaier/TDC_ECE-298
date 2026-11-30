# 6. Verify and simulate the physical design

Run these checks on a named candidate. Record the tool/PDK versions, commands and hashes. A passing report belongs to the geometry it checked; editing a wire afterward invalidates that result.

For a first extraction-to-simulation run, use [chapter 8](08_extracted_simulation.md). It supplies a complete library-cell example and a separate component runner. Return here to extend those operations to your macro and full chip.

| Check | Question it answers | Main artifact |
|---|---|---|
| DRC | Does the geometry obey the selected rule deck? | Rule markers/report on the GDS |
| LVS | Does the extracted circuit match the intended devices/connections? | Connectivity SPICE and comparison log |
| PEX | What resistance/capacitance does this geometry add? | RC SPICE and/or interconnect SPEF |
| Electrical simulation | Does the extracted circuit perform the measurement correctly? | Waveforms, delays, codes and currents |

Do these first on blocks so mistakes are easier to isolate. Repeat the relevant checks after integration because top-level wires, supplies and neighboring circuitry change the result.

## 6.1 Magic DRC during editing

In Magic, on the intended top cell:

```tcl
select top cell
drc on
drc check
drc catchup
drc list count total
drc why
```

Resolve each rule violation using its layer/rule text. Do not fix a different-voltage well-spacing error by merging the wells. Recheck the parent and child boundaries after assembling cells: an isolated cell's result does not cover abutment, taps or routing added around it.

Save the DRC log and exported GDS. Independently run the appropriate foundry/shuttle deck on that GDS. Some electrical/reliability requirements are not encoded in a geometric DRC rule; well bias and pad-current review remain necessary even with zero markers.

## 6.2 KLayout foundry-rule run

The installed PDK includes `libs.tech/klayout/tech/drc/run_drc.py`. Its documented **variant D** corresponds to 5LM, 11K top metal, MIM option B in this installed deck; confirm the pinned project stack before using another PDK revision. `make layout-tools` installs the runner's missing `docopt` dependency in a user-local directory shared with the container.

The runner was executed on the wire/via practice GDS and reported no violations for its default rule set. This is a tool check, not macro/full-chip signoff. For a real completed macro, run from the repository root:

```sh
export PDK_ROOT="${PDK_ROOT:-$HOME/.local/share/tdc-tools/pdk}"
./tools/layout python3 "$PDK_ROOT/gf180mcuD/libs.tech/klayout/tech/drc/run_drc.py" \
  --path="$PWD/layout/tdc_vcd/final/tdc_vcd.gds" \
  --variant=D --topcell=tdc_vcd --mp=2 \
  --run_dir="$PWD/build/drc_vcd_v1"
```

Use the installed runner's `--help` and README to select the additional applicable density, antenna and connectivity checks. Their reporting/waiver scope differs between an isolated macro and the complete chip. Do not turn off FEOL/BEOL/off-grid checks merely to get a clean log. The default run is not a statement that every density/antenna requirement has been checked.

Inspect the generated `.lyrdb` through KLayout's **Tools → Marker Browser**, or load it with `-m` after the input GDS. Click each marker and read its rule. Keep the actual report even when the shell command exits successfully: many rule runners return success after successfully finding violations.

## 6.3 Extract an LVS circuit

From `layout/tdc_vcd/work` in Magic, using the completed parent:

```tcl
load tdc_vcd
select top cell
extract path .
extract all
ext2spice lvs
ext2spice -o tdc_vcd_lvs.spice
```

Inspect the generated file. All five macro ports and both supply domains must be represented. Resolve extraction warnings, floating body connections and absent devices. Keep this LVS-oriented output separate from the parasitic simulation output below.

Build an LVS reference containing the generated authoritative macro and the original standard-cell electrical definitions:

```sh
python3 - <<'PY'
import os
from pathlib import Path
pdk = Path(os.environ['PDK_ROOT'])/'gf180mcuD'
cells = pdk/'libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice'
out = Path('build/lvs_vcd_v1')
out.mkdir(parents=True, exist_ok=True)
(out/'reference.spice').write_text(cells.read_text()+'\n'+Path('synth/tdc_vcd.spice').read_text())
PY
./tools/layout netgen -batch lvs \
  "layout/tdc_vcd/work/tdc_vcd_lvs.spice tdc_vcd" \
  "build/lvs_vcd_v1/reference.spice tdc_vcd" \
  "$PDK_ROOT/gf180mcuD/libs.tech/netgen/gf180mcuD_setup.tcl" \
  build/lvs_vcd_v1/comparison.log
```

Read the entire comparison, including pin matching, device counts and property mismatches. Require real transistor comparison through the functional cells; a black-box match is insufficient for island isolation. The setup file permits process-specific equivalences; do not add broad equivalence/ignore rules just to hide a wrong rail or device.

Repeat LVS on an extraction of the **final exported/merged GDS**, in a fresh extraction directory. This catches missing children, export differences and manual GDS edits that the earlier `.mag` extraction did not cover. Import the final GDS in Magic with `gds read`, load its correct top cell, then perform extraction. Keep vendor GDS comparisons separate from connectivity LVS.

## 6.4 Extract parasitics for electrical simulation

`ext2spice lvs` is configured for connectivity comparison; it is not a complete interconnect-RC extraction. A simple first comparison is to enable capacitance output after that command (`ext2spice cthresh 0`), but label it **capacitance-only** if no distributed wire resistance is present.

For the pinned Magic version, the following sequence was exercised on a library cell and produced a netlist with explicit resistors/capacitors. Adapt it to a *copy* of your macro in a separate extraction directory:

```tcl
load tdc_vcd
flatten tdc_vcd_pex
load tdc_vcd_pex
select top cell
extract path .
extract all
ext2sim labels on
ext2sim
extresist tolerance 10
extresist
ext2spice lvs
ext2spice cthresh 0
ext2spice extresist on
ext2spice -o tdc_vcd_pex.spice
```

Inspect extraction diagnostics, `.res.ext`, the final `R`/`C` entries and the actual `.subckt` header. The tolerance is an extractor setting, **not a 10% accuracy guarantee**. Check sensitivity to extractor settings and whether every relevant route/body/supply network was retained. Flattening here is for extraction of a copy; preserve the editable hierarchical layout.

Magic's RC options changed across versions; use the installed version and its [extraction reference](https://www.opencircuitdesign.com/magic/commandref/ext.html), rather than assuming a different release's recipe is equivalent. This exercise establishes tool operation, not validated extraction accuracy for the unbuilt macro. Review the PDK extraction assumptions and compare against the required signoff flow.

The reusable [extraction helper](examples/extract_block.tcl) packages the separate LVS/RC operations for a `.mag` or merged `.gds` input. Chapter 8 shows its invocation and output names. It flattens copies, so it is most useful for manageable block extractions. A full-chip extraction can be much larger; record runtime/memory needs and keep the complete device and interconnect boundary explicit.

For full-chip digital timing, LibreLane/OpenROAD produces interconnect parasitics for STA. A SPEF file alone is not an ngspice transistor circuit. Full measurement-path simulation needs actual extracted device/wire networks and correct models. Do not include cell parasitics twice by combining a fully extracted cell with an additional copy of its schematic circuit.

## 6.5 Connect the extracted circuit to the existing tests

1. Copy a generated bench into a separate `build/extracted/<revision>/` directory. Keep the unmodified prelayout bench and its result as a baseline.
2. Replace the DUT definition with the extracted candidate, matching every port by **name and actual subcircuit order**. If the extraction top is `tdc_vcd_pex`, use that name in the instance. Include exactly one implementation per subcircuit.
3. Retain the correct GF180 model includes, explicit VPWR/VGND/VCTRL supplies, stimuli and loads. Add reviewed analog-pad/source impedance; do not guess shuttle limits.
4. For the island, run standalone and loaded-with-Vernier cases. Measure both rail currents, static draw, signed energy, output levels, rise/fall times and bias-to-delay behavior.
5. For the fine chain, save all nine slow, fast and comparator outputs. Measure each stage's differential delay and capture code, including saturation/bubbles. Verify the actual placement/routing has not reversed the intended slow/fast behavior.
6. For the medium/capture path, rerun tap propagation, thermometer encoding, near-clock STOP events, earliest intervals, late capture and timeout behavior.
7. Run both complete modes, repeat/rearm, reset and mode-switching tests with the extracted circuit. Preserve error/result retention behavior.
8. Recheck timestep convergence. Prelayout dedicated fine transactions use 25 ps, with a nominal 12.5 ps capture comparison; extracted results may need smaller steps. A successful solver exit is not convergence.
9. Regenerate calibration from the extracted samples and report bin-width bounds, range, DNL/INL where sampling supports it, and host reconstruction error. Keep PVT/mismatch coverage explicit.

The existing `scripts/simulate.py` and plotter still validate prelayout hashes and do not accept a PEX replacement. The new `scripts/simulate_extracted.py` provides a separate path for **delay-cell, VCTRL, medium and fine component comparisons**, recording candidate/model/measurement hashes under `build/extracted/`. See chapter 8 for its supported flat-netlist format and commands. Do not overwrite `synth/` with PEX or relabel existing prelayout cases as extracted evidence.

Full-system post-layout regression still needs a dedicated bench integration. Use the following concrete checklist when building it:

1. Make a new directory for the exact final layout revision. Copy the intended system bench and the model includes needed to reproduce its conditions.
2. Read the extracted top's entire `.subckt` header. Write a table mapping every UI/UO/UIO/UA, clock, reset, enable and supply port to its bench node. Match by meaning first, then emit the instance in extracted-header order.
3. Replace only the DUT implementation. Do not instantiate both the original DUT and extracted DUT onto the same nodes. Include each required subcircuit/model once.
4. Start with reset and a single comfortably valid external measurement; inspect START acceptance, STOP capture, DONE/BUSY/ERROR and the result byte. Then add demo mode and repeated transactions.
5. Map the 16 medium captures and nine fine captures into the new node names if you want to reuse internal assertions. Extraction can split one logical net across several RC nodes; choose the observation point at the actual receiving pin.
6. Add real extracted loads/supply paths, then the near-edge, timeout, reset, disable and mode-change cases listed above. Keep numerical convergence checks separate from functional failures.
7. Record measured errors and any changed valid range before regenerating calibration. A prelayout expected analog code is not automatically correct after adding wire delays; protocol and invalid-code protections must still hold.

The component runner observes external ports and retains the original encoder loads for medium/fine comparisons. It does not establish full-system behavior or internal stage matching. Document the additional bench and node mapping before counting those tests as complete-system extracted evidence.

## 6.6 Recheck the digital and physical constraints

After routing, repeat cell/connectivity preservation and supply checks on the actual candidate. Rerun digital timing with extracted parasitics and the same reference-clock/asynchronous assumptions. Resolve missing paths and review all remaining violations. Preserve the 29 held capture outputs' paths to result/ERROR; a false-path exception into a comparator must not hide the downstream snapshot path.

Keep a comparison table for each revision: input interval, conditions, sampled thermometer bits, raw code, ERROR flag, reconstructed interval and reconstruction error. For the fine path, also keep the per-stage slow/fast arrival times from the extended bench. Separate three possible causes of a bad result: wrong connectivity, unsuitable physical delay/loading, and insufficient numerical resolution. Their fixes are different.

Then move to [the release checklist](07_checklist.md).
