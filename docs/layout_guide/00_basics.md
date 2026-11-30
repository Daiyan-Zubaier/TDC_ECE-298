# 0. What layout means

## From a logical connection to a physical wire

Verilog says which pins connect. Layout says where the transistors and conductors actually sit on silicon. A schematic wire has no length; a physical wire has resistance, capacitance, coupling and finite propagation delay. These effects matter especially here because the TDC measures differences in propagation delay.

Think of the chip as a stack. At the bottom are semiconductor regions that form transistors and their bodies. Above them are insulating layers and metal wires. A via is a conducting connection between adjacent metal layers. Two rectangles on different metal layers can cross without connecting; they connect only where the proper via stack exists. Two touching shapes on the same conductive layer generally connect, even if you intended different net names. A text label does not insulate a short or bridge a physical gap.

Magic displays these layers using colors and patterns. The colors are an editor convention, not the material's appearance. In this PDK, Magic uses names such as `metal1`, `metal2` and `via1`; LEF uses names such as `Metal1` and `Metal2`. Use the names accepted by the particular tool.

## Terms you will use

| Term | Meaning in this project |
|---|---|
| PDK | Foundry technology files, device models, layout layers and design rules |
| Standard cell | An existing layout and circuit for a gate, flip-flop, buffer or delay element |
| Master / instance | A reusable cell definition / one placed copy of it |
| Hierarchy | A cell containing instances of other cells; preserve it while editing |
| Pin / port / label | A declared circuit connection / exported connection / text attached to geometry; they must agree |
| Floorplan | Chip boundary, macro positions, cell rows, power regions and routing space |
| Placement | Giving each instance coordinates and orientation |
| Routing | Adding real metal/via connections between the placed pins |
| Well / substrate | Semiconductor body regions; their electrical bias is part of the circuit |
| Well/substrate tap | A physical contact that connects a body region to its intended rail |
| Guard ring | A deliberately contacted diffusion structure used in an isolation strategy; it is not a universal isolation fix |
| CTS | Clock-tree synthesis, which distributes the ordinary reference clock |
| Parasitics / PEX | Unintended resistance/capacitance / extraction of those effects from geometry |
| DRC | Design-rule checking: widths, spacings, enclosure and other manufacturing rules |
| LVS | Layout-versus-schematic: compare the circuit extracted from geometry to the intended circuit |
| STA | Static timing analysis of characterized digital paths |
| Signoff | A reviewed set of required checks on the exact artifacts being submitted |

DRC and LVS answer different questions. A beautifully spaced wire connected to the wrong pin can pass DRC and fail LVS. A wire that is too narrow can connect the correct pins, pass LVS, and fail DRC. Both can pass while the Vernier's differential delays are unsuitable: that needs extracted electrical simulation and characterization.

## Files are different views, not interchangeable versions

| File | What it contains | What it cannot prove alone |
|---|---|---|
| `.v` | Intended cell connectivity / logic | Physical geometry |
| `.spice` | Electrical circuit; inspect whether it is schematic-derived or extracted | Layout correctness by itself |
| `.mag` | Editable Magic geometry and hierarchy | Final exported GDS equivalence |
| `.gds` | Mask geometry and hierarchy exchanged with other tools/fabrication | Intended logic or simulation models |
| `.lef` | Cell outline, routing pins and obstructions | Internal transistors; a LEF can be an empty reservation |
| `.def` | Top-level placed/routed design using LEF cell names | Cell transistor geometry |
| `.odb` | OpenROAD's working design database | Fabrication deliverable |
| `.lib` | Digital timing/power models and pin definitions | Full analog behavior versus VCTRL |
| `.sdc` | Digital timing constraints | Analog comparator aperture or metastability |
| `.spef` | Extracted interconnect parasitics | A ready-to-run full transistor SPICE circuit |
| `.ext` | Intermediate Magic extraction data | Final LVS or PEX correctness without conversion/review |

```mermaid
flowchart LR
  V[Authoritative Verilog] --> N[Generated electrical reference]
  V --> P[Place existing cells]
  M[Manual VCTRL macro] --> P
  P --> R[Route wires and supplies]
  R --> G[Export complete GDS]
  G --> D[DRC]
  G --> E[Extract electrical circuit]
  N --> L[LVS comparison]
  E --> L
  E --> S[Parasitic simulation and recalibration]
```

## What you will lay out by hand

Use OpenROAD/LibreLane for ordinary control logic and top-level integration. Use Magic for the small custom supply island and detailed geometry inspection/editing. Use KLayout as an independent GDS viewer and for the applicable rule decks. Use Netgen for LVS.

The medium and Vernier structures use existing cells too, but their placement and routes need deliberate control. Do not redraw their transistors or change drive strengths to make placement easier. Preserve the nine stages and the current terminal loading. The comparator's **D is fast-path data and CLK is slow-path arrival**; those pins are not interchangeable.

The VCTRL input is a supply for two cells, including their n-wells. It is not just a MOS gate-control voltage. A normal standard-cell row can join neighboring power rails and wells. Placing the VCTRL-powered cells into a normal core-power row can silently short the two supplies through metal, taps, filler, or well geometry. This is why the island chapter comes before attempting full routing.

Continue with [tools](01_tools.md).
