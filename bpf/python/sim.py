from pathlib import Path
import math
import subprocess


SIMULATION_DIR = Path(__file__).resolve().parent.parent / "simulation"

MEASUREMENT_NAMES = {
    "peak_gain",
    "center_freq",
    "bandwidth",
    "quality_factor",
    "power",
    "residual_pp",
    "residual_left",
    "residual_right",
}


def modify_width(device, new_width_val, netlist_path):
    netlist = Path(netlist_path).read_text()
    lines = netlist.splitlines(keepends=True)

    if not math.isfinite(new_width_val) or new_width_val <= 0:
        raise ValueError("Width must be positive and finite")

    # Replace the exact original width token (e.g. W=4u, not W=4.0u).
    for i, line in enumerate(lines):
        parameters = line.split()
        if parameters and parameters[0].lower() == device.lower():
            for w in parameters:
                if w.upper().startswith("W="):
                    old_width = w
                    new_width = f"W={new_width_val}u"
                    lines[i] = line.replace(old_width, new_width, 1)

                    new_spice = SIMULATION_DIR / "bpf_py_modified.spice"
                    new_spice.write_text("".join(lines))
                    return new_spice
            raise ValueError(f"Width not found for transistor {device}")

    raise ValueError(f"Transistor {device} not found")


def get_width(device, netlist_path):
    netlist = Path(netlist_path).read_text()

    for line in netlist.splitlines():
        parameters = line.split()
        if parameters and parameters[0].lower() == device.lower():
            for w in parameters:
                if w.upper().startswith("W="):
                    width_val = w.split("=", 1)[1].lower()
                    if not width_val.endswith("u"):
                        raise ValueError(f"Expected explicit width in um for {device}: {w}")
                    return float(width_val.removesuffix("u"))
            raise ValueError(f"Width not found for transistor {device}")

    raise ValueError(f"Transistor {device} not found")


def simulate(netlist_path):
    spice_sim = subprocess.run(
        ["ngspice", "-b", str(netlist_path)],
        capture_output=True,
        text=True,
    )

    if spice_sim.returncode != 0:
        raise RuntimeError(spice_sim.stderr or spice_sim.stdout)

    return spice_sim.stdout


def extract_measurements(output):
    sim_vals = {}

    for measurement in output.splitlines():
        if "=" not in measurement:
            continue

        name, raw_value = measurement.split("=", 1)
        name = name.strip().lower()

        if name in MEASUREMENT_NAMES:
            # Ignore trailing ngspice metadata: at=, with=, from=, to=.
            tokens = raw_value.split()
            if not tokens:
                raise ValueError(f"Missing value for {name}")
            value = float(tokens[0])
            if not math.isfinite(value):
                raise ValueError(f"Invalid measurement: {name} = {value}")
            sim_vals[name] = value

    missing = MEASUREMENT_NAMES - sim_vals.keys()
    if missing:
        raise ValueError(f"Missing measurements: {', '.join(sorted(missing))}")

    return sim_vals


def is_stable(sim_vals, threshold=1e-6):
    # Nominal transient settling screen, not a proof of stability.
    residuals = [sim_vals[name] for name in (
        "residual_pp", "residual_left", "residual_right"
    )]
    return all(math.isfinite(v) and 0 <= v < threshold for v in residuals)


if __name__ == "__main__":
    original = SIMULATION_DIR / "bpf_original.spice"
    output = simulate(original)
    measurements = extract_measurements(output)

    print(measurements)
    print("Stable:", is_stable(measurements))
