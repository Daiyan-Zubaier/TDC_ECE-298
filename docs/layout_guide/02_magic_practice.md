# 2. Your first Magic session

## 2.1 Open a new exercise directory

```sh
mkdir -p layout/practice/first_session
./tools/layout --workdir layout/practice/first_session magic
```

Magic normally opens a layout window and a Tcl console. The layout is the drawing canvas. The console accepts commands; enter the examples there **without** a leading `:`. When typing a command over the drawing window instead, Magic's `:` shortcut opens command entry. Avoid shortcuts until you know which window has keyboard focus.

In the console:

```tcl
tech name
```

It must return `gf180mcuD`. If it says `scmos` or another process, close it and fix the PDK startup. Do not draw the TDC in the wrong technology.

Magic's box is a rectangular editing cursor. It is separate from the selected geometry. Clicking the left/right mouse buttons normally sets opposite corners of the box; bindings can vary. For reproducible practice we set coordinates with commands and explicit `um` units. Never assume a bare number is in micrometers: internal units and lambda depend on the technology/startup state.

## 2.2 Draw a wire and a via

Run the supplied small exercise in the console:

```tcl
source ../../../docs/layout_guide/examples/wire_lab.tcl
```

It creates `wire_lab.mag`, a horizontal Metal1 rectangle, a vertical Metal2 rectangle, a connecting Via1, and two exported labels on the same net. It refuses to overwrite an existing `wire_lab.mag`. Read [the script](examples/wire_lab.tcl) alongside the picture: each `box values` sets the next region and each `paint` adds material there.

Useful commands to try:

```tcl
select top cell
expand
view
box values 0um 0um 4um 4um
zoom
drc check
drc catchup
drc why
save wire_lab
```

`view` fits the cell; `zoom` zooms to the current box. `expand` reveals child geometry when there is hierarchy. DRC runs in the background; `drc catchup` waits for it. Put the box around an error marker and run `drc why` to read the actual rule. `drc find 1` moves to the first error when errors exist. `undo` reverses recent editing actions; save frequently under meaningful revision names.

The exercise had zero Magic DRC errors with the pinned PDK. That does not make it a complete transistor circuit or prove density, antenna, electrical or tapeout compliance.

## 2.3 See why a crossing is not a connection

Use a copy, keeping your working exercise intact:

```tcl
save wire_lab_before_experiment
box values 3.3um 0.3um 3.7um 0.7um
erase via1
```

The two metals still overlap visually, but the via is gone. Use `undo` immediately to restore it. Do not erase `*` when you intend to remove one layer; that removes other geometry under the box too. This experiment illustrates why a schematic connection must become a real, checked via stack.

To export the restored exercise:

```tcl
save wire_lab
gds write wire_lab.gds
```

Open it independently from a terminal:

```sh
./tools/layout klayout layout/practice/first_session/wire_lab.gds
```

In KLayout, select the `wire_lab` top cell, fit the view, and toggle Metal1, Metal2 and Via1 in the layer panel. Use its layer names/legend rather than trying to memorize colors. Reopening GDS verifies that you exported what you meant; it does not perform LVS automatically.

![The actual wire/via practice GDS in KLayout](images/wire_lab_klayout.png)

The image above is a KLayout rendering of the tested exercise, not TDC layout. The via connects the overlapping metals near the lower-right corner.

## 2.4 Inspect a real standard cell

Start another Magic session in a separate directory:

```sh
mkdir -p layout/practice/library_cell
./tools/layout --workdir layout/practice/library_cell magic
```

In Magic:

```tcl
load gf180mcu_fd_sc_mcu7t5v0__dlya_1
select top cell
expand
view
```

You are viewing the full geometry of a delay cell. Identify its input `I`, output `Z`, VDD/VSS rails and VNW/VPW body connections. The installed PDK is read-only. Do not edit/re-save this master as a new library implementation. Later, use `getcell` to put an instance in your own parent cell.

## 2.5 Extract the cell and run LVS

The extraction example turns the installed cell geometry into an electrical circuit in your current practice directory:

```tcl
source ../../../docs/layout_guide/examples/extract_cell.tcl
```

It exits Magic after writing `dlya_extracted.spice`, intermediate `.ext` data and `dlya_inspection.gds`. It deliberately turns off DRC for this extraction step; **the extraction command is not a DRC pass**. The `.subckt` should expose `I Z VDD VNW VPW VSS` and contain eight MOS devices.

Back in the repository-root terminal:

```sh
export PDK_ROOT="${PDK_ROOT:-$HOME/.local/share/tdc-tools/pdk}"
./tools/layout --workdir layout/practice/library_cell netgen -batch lvs \
  "dlya_extracted.spice gf180mcu_fd_sc_mcu7t5v0__dlya_1" \
  "$PDK_ROOT/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice gf180mcu_fd_sc_mcu7t5v0__dlya_1" \
  "$PDK_ROOT/gf180mcuD/libs.tech/netgen/gf180mcuD_setup.tcl" \
  dlya_lvs.log
```

Inspect `layout/practice/library_cell/dlya_lvs.log`. The tested result is **eight devices, nine nets, circuits match uniquely**. Merely reaching the end of the command is insufficient. An empty black-box match would not verify the eight transistors. Mask-hint warnings from the imported PDK `.mag` are retained in the log; this exercise verifies extracted connectivity/device properties, not lossless re-export of vendor masks.

You can now navigate, paint a conductor/via, save/export, extract, and inspect an LVS comparison. Next run [the complete RC simulation exercise](08_extracted_simulation.md), then return to [the actual VCTRL macro](03_vctrl_macro.md). The official [Magic command reference](https://analogicus.com/magic/commands.html) describes additional editor operations; [Magic's extraction guide](https://opencircuitdesign.com/magic/howto.html) explains its batch extraction flow.
