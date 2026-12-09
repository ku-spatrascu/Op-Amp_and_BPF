from sim import modify_width, simulate, extract_measurements, get_width, is_stable
from pathlib import Path
import csv
import math


SIMULATION_DIR = Path(__file__).resolve().parent.parent / "simulation"
netlist_path = SIMULATION_DIR / "bpf_original.spice"
DEVICES = [f"XM{i}" for i in range(1, 15)] + ["XMIN", "XMOUT"]
MULTIPLIERS = [i / 100 for i in range(50, 151, 5)]
GAIN_TOL = 0.05       # relative tolerance in linear voltage gain
FREQ_TOL = 0.05
BW_TOL = 0.20
POWER_INCREASE = 0.20
STABILITY_THRESHOLD = 1e-6  # V peak-to-peak at each monitored node
METRICS = ["peak_gain", "center_freq", "bandwidth", "quality_factor",
           "power", "residual_pp", "residual_left", "residual_right"]


def valid_metrics(values):
    # Reject boundary peaks (AC sweep: 10 MHz to 10 GHz) and invalid bandwidths.
    return (all(math.isfinite(values[k]) for k in METRICS)
            and 1e7 < values["center_freq"] < 1e10
            and values["bandwidth"] > 0
            and values["quality_factor"] > 0
            and values["power"] > 0
            and all(values[k] >= 0 for k in METRICS[-3:]))


def classify(performance, base):
    if not valid_metrics(performance):
        return "invalid", ["invalid_metrics"]
    gain = 10 ** (performance["peak_gain"] / 20)
    base_gain = 10 ** (base["peak_gain"] / 20)
    checks = {
        "gain": abs(gain / base_gain - 1) <= GAIN_TOL,
        "frequency": abs(performance["center_freq"] / base["center_freq"] - 1) <= FREQ_TOL,
        "bandwidth": abs(performance["bandwidth"] / base["bandwidth"] - 1) <= BW_TOL,
        "power": performance["power"] <= base["power"] * (1 + POWER_INCREASE),
    }
    failures = [name for name, passed in checks.items() if not passed]
    if not is_stable(performance, threshold=STABILITY_THRESHOLD):
        return "unsettled", failures + ["stability"]
    return ("pass" if not failures else "performance_fail"), failures


def parasweep(device):
    original_width = get_width(device, netlist_path)
    results = []
    for multiplier in MULTIPLIERS:
        sweep_width = round(original_width * multiplier, 10)
        # Geometry errors are configuration errors: stop rather than rank them.
        modified = modify_width(device, sweep_width, netlist_path)
        if not math.isclose(get_width(device, modified), sweep_width, rel_tol=1e-10):
            raise RuntimeError(f"Width replacement failed for {device}")
        try:
            output = simulate(modified)
            performance = extract_measurements(output)
            results.append((sweep_width, performance, ""))
        except (RuntimeError, ValueError) as exc:
            # Missing -3 dB crossings or simulator errors are not proof of instability.
            results.append((sweep_width, None, str(exc)))
    return results


def width_range(sweep_results):
    # Original Algorithm 1: intervals with two passing endpoints are acceptable.
    # Unknown/invalid endpoints are not counted as verified acceptable.
    w_ez = 0.0
    for (w1, a1), (w2, a2) in zip(sweep_results, sweep_results[1:]):
        if a1 == 1 and a2 == 1:
            w_ez += w2 - w1
    w_r = sweep_results[-1][0] - sweep_results[0][0]
    return max(0.0, min(w_r, w_r - w_ez))


def algo1():
    # Validate all device names and explicit numeric widths before the sweep.
    for device in DEVICES:
        get_width(device, netlist_path)
    base = extract_measurements(simulate(netlist_path))
    if not valid_metrics(base) or not is_stable(base, threshold=STABILITY_THRESHOLD):
        raise RuntimeError("Baseline has invalid metrics or fails settling test")

    print("Baseline:", base, flush=True)
    print("Nominal sweep: 16 devices x 21 widths = 336 simulations", flush=True)
    print("Tolerances: gain +/-5% (linear), frequency +/-5%, bandwidth +/-20%, "
          "power <=120% of baseline, residuals <1 uV", flush=True)

    rankings = []
    csv_path = SIMULATION_DIR / "algo1_sweep_results.csv"
    ranking_path = SIMULATION_DIR / "algo1_rankings.csv"
    columns = ["device", "width_um", "width_multiplier", "status", "failures", "error"] + METRICS
    with csv_path.open("w", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=columns)
        writer.writeheader()
        for device in DEVICES:
            original_width = get_width(device, netlist_path)
            print(f"\nSweeping {device} (W={original_width:g} um)...", flush=True)
            sweep = parasweep(device)
            binary_results = []
            optimistic_results = []
            passing_widths = []
            counts = {k: 0 for k in ("pass", "performance_fail", "unsettled", "invalid")}
            for width, performance, error in sweep:
                if performance is None:
                    status, failures = "invalid", ["simulation_or_measurement_error"]
                else:
                    status, failures = classify(performance, base)
                counts[status] += 1
                passed = int(status == "pass")
                binary_results.append((width, passed))
                # Lower bound on obfuscation if all invalid points would pass.
                optimistic_results.append((width, int(status in ("pass", "invalid"))))
                if passed:
                    passing_widths.append(width)
                writer.writerow({"device": device, "width_um": width,
                                 "width_multiplier": width / original_width,
                                 "status": status, "failures": ";".join(failures),
                                 "error": error, **(performance or {})})
            csv_file.flush()
            w_ob = width_range(binary_results)
            w_r = binary_results[-1][0] - binary_results[0][0]
            score = w_ob / w_r
            score_lower = width_range(optimistic_results) / w_r
            baseline_status = binary_results[MULTIPLIERS.index(1.0)][1]
            if not baseline_status:
                print(f"WARNING: nominal width did not pass for {device}; check simulation reproducibility.", flush=True)
            record = {"device": device, "original_width_um": original_width,
                      "obfuscated_width_um": w_ob, "normalized_obfuscation": score,
                      "normalized_lower_bound": score_lower,
                      "nominal_width_pass": baseline_status, **counts}
            rankings.append(record)
            print("Passing widths:", passing_widths, flush=True)
            print(f"Obfuscation score: {score:.4f} (lower bound {score_lower:.4f}); "
                  f"pass={counts['pass']}, performance fail={counts['performance_fail']}, "
                  f"unsettled={counts['unsettled']}, invalid={counts['invalid']}", flush=True)

    # Rank verified evidence conservatively: unknown samples cannot inflate the ranking.
    rankings.sort(key=lambda r: (r["nominal_width_pass"], r["normalized_lower_bound"],
                                 -r["invalid"]), reverse=True)
    with ranking_path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rankings[0]))
        writer.writeheader()
        writer.writerows(rankings)
    print("\nRanked candidates (conservative normalized score):", flush=True)
    for r in rankings:
        print(f"{r['device']:5s}  {r['normalized_lower_bound']:.4f} to "
              f"{r['normalized_obfuscation']:.4f}  "
              f"unsettled={r['unsettled']:2d}  invalid={r['invalid']:2d}")
    print(f"\nSweep data: {csv_path}\nRankings: {ranking_path}")
    return [(r["device"], r["normalized_lower_bound"]) for r in rankings]


if __name__ == "__main__":
    ranked = algo1()
    print("Replace transistor candidates:", ranked)
