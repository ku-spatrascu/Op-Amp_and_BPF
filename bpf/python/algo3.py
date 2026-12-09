"""Correct-key BPF bias calibration via simulated annealing.

Run from bpf/python: python3 algo3.py vector --iterations 250
Requires sim.py and the original/obfuscated batch-ready SPICE netlists.
"""
import argparse
import csv
import math
import random
import re
from pathlib import Path

from sim import extract_measurements, simulate, is_stable

SIM_DIR = Path(__file__).resolve().parent.parent / "simulation"
BIAS_NAMES = ("VG1", "VG2", "VG3", "VB1", "VB2", "VB")
BOUNDS = ((.90, 1.50), (1.00, 1.60), (1.00, 1.65),
          (1.40, 2.15), (0.00, 1.85), (.80, 1.30))
STEPS = (.05, .05, .05, .06, .15, .04)
METRICS = ("peak_gain", "center_freq", "bandwidth", "quality_factor",
           "power", "residual_pp", "residual_left", "residual_right")
RESIDUALS = METRICS[-3:]
THRESHOLD = 1e-6
INVALID_COST = 1e6


def source_lines(netlist):
    """Find only top-level independent bias voltage sources."""
    lines = netlist.splitlines(keepends=True)
    found = {}
    depth = 0
    control = False
    for i, line in enumerate(lines):
        tokens = line.split()
        if not tokens:
            continue
        head = tokens[0].upper()
        if head == ".CONTROL":
            control = True
        elif head == ".ENDC":
            control = False
        elif control:
            if head in ("ALTER", "ALTERPARAM"):
                raise ValueError("Remove optimization alter/alterparam commands from the input netlist.")
            if head == "PLOT":
                raise ValueError("Remove plot commands from the batch netlist.")
        elif head == ".SUBCKT":
            depth += 1
        elif head == ".ENDS":
            depth -= 1
        elif depth == 0 and head in BIAS_NAMES:
            if head in found:
                raise ValueError(f"Duplicate top-level source: {head}")
            # Vname positive negative [DC] numeric_value [other terms]
            idx = 4 if len(tokens) > 3 and tokens[3].upper() == "DC" else 3
            if len(tokens) <= idx:
                raise ValueError(f"Missing voltage for {head}")
            try:
                value = float(tokens[idx])
            except ValueError as exc:
                raise ValueError(f"Use an explicit voltage in volts for {head}: {tokens[idx]}") from exc
            if not math.isfinite(value):
                raise ValueError(f"Non-finite voltage for {head}")
            found[head] = (i, idx, value)
    missing = set(BIAS_NAMES) - found.keys()
    if missing:
        raise ValueError(f"Missing top-level bias sources: {', '.join(sorted(missing))}")
    return lines, found


def read_bias(netlist_path):
    _, found = source_lines(Path(netlist_path).read_text())
    return [found[name][2] for name in BIAS_NAMES]


def modify_bias(bias, netlist_path, output_path=None):
    if len(bias) != len(BIAS_NAMES):
        raise ValueError("Expected six bias values")
    lines, found = source_lines(Path(netlist_path).read_text())
    for name, value in zip(BIAS_NAMES, bias):
        if not math.isfinite(value):
            raise ValueError(f"Invalid bias: {name}")
        i, idx, _ = found[name]
        # Replace exactly the voltage token, preserving other source parameters.
        spans = list(re.finditer(r"\S+", lines[i]))
        match = spans[idx]
        lines[i] = lines[i][:match.start()] + f"{value:.9f}" + lines[i][match.end():]
    path = Path(output_path) if output_path is not None else SIM_DIR / "bpf_bias_modified.spice"
    if path.resolve() == Path(netlist_path).resolve():
        raise ValueError("Refusing to overwrite the input netlist")
    path.write_text("".join(lines))
    return path


def validate(m):
    if not all(math.isfinite(m[k]) for k in METRICS):
        raise ValueError("Non-finite measurement")
    if any(m[k] <= 0 for k in ("center_freq", "bandwidth", "quality_factor", "power")):
        raise ValueError("Nonpositive frequency, bandwidth, Q or power")
    if any(m[k] < 0 for k in RESIDUALS):
        raise ValueError("Negative residual amplitude")
    if not math.isclose(m["quality_factor"], m["center_freq"] / m["bandwidth"], rel_tol=.002):
        raise ValueError("Inconsistent quality factor")


