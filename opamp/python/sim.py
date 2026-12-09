from pathlib import Path
import subprocess 


def modify_width(device, new_width_val, netlist_path):
    netlist = netlist_path.read_text()
    lines = netlist.splitlines()

    # local variables
    device_line = ""
    old_width = ""
    new_width = ""

    # extract width parameter
    for line in lines:
        if (line.startswith(device + " ")):
            device_line = line
            parameters = line.split()
            for w in parameters:
                if (w.startswith("W=")):
                    width = w.split("=")
                    width_val = width[1]
                    width_val = width_val.removesuffix("u") 
                    width_val = float(width_val)
                    old_width = f"W={width_val}u"
                    new_width = f"W={new_width_val}u"
                    break

    # check if requested device exists
    if (device_line == ""):
        raise ValueError(f"transistor {device} not found")

    # replace original with new parameter            
    modified = device_line.replace(old_width, new_width, 1) 
    modified_netlist = netlist.replace(device_line, modified, 1)

    # write into modified spice file
    new_spice = Path("../simulation/opamp_py_modified.spice")
    new_spice.write_text(modified_netlist)
    return(new_spice)



def get_width(device, netlist_path):
    netlist = netlist_path.read_text()
    lines = netlist.splitlines()

    # local variables
    width_val = ""

    # extract M5 width parameter
    for line in lines:
        if (line.startswith(device + " ")):
            parameters = line.split()
            for w in parameters:
                if (w.startswith("W=")):
                    width = w.split("=")
                    width_val = width[1]
                    width_val = width_val.removesuffix("u") 
                    width_val = float(width_val)
                    return width_val
    if (width_val == ""):
        raise ValueError("Couldn't find width")
    
    
# simulate without changing anything

def simulate(netlist_path): 
      # automate spice simulation                
    spice_sim = subprocess.run(["ngspice", "-b", str(netlist_path)], capture_output=True, text=True)
    # print(spice_sim.stdout)
    # print(spice_sim.stderr)
    # print(spice_sim.returncode)

    # confirm there is no error in simulation
    if spice_sim.returncode != 0:
        raise RuntimeError(spice_sim.stderr)
    
    return spice_sim.stdout


def extract_measurements(output):
    # extract current and voltage values from simulation
    sim_vals = {}
    measurements = output.splitlines()
    for measurement in measurements:
        measurement = measurement.strip() # leading whitespace case
        if (measurement.startswith("v(") or measurement.startswith("i(") or measurement.startswith("gain_vv") or measurement.startswith("unity_freq")):
            parts = measurement.split("=")
            value = float(parts[1])
            name = parts[0].strip()
            sim_vals[name] = value
    
    return sim_vals

# check function logic
# if __name__ == "__main__":
   #  return 