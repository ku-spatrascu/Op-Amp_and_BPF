from sim import get_width
from selection import algo1
from pathlib import Path
from itertools import product
from z3 import Real, RealVal, Solver, Or, sat, If


netlist_path = Path("../simulation/opamp_optimized.spice")
target_trans = ["XM7", "XM5"] 
device1 = target_trans[0]
device2 = target_trans[1]
correct_key1 = [1, 1, 0, 0, 1]
correct_key2 = [0, 1, 0, 0, 1]

def algo2(device, correct_key, architecture):
    # get target device widths
    target_width = get_width(device, netlist_path)

    # initial parameters
    n_bits = 5
   

    return size_transistors(n_bits, correct_key, target_width, architecture)
    

def size_transistors(n_bits, correct_key, target_width, architecture):

    # decide which obsfucation method
    if architecture == "vector":
        width_function = effective_width
    elif architecture == "mesh":
        width_function = effective_width_mesh
    else:
        raise ValueError("Unsupported architecture")
    # create 5 width variables
    tolerance = 0.10
    lower_bound = target_width - target_width * tolerance
    upper_bound = target_width + target_width * tolerance

    # generate all possible keys
    all_keys = generate_keys(n_bits)
    wrong_keys = [
    key for key in all_keys
    if tuple(key) != tuple(correct_key)
    ]

    widths = [Real(f"w{i}") for i in range(n_bits)]
    
    solver = Solver()
    solver.set(timeout=20000)

    # add wrong key constraints
    for wrong_key in wrong_keys:
        wrong_width = width_function(widths, wrong_key)
        solver.add(Or(wrong_width < lower_bound,
              wrong_width > upper_bound))
    
    # add constraints for correct key
    for width in widths:
        solver.add(width >= RealVal("0.22"))
    solver.add(width_function(widths, correct_key) == RealVal(target_width))
    max_total_width = target_width * 8
    solver.add(sum(widths) <= max_total_width)

    result = solver.check()
    
    if result == sat:
        model = solver.model()
        width_values = []
        for width in widths:
            value = float(model.evaluate(width).as_fraction())
            width_values.append(value)
            print(f"{width}: {value:.4f} um")
        verify_solution(widths, correct_key, width_function, target_width, model)
        return width_values
    else:
        print("Solver status:", result)
        return None


def effective_width (widths, key):
    total_width = 0
    for width, bit in zip(widths, key):
        total_width += width * bit
    return total_width

def effective_width_mesh (widths, key):
   row1_width = effective_width(widths[:3], key[:3])
   row2_width = effective_width(widths[3:], key[3:])
   
   effective = If(
    row1_width + row2_width == 0,
    RealVal("0"),
    (row1_width * row2_width) / (row1_width + row2_width)
    )
   return effective
    
def generate_keys(n_bits):
    all_keys = []
    for key in product([0, 1], repeat=n_bits):
        all_keys.append(key)
    return all_keys

def verify_solution(widths, correct_key, width_function, target_width, model):
    # Generate all possible keys
    # Calculate effective width for each key
    # Check whether the correct key matches the target
    # Check whether every incorrect key falls outside the tolerance
    fail = 0
    keys = generate_keys(len(correct_key))
    
    tolerance = 0.10
    lower_bound = target_width - target_width * tolerance
    upper_bound = target_width + target_width * tolerance
    for key in keys:
        expression = width_function(widths, key)
        calculated_width = float(model.evaluate(expression).as_fraction())

        if tuple(key) == tuple(correct_key):
            valid = abs(calculated_width - target_width) < 1e-8
        else:
            valid = calculated_width < lower_bound or calculated_width > upper_bound

        if (valid == 0):
            fail += 1
        print(key, "| Width:", calculated_width, "| Valid:", valid)
    print("Failures:", fail)


if __name__ == "__main__":
    print(device1)
    print(correct_key1)
    print(device2)
    print(correct_key2)
    
    
    