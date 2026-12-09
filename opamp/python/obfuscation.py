from pathlib import Path
from sim import simulate, extract_measurements
from sizing import algo2, generate_keys, netlist_path, correct_key1, correct_key2, device1, device2 # consistent netlist_path for sizing and obsufcation
import re
import csv

def get_transistor_definiton(device, netlist_path):
    netlist = netlist_path.read_text()
    lines = netlist.splitlines()

    for line in lines:
        if (line.startswith(device + " ")):
             param = line.split(maxsplit=6)
             name, drain, gate, source, body, model, parameters = param
             dictionary = {
                "name" : name,
                "drain" : drain,
                "gate"  : gate,
                "source" : source,
                "body"  : body,
                "model" : model,
                "parameters" : parameters
            }
             return dictionary

    
    raise ValueError("device doesn't exist")


def generate_mesh(transistor, widths, key):
    branches = []
    mid_node = f"{transistor['name']}_mid"

    for i, width in enumerate(widths):
        transistor_name = f"{transistor['name']}_K{i}"

        if i < 3:
            drain = transistor["drain"]
            source = mid_node
        else:
            drain = mid_node
            source = transistor["source"]

        gate = transistor["gate"] if key[i] == 1 else source
        new_parameters = re.sub(
            r"\bW=\S+",
            f"W={width:.9f}u",
            transistor["parameters"],
            count=1
        )

        branch_line = (
            f"{transistor_name} {drain} {gate} "
            f"{source} {transistor['body']} "
            f"{transistor['model']} {new_parameters}"
        )
        branches.append(branch_line)

    return branches


def generate_vector_branch(transistor, widths, key):
    branches = []

    for i, width in enumerate(widths):
        transistor_name = f"{transistor['name']}_K{i}"
        gate = transistor["gate"] if key[i] == 1 else transistor["source"]
        new_parameters = re.sub(
            r"\bW=\S+",
            f"W={width:.9f}u",
            transistor["parameters"],
            count=1
        )
        branch_line = (
            f"{transistor_name} {transistor['drain']} {gate} "
            f"{transistor['source']} {transistor['body']} "
            f"{transistor['model']} {new_parameters}"   
            )
        branches.append(branch_line)
    
    return branches # 5 spice defined transistors
    
def replace_transistor(device, branches, netlist_path, architecture):
    replacement = "\n".join(branches)

    netlist = netlist_path.read_text()
    lines = netlist.splitlines()

    for line in lines:
        if (line.startswith(device + " ")):
            device_line = line
            break

    modified_netlist = netlist.replace(device_line, replacement, 1)

    if architecture == "vector":
        output_path = Path("../simulation/opamp_vector.spice")
    elif architecture == "mesh":
        output_path = Path("../simulation/opamp_mesh.spice")
    
    output_path.write_text(modified_netlist)
    return output_path

def test_vector_keys(trans1, trans2, widths1, widths2, correct_key1, correct_key2, architecture):
    if architecture == "vector":
        generate = generate_vector_branch
    else:
        generate = generate_mesh

    fieldnames = [
        "architecture",
        "key",
        "is_correct_key",
        "gain_vv",
        "unity_freq",
        "power_W",
        "v(net1)",
        "v(net2)",
        "v(net3)",
        "v(net4)",
        "v(net5)",
        "v(net6)"
        ]
    output_path = Path(f"../results/{architecture}_results.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    all_keys = generate_keys((len(correct_key2) + len(correct_key1)))
    correct_key = tuple(correct_key1 + correct_key2)
    with output_path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for key in all_keys:
            
            test_branch1 = generate(trans1, widths1, key[:5])
            test_branch2 = generate(trans2, widths2, key[5:])
            out_test = replace_transistor(trans1["name"], test_branch1, netlist_path, architecture)
            final_out_test = replace_transistor(trans2["name"], test_branch2, out_test, architecture)
            tested_sim = extract_measurements(simulate(final_out_test))

            row = {
                    "architecture": architecture,
                    "key": "".join(map(str, key)),
                    "is_correct_key": tuple(key) == tuple(correct_key),
                    "gain_vv": tested_sim.get("gain_vv"),
                    "unity_freq": tested_sim.get("unity_freq"),
                    "power_W": 3.0 * abs(tested_sim.get("i(v1)", 0)),
                }

            for node in range(1, 7):
                name = f"v(net{node})"
                row[name] = tested_sim.get(name)
            writer.writerow(row)

if __name__ == "__main__":
    

    # implementation
    print(device1)
    widths1 = algo2(device1, correct_key1, "vector")
    print(device2)
    widths2 = algo2(device2, correct_key2, "vector")

    trans1 = get_transistor_definiton(device1, netlist_path)
    trans2 = get_transistor_definiton(device2, netlist_path)

    test_vector_keys(trans1, trans2, widths1, widths2, correct_key1, correct_key2, "vector")


    
   

    

    



