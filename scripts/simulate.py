#!/usr/bin/env python3
"""Assert on actual ngspice results; every run retains deck, raw, table and hashes."""
from functools import lru_cache
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
import numpy as np
from project import ROOT, manifest, executable, digest, pdk_root
from benches import defaults, prepare_models, system, system_sequence

OUT = ROOT / "build/simulations"
ERRORS = r"(?im)(^error|fatal|timestep too small|simulation\(s\) aborted|measure.*failed|unknown subckt|unknown model|no such vector)"


def logic(v, vdd):
    if not np.isfinite(v) or not (v < 0.2 * vdd or v > 0.8 * vdd):
        raise AssertionError(f"Ambiguous logic voltage {v:g} V at VDD={vdd:g} V")
    return int(v > vdd / 2)


def decode(values, prefix, width, vdd):
    return sum(logic(values[f"{prefix}_{i}"], vdd) << i for i in range(width))


@lru_cache(maxsize=1)
def model_hashes():
    p = pdk_root() / "gf180mcuD/libs.tech/ngspice"
    return {
        str(f.relative_to(p)): digest(f) for f in sorted(p.rglob("*")) if f.is_file()
    }


def run(b, xschem=False):
    m = manifest()
    directory = OUT / b.name
    prepare_models(directory, b.corner)
    deck = (ROOT / f"build/sim/{b.name}.spice").read_text() if xschem else b.deck()
    path = directory / f"{b.name}.spice"
    started = time.monotonic()
    logpath = directory / f"{b.name}.log"
    previous_path = directory / "result.json"
    previous = json.loads(previous_path.read_text()) if previous_path.exists() else {}
    model_ids = model_hashes()
    simulator_hash = digest(executable("ngspice"))
    cached = (
        previous.get("deck_sha256") == hashlib.sha256(deck.encode()).hexdigest()
        and previous.get("simulator_sha256") == simulator_hash
        and previous.get("circuits") == m["artifacts"]
        and previous.get("pdk_models") == model_ids
        and logpath.exists()
        and all(
            (directory / f"{b.name}.{suffix}").is_file()
            and digest(directory / f"{b.name}.{suffix}")
            == previous.get(suffix, {}).get("sha256")
            for suffix in ("raw", "dat")
        )
    )
    path.write_text(deck)
    returncode = 0
    if not cached:
        with (directory / "console.log").open("w") as console:
            result = subprocess.run(
                [executable("ngspice"), "-b", "-o", str(logpath), str(path)],
                cwd=directory,
                stdout=console,
                stderr=subprocess.STDOUT,
            )
        returncode = result.returncode
    log = logpath.read_text() if logpath.exists() else ""
    if returncode or re.search(ERRORS, log):
        raise RuntimeError(f"{b.name}: ngspice failed; see {logpath}\n{log[-1800:]}")
    values = {
        k.lower(): float(v)
        for k, v in re.findall(r"(?im)^([a-z][a-z0-9_]*)\s*=\s*([-+\d.eE]+)", log)
    }
    # All requested .meas results must exist; ngspice sometimes exits 0 on error.
    requested = re.findall(r"(?im)^\.meas\s+tran\s+(\S+)", deck)
    missing = set(requested) - set(values)
    if missing:
        raise RuntimeError(f"{b.name}: missing measurements {missing}; see {logpath}")
    for check in b.checks:
        actual = decode(values, check["name"], check["width"], b.vdd)
        assert actual == check["expected"], (b.name, check, actual)
    record = {
        "name": b.name,
        "status": "PASS",
        "classification": "transistor-level prelayout",
        "corner": b.corner,
        "vdd": b.vdd,
        "temperature_c": b.temp,
        "max_step_ns": b.step,
        "cached_simulation": cached,
        "pdk_models": model_ids,
        "simulator_sha256": simulator_hash,
        "elapsed_s": time.monotonic() - started,
        "metadata": b.metadata,
        "measurements": values,
        "checks": b.checks,
        "sources": m["sources"],
        "circuits": m["artifacts"],
        "pdk": m["pdk"],
        "deck_sha256": digest(path),
        "ngspice": subprocess.check_output(
            [executable("ngspice"), "--version"], text=True
        ).splitlines()[1:4],
    }
    if b.metadata.get("kind") in ("fine", "medium", "demo"):
        fine = b.metadata["kind"] != "medium"
        prefix = "fine" if fine else "therm"
        n = 9 if fine else 16
        bits = [logic(values[f"{prefix}_{i}"], b.vdd) for i in range(n)]
        code = decode(values, "code", 4, b.vdd)
        overflow = logic(values["overflow"], b.vdd)
        bubble = logic(values["bubble"], b.vdd)
        assert code == (n - sum(bits) if fine else sum(bits) % 16), (b.name, code, bits)
        assert overflow == int(not any(bits) if fine else all(bits))
        assert bubble == int(bits != sorted(bits, reverse=not fine))
        record.update(
            bits=bits,
            code=code,
            overflow=overflow,
            bubble=bubble,
            invalid=bool(overflow or bubble),
        )
    if b.metadata.get("kind") in ("vcd", "demo"):
        assert values["high"] > 0.9 * b.vdd and values["low"] < 0.1 * b.vdd, (
            b.name,
            "output levels",
        )
        data = np.loadtxt(directory / f"{b.name}.dat", skiprows=1)
        names = (
            (directory / f"{b.name}.dat").read_text().splitlines()[0].lower().split()
        )
        t = data[:, 0]
        iv = data[:, names.index("i(vdd)")]
        ic = data[:, names.index("i(vctrl)")]
        # Integrate actual signed source current. Energy includes static draw in
        # the stated window; report it explicitly, not as pure dynamic energy.
        window = (t >= 4e-9) & (t <= 90e-9)

        def mean_current(lo_ns, hi_ns):
            selected = (t >= lo_ns * 1e-9) & (t <= hi_ns * 1e-9)
            return float(
                np.trapz(-iv[selected], t[selected])
                / (t[selected][-1] - t[selected][0])
            )

        record.update(
            current_windows_ns={"idle": [85, 95], "high": [40, 55]},
            core_energy_j=float(np.trapz(-b.vdd * iv[window], t[window])),
            control_energy_j=float(
                np.trapz(-b.metadata["vctrl"] * ic[window], t[window])
            ),
            energy_window_ns=[4, 90],
            control_peak_draw_a=float(-ic.min()),
            control_peak_return_a=float(ic.max()),
            core_idle_a=mean_current(85, 95),
            core_high_a=mean_current(40, 55),
        )
    if b.metadata.get("kind") == "system":
        shots = []
        previous = 0
        sequence = b.metadata.get(
            "sequence", [b.metadata] * (2 if b.metadata["repeat"] else 1)
        )
        for i, shot in enumerate(sequence):
            raw = decode(values, f"raw{i}", 8, b.vdd)
            flags = decode(values, f"status{i}", 3, b.vdd)
            assert flags & 3 == 1, (b.name, "DONE/BUSY", flags)
            assert raw == decode(values, f"held{i}", 8, b.vdd), (
                b.name,
                "unstable raw result",
            )
            should_error = shot.get(
                "error",
                shot.get("timeout", False)
                or (not shot["mode"] and shot["interval_ns"] >= 300),
            )
            if shot.get("boundary"):
                should_error = bool(flags & 4)
            assert bool(flags & 4) == should_error, (b.name, "ERROR", flags)
            if should_error:
                assert raw == previous, (
                    b.name,
                    "error must preserve previous successful byte",
                    raw,
                    previous,
                )
            elif shot["mode"]:
                assert raw <= 8, (b.name, "fine result", raw)
            else:
                assert raw >> 4 == int(shot["interval_ns"] // 20) + 1, (
                    b.name,
                    "coarse result",
                    hex(raw),
                )
            shots.append({"raw": raw, "flags": flags})
            previous = raw
        if b.metadata["repeat"]:
            assert shots[0] == shots[1], (b.name, "repeat differs", shots)
        record["shots"] = shots
    for suffix in ("raw", "dat"):
        f = directory / f"{b.name}.{suffix}"
        assert f.is_file() and f.stat().st_size > 0
        record[suffix] = {"path": str(f.relative_to(ROOT)), "sha256": digest(f)}
    (directory / "result.json").write_text(json.dumps(record, indent=2) + "\n")
    print(
        f'PASS: {b.name} ({record["elapsed_s"]:.1f} s) '
        + str({k: record[k] for k in ("code", "invalid", "shots") if k in record}),
        flush=True,
    )
    return record


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "suite",
        choices=["components", "system", "extended-system", "edge-cases", "all"],
    )
    ap.add_argument("--jobs", type=int, default=int(os.getenv("TDC_JOBS", "2")))
    args = ap.parse_args()
    benches = defaults()
    if args.suite == "components":
        benches = [b for b in benches if b.metadata.get("kind") != "system"]
    elif args.suite == "system":
        benches = [b for b in benches if b.metadata.get("kind") == "system"]
    elif args.suite == "extended-system":
        benches = [
            system(name="system_repeat", repeat=True),
            system(mode=1, name="fine_repeat", repeat=True),
            system(name="system_timeout", timeout=True),
            system(name="system_late", interval=310),
            system(name="system_edge", interval=299),
            system_sequence(),
        ]
    elif args.suite == "edge-cases":
        boundary = system(name="system_aperture", interval=299.9)
        boundary.metadata["boundary"] = True
        benches = [boundary, system(name="system_async_start", start_shift=11)]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(
            pool.map(
                lambda b: run(
                    b, xschem=args.suite not in ("extended-system", "edge-cases")
                ),
                benches,
            )
        )
    (OUT / (args.suite + ".json")).write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