def evaluate(base, actual):
    validate(actual)
    # dB difference directly gives ln(linear gain ratio), avoiding overflow.
    log_gain = (actual["peak_gain"] - base["peak_gain"]) * math.log(10) / 20
    log_freq = math.log(actual["center_freq"] / base["center_freq"])
    log_bw = math.log(actual["bandwidth"] / base["bandwidth"])
    # Cap extreme errors so bad AC responses cannot swamp the settling signal.
    performance = sum(min((x / tol)**2, 100.0) for x, tol in
                      ((log_gain, .05), (log_freq, .05), (log_bw, .20)))
    power_ratio = actual["power"] / base["power"]
    power_penalty = min((max(0.0, power_ratio - 1.20) / .20)**2, 100.0)
    stable = is_stable(actual, THRESHOLD)
    residual = max(actual[k] for k in RESIDUALS)
    settling_penalty = 0.0 if stable else 25.0 + 4.0 * max(0.0, math.log10(residual / THRESHOLD))**2
    gain_ok = math.log(.95) <= log_gain <= math.log(1.05)
    freq_ok = .95 <= actual["center_freq"] / base["center_freq"] <= 1.05
    bw_ok = .80 <= actual["bandwidth"] / base["bandwidth"] <= 1.20
    passed = stable and gain_ok and freq_ok and bw_ok and power_ratio <= 1.20
    status = "pass" if passed else "settled" if stable else "unsettled"
    return performance + power_penalty + settling_penalty, status


def cost(base_parameters, new_netlist_path):
    """Return cost, status, measurements and error (if any)."""
    try:
        actual = extract_measurements(simulate(new_netlist_path))
        score, status = evaluate(base_parameters, actual)
        return score, status, actual, ""
    except (RuntimeError, ValueError, KeyError, OverflowError) as exc:
        return INVALID_COST, "invalid", {}, str(exc)


def rank(result):
    # A passing result outranks a settled but out-of-spec result, and any
    # settled result outranks an unsettled one regardless of apparent AC gain.
    return ({"pass": 0, "settled": 1, "unsettled": 2, "invalid": 3}[result[1]], result[0])


