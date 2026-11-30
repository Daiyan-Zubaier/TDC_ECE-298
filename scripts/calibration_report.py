"""Explicitly scoped host calculations on measured electrical transfer data."""

import matplotlib.pyplot as plt

from benches import FINE_STAGES
from decode_raw import decode_lut


def representatives(edges, count):
    """Midpoint estimates of bracketed boundaries; never new electrical samples."""
    if [e["transition_to"] for e in edges] != list(range(1, count + 1)):
        return None
    boundaries = [0.0] + [(e["lower_ns"] + e["upper_ns"]) / 2 for e in edges]
    return [(a + b) / 2 for a, b in zip(boundaries, boundaries[1:])]


def generate(results, bins, save, table):
    fine_lut = representatives(bins.get("fine", {}).get("typical", []), FINE_STAGES)
    if fine_lut:
        rows = []
        for r in results:
            if (
                r["metadata"].get("kind") == "fine"
                and r["corner"] == "typical"
                and r["vdd"] == 3.3
                and r["temperature_c"] == 25
                and not r["invalid"]
                and "pvt_" not in r["name"]
            ):
                actual = r["metadata"]["interval_ns"]
                estimate = fine_lut[r["code"]]
                rows.append(
                    dict(
                        interval_ns=actual,
                        code=r["code"],
                        estimate_ns=estimate,
                        error_ps=(estimate - actual) * 1000,
                    )
                )
        fig, ax = plt.subplots(figsize=(9, 4), layout="constrained")
        ax.scatter(
            [r["interval_ns"] for r in rows], [r["error_ps"] for r in rows], s=12
        )
        ax.set(
            xlabel="Applied component interval (ns)", ylabel="LUT estimate − input (ps)"
        )
        ax.grid(alpha=0.2)
        fig.suptitle(
            "HOST CALCULATION on transistor samples · TT / 3.3 V / 25 °C\n"
            "In-sample quantization; bracket-midpoint LUT, first bin clipped at zero"
        )
        save(
            fig,
            "fine_quantization",
            dict(
                lut_ns=fine_lut,
                samples=rows,
                scope="Same transfer samples construct and evaluate the LUT; no independent accuracy claim.",
            ),
        )
        table("fine_quantization", rows)

    medium_lut = representatives(bins.get("medium", {}).get("typical", []), 16)
    training = next((r for r in results if r["name"] == "system"), None)
    if not medium_lut or not training:
        return
    raw = training["shots"][0]["raw"]
    offset_ns = training["metadata"]["interval_ns"] - (
        (raw >> 4) * 20 - medium_lut[raw & 15]
    )
    rows = []
    rejected = []
    for r in results:
        if r["metadata"].get("kind") != "system":
            continue
        sequence = r["metadata"].get("sequence", [r["metadata"]] * len(r["shots"]))
        for i, (shot, output) in enumerate(zip(sequence, r["shots"])):
            if shot["mode"]:
                continue
            name = f'{r["name"]}:{i}'
            if output["flags"] != 1:
                rejected.append(name)
                continue
            estimate_ns = (
                decode_lut(
                    output["raw"],
                    [x * 1000 for x in medium_lut],
                    offset_ps=offset_ns * 1000,
                )
                / 1000
            )
            rows.append(
                dict(
                    case=name,
                    input_ns=shot["interval_ns"],
                    raw=output["raw"],
                    estimate_ns=estimate_ns,
                    error_ns=estimate_ns - shot["interval_ns"],
                    calibration_point=r["name"] == "system" and i == 0,
                )
            )
    fig, ax = plt.subplots(figsize=(10, 4), layout="constrained")
    for training_point, marker, label in [
        (True, "*", "Offset training point"),
        (False, "o", "Other complete transistor transactions"),
    ]:
        group = [r for r in rows if r["calibration_point"] == training_point]
        ax.scatter(
            [r["input_ns"] for r in group],
            [r["error_ns"] * 1000 for r in group],
            marker=marker,
            s=100 if training_point else 50,
            zorder=5 if training_point else 3,
            label=label,
        )
    ax.set(
        xlabel="STOP − accepted synchronous START (ns)",
        ylabel="Host reconstruction error (ps)",
    )
    ax.legend()
    ax.grid(alpha=0.2)
    fig.suptitle(
        "HOST CALCULATION from full transistor transactions · TT / 3.3 V / 25 °C\n"
        "Component LUT + one endpoint-offset training shot; sparse verification points"
    )
    save(
        fig,
        "system_reconstruction",
        dict(
            lut_ps=[x * 1000 for x in medium_lut],
            offset_ps=offset_ns * 1000,
            period_ps=20000,
            samples=rows,
            rejected_error_shots=rejected,
            scope="Prelayout ideal-input calibration. Training error is zero by construction; "
            "sparse other shots do not establish a full-system calibrated transfer curve.",
        ),
    )
    table("system_reconstruction", rows)
