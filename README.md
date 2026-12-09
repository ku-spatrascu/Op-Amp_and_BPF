## Analog IC Design and Parameter Obfuscation

In this project, I designed a two-stage CMOS op-amp and an active-inductor second order bandpass filter (BPF) with the GF180MCU PDK. I then implemented the design methodology presented in [Performance and Security Analysis of Parameter-Obfuscated Analog Circuits](https://doi.org/10.1109/TVLSI.2021.3109062) by V. Venugopal Rao and I. Savidis (2021).

The purpose of parameter obfuscation is to hide the effective dimensions of transistors through key-controlled transistor networks. I implemented both vector (parallel) and mesh (series-parallel) architectures, with two obfuscated transistors and a 10-bit key in each locked circuit.

## Design Process

I implemented three algorithms in Python to automate the obfuscation process:

1. Transistor selection: Sweep transistor widths to determine which transistors the circuit performance is most sensitive to.
2. Transistor sizing: Use Z3 and SMT constraints to determine transistor dimensions that recover the intended effective dimension with the correct key while restricting incorrect-key dimensions.
3. Bias calibration: Use simulated annealing to adjust biasing conditions and recover circuit performance after obfuscation.

## Results

The following results were obtained at the typical process corner, 3 V and 27°C, with the correct key applied to the obfuscated circuits.

| Op-amp | Original | Vector | Mesh |
|---|---:|---:|---:|
| Gain (dB) | 60.67 | 58.20 | 61.93 |
| Unity-gain frequency (MHz) | 22.74 | 21.38 | 25.81 |
| DC power (µW) | 89.03 | 85.89 | 93.34 |

| BPF | Original | Vector | Mesh |
|---|---:|---:|---:|
| Center frequency (GHz) | 2.227 | 2.131 | 2.011 |
| Peak gain (dB) | 21.22 | 22.83 | 20.81 |
| 3-dB bandwidth (MHz) | 63.54 | 44.28 | 28.67 |

I evaluated all 1,024 key combinations for each of the four obfuscated circuits and ran 450 PVT simulations across all six circuit designs. Between 98.73% and 100% of incorrect keys failed to match their respective correct-key response (including unsettled cases).

I also generated MOS-core layouts for area estimation and performed DRC, LVS and parasitic extraction on the baseline op-amp core.

The results followed some of the trends presented in the paper, but neither architecture was better in every aspect. Vector obfuscation had lower estimated area overhead, while mesh obfuscation provided better op-amp gain consistency across PVT. Full performance recovery, resistance to key-recovery attacks and physical verification of all six designs remain limitations.

## Repository

- opamp/ -> Xschem schematics, op-amp netlists, Python algorithms and results.
- bpf/ -> BPF algorithms and netlists, key testing and PVT characterization for both circuits.
- layout_comparison/ -> MOS-core netlists and area-estimation reports.

## Tools and Setup

GF180MCU, Xschem, Ngspice, Python, Z3, Matplotlib, MBG, KLayout, Magic and Netgen.
