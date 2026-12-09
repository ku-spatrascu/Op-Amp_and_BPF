from sim import modify_width, simulate, extract_measurements, get_width
from pathlib import Path
 
netlist_path = Path("../simulation/opamp_optimized.spice")
def algo1():
    # baseline measurements
    output = simulate(netlist_path)
    base_values = extract_measurements(output)
    p_gain = base_values["gain_vv"]
    unity = base_values.get("unity_freq")
    gbw_min = unity * 0.95
    power_max = 1e-3 # 1 mW
    var = 0.05 # tolerance
    p_high = p_gain + p_gain * var
    p_low = p_gain - p_gain * var
    bad_para = {}
    acceptable_range = {}
    # sweep all transistors

    for i in range(1, 9):
        device = f"XM{i}"
        bad_para[device] = []
        sweep = parasweep(device)
        for width, performance in sweep:
            acceptable = 0 # 1 is true, 0 is false
            gain = performance["gain_vv"]
            gbw = performance["unity_freq"]
            power = performance["power_w"]

            gbw_ok = gbw is not None and gbw >= gbw_min
            gain_ok = p_low <= gain <= p_high
            power_ok = power <= power_max

            if (gain_ok and gbw_ok and power_ok):
                acceptable = 1
            bad_para[device].append((width, acceptable))

        sweep_results = bad_para[device]
        passing_widths = [
            width for width, acceptable in sweep_results
            if acceptable == 1
        ]

        print(device, "Passing widths:", passing_widths)
        w_range = width_range(sweep_results)
        acceptable_range[device] = w_range

    ranked = sorted(
        acceptable_range.items(),
        key=lambda item: item[1],
        reverse=True
    )
    return ranked
          
def parasweep(device): # width sweep
    multipliers = [0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0, 1.05,
               1.1, 1.15, 1.2, 1.25, 1.3, 1.35, 1.4, 1.45, 1.5]
    original_width = get_width(device, netlist_path)
    results = []
    
    for multiplier in multipliers:
        sweep_width = original_width * multiplier
        modified = modify_width(device, sweep_width, netlist_path)
        output = simulate(modified)
        modified_values = extract_measurements(output)
        gain = modified_values["gain_vv"]
        power = 3.0 * abs(modified_values["i(v1)"])
        unity = modified_values.get("unity_freq")
        performance = {
         "gain_vv": gain,
         "unity_freq": unity,
          "power_w": power
        }
        results.append((sweep_width , performance))
    return results

def width_range(sweep_results): # sweep_results = [width, acceptable]
    w_ez = 0

    for i in range(len(sweep_results) - 1):
        w1, acceptable1 = sweep_results[i]
        w2, acceptable2 = sweep_results[i + 1]

        if acceptable1 == 1 and acceptable2 == 1:
            w_ez += w2 - w1

    widths = [width for width, acceptable in sweep_results]
    w_r = max(widths) - min(widths)
    w_ob = w_r - w_ez
    # normalized_ob = w_ob / w_r
    return w_ob


if __name__ == "__main__":
    le = algo1()
    print("Replace transistors:", le)