def simulated_annealing(base_parameters, netlist_path, architecture,
                        iterations=250, seed=42, start=None, stop_on_pass=False):
    rng = random.Random(seed)
    netlist_path = Path(netlist_path).resolve()
    prefix = netlist_path.parent / f"bpf_{architecture}"
    trial = prefix.with_name(prefix.name + "_bias_trial.spice")
    snapshot = prefix.with_name(prefix.name + "_best_snapshot.spice")
    history_path = prefix.with_name(prefix.name + "_annealing.csv")
    current_bias = list(read_bias(netlist_path) if start is None else start)
    if len(current_bias) != len(BOUNDS) or any(not lo <= x <= hi for x, (lo, hi) in zip(current_bias, BOUNDS)):
        raise ValueError("Initial bias outside search bounds; adjust BOUNDS deliberately if needed.")
    current = cost(base_parameters, modify_bias(current_bias, netlist_path, trial))
    best = current
    best_bias = current_bias.copy()
    history = []
    # Temperature in normalized-cost units. Cool to 0.10 at the final step.
    t0, tf = 12.0, .10
    print("Initial:", current[1], "cost:", current[0], "measurements:", current[2], flush=True)
    if current[3]:
        print("Initial simulation error:", current[3], flush=True)
    if best[1] != "invalid":
        modify_bias(best_bias, netlist_path, snapshot)
    fieldnames = ["iteration", "temperature", *BIAS_NAMES, "candidate_cost", "status",
                  "accepted", "current_cost", "best_cost", "best_status", *METRICS, "error"]
    with history_path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        def record(i, temperature, bias, result, accepted):
            writer.writerow(dict(iteration=i, temperature=temperature, **dict(zip(BIAS_NAMES, bias)),
                                 candidate_cost=result[0], status=result[1], accepted=accepted,
                                 current_cost=current[0], best_cost=best[0], best_status=best[1],
                                 **result[2], error=result[3]))
            f.flush()
            history.append((i, current[0], best[0]))
        record(0, t0, current_bias, current, True)
        for i in range(1, iterations + 1):
            if stop_on_pass and best[1] == "pass":
                break
            temperature = t0 * (tf / t0)**((i - 1) / max(1, iterations - 1))
            scale = max(.20, math.sqrt(temperature / t0))
            candidate = current_bias.copy()
            # Occasional correlated two-bias move to traverse coupled bias regions.
            count = 2 if rng.random() < .25 else 1
            for j in rng.sample(range(len(BIAS_NAMES)), count):
                lo, hi = BOUNDS[j]
                candidate[j] = round(max(lo, min(hi, candidate[j] + rng.uniform(-1, 1)*STEPS[j]*scale)), 9)
            result = cost(base_parameters, modify_bias(candidate, netlist_path, trial))
            delta = result[0] - current[0]
            accepted = (result[1] != "invalid" and (delta <= 0 or rng.random() < math.exp(-delta / temperature)))
            # Permit an initial random walk when measurements are missing, but
            # never move from a valid point to an invalid one.
            if current[1] == "invalid" and result[1] == "invalid":
                accepted = True
            if accepted:
                current, current_bias = result, candidate.copy()
            if rank(result) < rank(best):
                best, best_bias = result, candidate.copy()
                modify_bias(best_bias, netlist_path, snapshot)
                print(f"Iteration {i}: best {best[1]}, cost={best[0]:.6g}, bias={best_bias}", flush=True)
            record(i, temperature, candidate, result, accepted)
            if i % 10 == 0:
                print(f"{i}/{iterations}: current={current[0]:.5g} ({current[1]}), best={best[0]:.5g} ({best[1]})", flush=True)
    if best[1] == "invalid":
        raise RuntimeError(f"No valid simulation. Inspect {history_path} and verify control block/node names. Last error: {current[3]}")
    # Snapshot exists even when no proposal improved on the initial point.
    final = cost(base_parameters, snapshot)
    print("\nFINAL CALIBRATION", architecture)
    print("Bias:", dict(zip(BIAS_NAMES, best_bias)))
    print("Measurements:", final[2])
    print("Cost:", final[0], "Status:", final[1])
    if final[1] == "unsettled":
        print("WARNING: no settled candidate found; snapshot is NOT a calibrated filter.")
    elif final[1] == "settled":
        print("WARNING: settled candidate remains outside at least one performance tolerance.")
    elif final[1] == "invalid":
        print("WARNING: snapshot failed final re-simulation:", final[3])
    print("Snapshot:", snapshot)
    print("History:", history_path)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(7, 4))
        # Invalid costs are omitted from the graph, but retained in the CSV.
        for index, label in ((1, "Current cost"), (2, "Selected best cost")):
            ax.plot([h[0] for h in history], [h[index] if h[index] < INVALID_COST else float("nan") for h in history], label=label)
        ax.set(xlabel="Iteration", ylabel="Normalized cost", title=f"BPF {architecture.title()} simulated annealing")
        ax.legend(); ax.grid(alpha=.25); fig.tight_layout()
        fig.savefig(prefix.with_name(prefix.name + "_convergence.png"), dpi=200)
        plt.close(fig)
    except ImportError:
        print("matplotlib unavailable; CSV history saved without graph.")
    return best_bias, final[0], history


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("architecture", choices=("vector", "mesh"))
    parser.add_argument("--iterations", type=int, default=250)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--netlist", type=Path, help="Override obfuscated netlist path")
    parser.add_argument("--start", type=Path, help="Optional previous snapshot to read starting biases from")
    parser.add_argument("--stop-on-pass", action="store_true")
    args = parser.parse_args()
    if args.iterations < 1:
        parser.error("--iterations must be positive")
    original = SIM_DIR / "bpf_original.spice"
    base = extract_measurements(simulate(original))
    validate(base)
    if not is_stable(base, THRESHOLD):
        raise RuntimeError("Original BPF baseline does not settle")
    print("Baseline:", base, flush=True)
    netlist = args.netlist or SIM_DIR / f"bpf_{args.architecture}.spice"
    start = read_bias(args.start) if args.start else None
    simulated_annealing(base, netlist, args.architecture, args.iterations,
                        args.seed, start, args.stop_on_pass)


if __name__ == "__main__":
    main()
