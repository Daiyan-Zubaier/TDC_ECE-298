# Revised project proposal: raw four-bit TDC

> Historical/reference document retained from the inspected revision. Use [workflow.md](workflow.md), [components.md](components.md) and [validation.md](validation.md) for the current shared-circuit workflow and evidence. See [legacy.md](legacy.md) for reproduction of these older figures.

Updated November 18, 2026. This is the current project scope. [architecture_changes.md](architecture_changes.md) records the original proposal, current tradeoffs and measured area savings. The compact comparison baseline identifies the original proposal in Git history.

## Purpose and scope

Build a GF180 time-to-digital converter that performs timing capture and raw encoding on chip while an external computer handles calibration and time conversion. The design uses a 50 MHz reference, a clock-aligned START request, an asynchronous STOP, a four-bit interval counter and one medium delay-line endpoint. An independent internal Vernier demonstration shows fine-delay conversion using an adjustable-supply PDK delay generator.

The current target is a **1×2 analog tile**, with one analog connection, VCTRL on UA0. The pinned footprint is 346.64 × 325.36 µm. Confirmed shuttle allocation and final pad electrical limits remain external integration requirements.

## Current specifications

| Parameter | Current design |
|---|---|
| Reference | 50 MHz / 20 ns |
| START | Sampled rising request on `clk`; accepted clock edge defines interval origin |
| STOP | Asynchronous rising edge, accepted after START |
| Coarse stage | Four-bit interval counter, stable at rising-edge captures |
| Medium stage | 16 raw thermometer taps; two `dlyc_1` cells per region; 54 endpoint cells total |
| External readout | `CCCCMMMM` in one byte; C=1–15, M=0–15 |
| Supported upper boundary | STOP must capture by reference edge 15 (300 ns); leave input-aperture margin |
| Fine demonstration | One nine-comparator Vernier chain; raw F=0–8 in `0000FFFF` |
| Calibration | External scale/offset or lookup tables; no on-chip serial calibration |
| Status | DONE, BUSY and ERROR; errors preserve the previous successful byte |
| Physical status | Placement/CTS checkpoint; supply island layout, routing and signoff incomplete |

The original 200 ps external-resolution goal is outside the current external conversion scope. Nominal medium spacing is approximately 2.20 ns in prelayout characterization and varies with process, voltage, temperature and loading. Fine mode is an internal demonstration, not an extra precision digit for external START-to-STOP measurement. Neither field width nor nominal bin spacing is an accuracy guarantee.

## Operation and external processing

After reset or an idle mode change, keep START and STOP low for at least 22 reference clocks. Drive START high with setup/hold margin to the chosen rising clock edge. In external mode, apply STOP before the supported capture boundary. Wait for DONE=1 and BUSY=0, check ERROR, and read the byte once. START must be sampled low before another shot.

The host computes `C × reference_period − medium_delay[M] + offset`; a linear approximation uses `medium_delay[M] = M × medium_ps`. [decode_raw.py](../scripts/decode_raw.py) provides that linear example. Fine mode requires its own externally calibrated bin interpretation.

[architecture.md](architecture.md) defines the full interface and physical topology; [info.md](info.md) is the operating datasheet.

## Implementation and verification status

The arithmetic engine, serial calibration block, START endpoint and byte-selection logic have been removed. Synthesis now reports 396 mapped leaf instances versus 2,053 for the immediate eight-bit predecessor. Placement instance area is 19,809.2 µm² versus 79,380.3 µm², with 18.35% reported utilization.

Completed checks include exhaustive decoder tests, 260 controller transactions, RTL/mapped/placed protocol simulation, 20 physical endpoint phase/PVT points, 120 host-side endpoint replays, component/demo transistor simulations, full-core reset operating point, and TT/FF/SS digital timing audits. These checks cover distinct parts of the design; no full-chip transistor transaction or measured silicon performance is claimed.

## Remaining deliverables

1. Complete the three-cell supply island layout, separate rails/wells, DRC/LVS and extraction.
2. Arrange the medium and Vernier chains for controlled loading and matched routes.
3. Resolve remaining electrical violations, route the chip, and repeat timing/extracted analog checks.
4. Characterize input apertures, offset, bin widths, missing codes, DNL/INL and repeatability; build host calibration tables.
5. Confirm allocation/pad limits and complete whole-chip DRC/LVS and submission precheck.

The original schedule targeted November 25, 2026. That is a historical planning target, not a newly verified course or shuttle deadline. There is no implemented dual DLL in the current scope.

## Team responsibilities

The original proposed lead/support split remains a planning reference: Elisa leads digital control/interface/tests, Daiyan leads delay-circuit characterization/layout, and integration/reporting are shared. The current tasks are raw capture/readout and external calibration integration; endpoint arithmetic, custom fine-cell design and DLL development are no longer baseline deliverables.
