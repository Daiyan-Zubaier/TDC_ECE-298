# Components and electrical checks

All authoritative component benches use exactly the same generated module definitions as the complete TDC. Drive strengths and terminal loading are unchanged from the system source inspected before refactoring. The original drawing of the medium chain is a different teaching circuit and must not be used to calibrate the system.

| Component | Authoritative circuit | Electrical bench and checks |
|---|---|---|
| Coarse counter | `tdc_coarse_counter.v` | Falling-edge increment, 4-bit rollover, disabled hold, asynchronous arm/reset, no rising-edge increments |
| Medium chain | `tdc_medium.v` | 32 `dlyc_1`, sampled after each pair by 16 `dffq_1`; every cell edge, loaded spacing, captured thermometer, shared encoder, saturation, PVT |
| STOP endpoint | `tdc_frontend.v` | Event-clocked `dffrnq_4`, reference-clocked `dffrnq_4`, four coarse capture `dffq_1`, shared medium child; exercised in full-system transients |
| Fine Vernier | `tdc_vernier.v` | Nine `dlya_4` slow cells, nine `dlya_1` fast cells, nine `dffq_1`; all slow/fast edge times, differential delay, catch-up, captures and encoding |
| Supply-controlled delay | `tdc_vcd.v` | Two `dlya_1` with VDD/VNW on VCTRL, then `buf_4` on core power; delay, rise/fall, rail levels, signed current and energy; standalone 5 fF and actual loaded Vernier cases |
| Medium encoder | `therm_encoder.v`, `tdc_decode.v` | Ones then zeros in physical order; code is count of ones; all ones is overflow; zero-to-one reverse transition is a bubble |
| Fine encoder | `fine_encoder.v` | Zeros then ones in physical order; code is count of zeros; all zeros is overflow; one-to-zero reverse transition is a bubble |
| Controller/interface | `tdc_controller.v`, `project.v` | Two modes, 16 settle/clear clocks, watchdog, rearm, sticky DONE/data, ERROR retention, reset/enable and mode gating |

`therm[0]` and `fine[0]` are the earliest physical captures. The historical medium drawing labels its first tap D15, and the fine drawing labels its first comparator D8. Generated symbols use actual RTL indices and remove that implicit reversal. In the Vernier comparator, **fast[j] is D and slow[j] is CLK**. The fast edge initially trails the slow edge, then may catch up because each slow cell has greater loaded delay.

The fine chain has no reset input. The falling slow edge does not clock its flip-flops; the next rising shot replaces their records. Therefore old capture outputs during idle are expected. The controller must not read a new shot before the propagation/settling interval. Terminal cells have their original lighter loading; uniform bin widths must be measured rather than assumed.

`make sim-components` runs representative valid and invalid electrical patterns, while `make test` exhaustively checks all 65,536 medium patterns and all nine-bit fine patterns functionally. The electrical encoder bench deliberately injects invalid/bubble inputs; a deterministic SPICE sweep cannot prove metastability immunity or bubble rates. The quick and dense characterization targets retain saturated and invalid records rather than dropping them from the transfer curves.

The control voltage is a **supply**, including its n-well bias. Ideal sources hide source impedance, analog-switch resistance, pad/package resistance, decoupling resonance and current limits. At reduced VCTRL, the core-powered restoring buffer may draw substantial static current while its input is high. The VCTRL benches use Gear2 integration after raw trapezoidal waveforms exposed alternating settled-state current ringing. Static core-current values are time averages over 40–55 ns (high) and 85–95 ns (idle), not a single timestep. Raw current traces are retained without smoothing. The energy record integrates signed source current over a stated 4–90 ns pulse window, including static draw; it is not a claim of pure dynamic switching energy. The measured sweep range is not an approved electrical operating range for the shuttle.

The present circuit uses existing standard cells throughout. There is no custom transistor schematic to extract into the authoritative library. The island nevertheless needs custom floorplanning, separated wells/rails and verified extracted layout. A placement black box is generated from the Verilog interface solely for that incomplete physical macro; SPICE always uses its actual three PDK cells.
