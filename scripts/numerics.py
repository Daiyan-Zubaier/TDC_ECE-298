"""Compare numerical refinements without treating successful solver exit as convergence."""


def evaluate(records):
    checks = {}
    for name in ("vcd", "demo"):
        base, half = records.get(name), records.get(name + "_step_check")
        if not base or not half:
            checks[name] = {"status": "NOT RUN"}
            continue
        delay = (
            abs(half["measurements"]["delay"] - base["measurements"]["delay"]) * 1e12
        )
        base_energy = base["core_energy_j"] + base["control_energy_j"]
        half_energy = half["core_energy_j"] + half["control_energy_j"]
        energy = abs(half_energy / base_energy - 1)
        checks[name] = dict(
            status=(
                "PASS"
                if delay < 5 and energy < 0.02 and base.get("code") == half.get("code")
                else "FAIL"
            ),
            delay_change_ps=delay,
            relative_energy_change=energy,
            scope="Gear2 5 ps versus 2.5 ps maximum step at TT, 3.3 V, 25 C",
        )
    base = records.get("system_fine")
    coarse = records.get("system_fine_step_check")
    capture = records.get("system_fine_capture_step_check")
    checks["system_fine"] = {"status": "NOT RUN"}
    if base and coarse and capture:
        fields = ("raw", "flags", "captured_bits", "snapshot_code", "snapshot_invalid")
        same = all(coarse["shots"][0][k] == base["shots"][0][k] for k in fields)
        same = same and capture["captured_bits"] == base["shots"][0]["captured_bits"]
        same = same and base["max_step_ns"] <= 0.025
        checks["system_fine"] = dict(
            status="PASS" if same else "FAIL",
            baseline=base["shots"],
            coarser_complete_transaction=coarse["shots"],
            finer_capture=capture["captured_bits"],
            scope="Full mapped MODE 1 at 25 ps and 50 ps maximum step, plus capture-only 12.5 ps, TT, 3.3 V, 25 C, VCTRL=2.8 V",
        )
    return checks
