
from pathlib import Path
import re
import subprocess
import tempfile

# Load our verified Xschem-generated netlist.
source = Path("opamp_verified.spice").read_text()

def simulate_m5(width_um):
    # Change only M5's width, preserving the remaining netlist.
    pattern = r"(?im)^(XM5\b[^\n]*?\bW=)([0-9.]+u)"

    edited, count = re.subn(
        pattern,
        lambda m: m.group(1) + f"{width_um}u",
        source,
        count=1
    )

    if count != 1:
        raise RuntimeError("Could not locate original M5 width.")

    # Run ngspice with a temporary netlist.
    with tempfile.TemporaryDirectory() as folder:
        netlist = Path(folder) / "test.spice"
        netlist.write_text(edited)

        result = subprocess.run(
            ["ngspice", "-b", str(netlist)],
            capture_output=True,
            text=True
        )

    output = result.stdout + "\n" + result.stderr

    if result.returncode != 0 or "Error:" in output:
        raise RuntimeError(output)

    # Read values printed by the existing .control section.
    def measure(name):
        match = re.search(
            rf"(?mi)^\s*{re.escape(name)}\s*=\s*([-+0-9.eE]+)",
            output
        )
        if not match:
            raise RuntimeError(f"Missing {name}\n{output}")
        return float(match.group(1))

    return {
        "vout": measure("v(net2)"),
        "tail_voltage": measure("v(net3)"),
        "supply_current": abs(measure("i(v1)"))
    }


for width in [0.88, 0.22]:
    data = simulate_m5(width)

    print(f"\nM5 width = {width} um")
    print(f"Vout = {data['vout']:.6f} V")
    print(f"Tail voltage = {data['tail_voltage']:.6f} V")
    print(f"Supply current = {data['supply_current'] * 1e6:.3f} uA")

