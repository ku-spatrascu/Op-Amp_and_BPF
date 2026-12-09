from pathlib import Path
from sim import extract_measurements, simulate
import math
import random
import matplotlib.pyplot as plt

def simulated_annealing(base_parameters, netlist_path):
    current_bias = [12e-6, 0.0, 3.0]

    bounds = [
        (5e-6, 25e-6),  # I0
        (-0.1, 0.0),     # VBN
        (3.0, 3.1)       # VBP
    ]

    steps = [1e-6, 0.02, 0.02]
    modified_path = modify_bias(*current_bias, netlist_path)
    current_cost = cost(base_parameters, modified_path)
    best_bias = current_bias.copy()
    best_cost = current_cost
    temperature = 0.02
    history = []

    for i in range(100):
        candidate = current_bias.copy()
        index = random.randrange(3) # random bias parameter
        step = random.uniform(-steps[index], steps[index])
        lower, upper = bounds[index]
        candidate[index] = max(
            lower,
            min(candidate[index] + step, upper)
        )

        modified_path = modify_bias(*candidate, netlist_path)
        new_cost = cost(base_parameters, modified_path)
        delta_cost = new_cost - current_cost

        if (delta_cost <= 0):
            current_cost = new_cost
            current_bias = candidate.copy()
        else: 
            acceptance_probability = math.exp(-delta_cost / temperature)
            if random.random() <= acceptance_probability:
                current_cost = new_cost
                current_bias = candidate.copy()

        if new_cost < best_cost:
            best_bias = candidate.copy()
            best_cost = new_cost

            Path("../simulation/mesh_best_snapshot.spice").write_text(
                modified_path.read_text()
                )

        history.append((i, current_cost, best_cost))
        temperature *= 0.97

    iterations = [entry[0] for entry in history]
    current_costs = [entry[1] for entry in history]
    best_costs = [entry[2] for entry in history]

    plt.plot(iterations, current_costs, label="Current cost")
    plt.plot(iterations, best_costs, label="Best cost")

    plt.xlabel("Iteration")
    plt.ylabel("Cost")
    plt.title("Mesh Op-Amp Simulated Annealing")
    plt.legend()
    plt.grid(True)

    plt.savefig("mesh_convergence.png", dpi=300)
    plt.show()

    return best_bias, best_cost, history

def modify_bias(bias_current, vbn, vbp, netlist_path): 
    device_line = None
    netlist = netlist_path.read_text()
    lines = netlist.splitlines()

    # local variables
    modified_netlist = ""

    modified_netlist = netlist



    # extract parameter
    for line in lines:
        if (line.startswith("I0 ")):
            device_line = line
            parameters = line.split()
            parameters[3] = f"{bias_current:.8e}"
            modified = " ".join(parameters)
            modified_netlist = modified_netlist.replace(device_line, modified, 1)

        elif line.startswith("VBN "):
            device_line = line
            parameters = line.split()
            parameters[3] = f"{vbn:.8e}"
            modified = " ".join(parameters)
            modified_netlist = modified_netlist.replace(device_line, modified, 1)
            
        elif line.startswith("VBP "):
            device_line = line
            parameters = line.split()
            parameters[3] = f"{vbp:.8e}"
            modified = " ".join(parameters)
            modified_netlist = modified_netlist.replace(device_line, modified, 1)

    # write into modified spice file
    new_spice = Path("../simulation/opamp_bias_modified.spice")
    new_spice.write_text(modified_netlist)
    return(new_spice)

def cost(base_parameters, new_netlist_path):
    
    new_parameters = extract_measurements(simulate(new_netlist_path))

    total_cost = 0.0

    for key in ("gain_vv", "unity_freq"):
        target = base_parameters[key]
        actual = new_parameters.get(key)
        if actual is None or not math.isfinite(actual):
            total_cost += 10.0
        else:
            relative_cost = ((actual - target) / target) ** 2
            total_cost += relative_cost

    if total_cost < 0.01:
        print("Low-cost candidate:")
        print("Measurements:", new_parameters)
        print("Cost:", total_cost)

    return total_cost

if __name__ == "__main__": 
    base_parameters = {
    "gain_vv": 1079.58,
    "unity_freq": 22.7419e6,
    "v(net2)": 1.771509
}
    netlist_path = Path("../simulation/opamp_mesh.spice")
    random.seed(42)
    best_bias, best_cost, history = simulated_annealing(
    base_parameters,
    netlist_path
)

    best_path = modify_bias(*best_bias, netlist_path)
    best_measurements = extract_measurements(simulate(best_path))

    print("Optimized measurements:", best_measurements)

    print(best_bias)
    print("Minimum cost:", best_cost)

    print(history)

    


