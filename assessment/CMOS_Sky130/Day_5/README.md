# Day 5 — CMOS Inverter: Supply-Voltage and Device Variation

## 1. Learning objectives

- Understand how supply-voltage changes affect CMOS inverter behaviour.
- Automate multiple DC sweeps using an Ngspice control loop.
- Interpret inverter voltage-transfer characteristics (VTCs) at different supply voltages.
- Understand how process variations can affect MOSFET characteristics and inverter switching behaviour.

## 2. Topics covered

### Supply-voltage variation
- DC simulation of a CMOS inverter at different supply voltages.
- Advantages and trade-offs of operating at a lower supply voltage.
- Comparison of inverter VTC curves across supply-voltage values.

### Device and process variation
- Variation in effective channel dimensions due to fabrication and etching.
- Gate-oxide thickness variation.
- Possible effects of process variation on threshold voltage, drive strength and inverter characteristics.

## 3. Theoretical background

### 3.1 Supply-voltage scaling

The dynamic power of a CMOS circuit is commonly approximated by:

\[
P_{dyn}=\alpha C V_{DD}^{2}f
\]

where:

- \(\alpha\) is the switching activity factor,
- \(C\) is the effective switched capacitance,
- \(V_{DD}\) is the supply voltage, and
- \(f\) is the switching frequency.

Reducing \(V_{DD}\) can significantly reduce dynamic power because the supply voltage is squared in this relationship. However, a lower supply voltage also reduces voltage headroom and can affect propagation delay, noise margins and the ability of a circuit to meet timing requirements.

### 3.2 Device and process variation

Fabrication variations can change a MOSFET's effective channel length, channel width and gate-oxide thickness. These changes can influence threshold voltage, drive current and other electrical characteristics.

In a CMOS inverter, changes in the PMOS and NMOS characteristics can shift the voltage-transfer curve (VTC), including its transition region. The direction and magnitude of the shift depend on the type of variation and the operating conditions.

## 4. Supply-voltage variation simulation

### 4.1 Inverter netlist

The simulated inverter uses:

| Parameter | Value |
|---|---:|
| PMOS width | 1 µm |
| NMOS width | 0.36 µm |
| Channel length (both devices) | 0.15 µm |
| Output load capacitance | 50 fF |
| Initial supply voltage | 1.8 V |
| Temperature | 27 °C |
| Process corner | TT |

The Ngspice netlist includes the SKY130 device models, defines the CMOS inverter and sets up the supply-voltage sweep.

```spice
* Model description
.param temp=27

* Include SKY130 model library
.lib "sky130_fd_pr/models/sky130.lib.spice" tt

* CMOS inverter
XM1 out in vdd vdd sky130_fd_pr__pfet_01v8 w=1 l=0.15
XM2 out in 0 0 sky130_fd_pr__nfet_01v8 w=0.36 l=0.15

* Output load
Cload out 0 50fF

* Supply and input sources
Vdd vdd 0 1.8V
Vin in 0 1.8V

.control
let powersupply = 1.8
alter Vdd = powersupply

let voltagesupplyvariation = 0
dowhile voltagesupplyvariation < 6
  dc Vin 0 1.8 0.01

  let powersupply = powersupply - 0.2
  alter Vdd = powersupply
  let voltagesupplyvariation = voltagesupplyvariation + 1
end

plot dc1.out vs in dc2.out vs in dc3.out vs in dc4.out vs in dc5.out vs in dc6.out vs in xlabel "input voltage (V)" ylabel "output voltage (V)" title "Inverter DC characteristics as a function of supply voltage"
.endc

.end
```

**Netlist and sweep setup**

![Ngspice netlist for the supply-voltage variation experiment](screenshots/01-supply-variation-netlist.webp)

### 4.2 DC transfer characteristic at 1.8 V

The first DC sweep is performed with the supply voltage set to 1.8 V. The input voltage is swept from 0 V to 1.8 V in increments of 0.01 V, and the output voltage is plotted against the input voltage.

![CMOS inverter DC transfer characteristic at 1.8 V](screenshots/Screenshot%202026-12-19%20182321.png)

The curve shows the expected inverting behaviour:

- At a low input voltage, the output remains close to the supply voltage.
- As the input approaches the transition region, the output voltage falls rapidly.
- At a high input voltage, the output approaches 0 V.

The Ngspice cursor displayed the following point on the plotted VTC:

| Cursor coordinate | Value |
|---|---:|
| Input voltage, \(x_0\) | 0.995902 V |
| Output voltage, \(y_0\) | 0.859091 V |

These are cursor coordinates from the plotted 1.8 V DC transfer curve. They are not, by themselves, a measured switching threshold or a device-variation result.

### 4.3 Automated supply-voltage sweeps

The control loop performs six DC sweeps. The supply starts at 1.8 V and is reduced by 0.2 V after each sweep.

| DC plot | Supply voltage |
|---|---:|
| `dc1` | 1.8 V |
| `dc2` | 1.6 V |
| `dc3` | 1.4 V |
| `dc4` | 1.2 V |
| `dc5` | 1.0 V |
| `dc6` | 0.8 V |

For every run, the input voltage is swept from 0 V to 1.8 V in 0.01 V increments. The six resulting output-versus-input curves are plotted together for comparison.

**Overlaid VTC curves**

![CMOS inverter VTC curves at six supply voltages from 1.8 V to 0.8 V](screenshots/Screenshot%202026-12-19%20191031.png)

### 4.4 Observations

The overlaid curves demonstrate how the inverter response changes as the supply voltage is reduced:

1. The high output level decreases with the supply voltage. Each curve begins near its corresponding \(V_{DD}\) value.
2. The transition region moves towards a lower input voltage as the supply voltage is reduced in this simulation.
3. The output transition remains steep, but its position and voltage range depend on the selected supply voltage.
4. The six curves make the effect of supply scaling visible in a single comparison plot.

The plotted curves are simulation results for the specified SKY130 model, device dimensions, load and temperature. The observations should not be treated as universal numerical switching thresholds for every CMOS inverter.

## 5. Device-variation study

The workshop also covers the effect of fabrication-related variations, including changes in effective channel dimensions and gate-oxide thickness.

Such variations can modify transistor threshold voltage and drive strength. Since the inverter VTC depends on the relative behaviour of its PMOS and NMOS devices, these changes may affect the location and shape of the transition region.

A quantitative device-variation conclusion requires a clearly specified variation parameter, simulation setup and corresponding result data. The screenshots documented in this section of the repository show the supply-voltage sweep; they do not establish a separate device-variation measurement.

## 6. Key takeaways

- Dynamic power is proportional to the square of the supply voltage under the common first-order approximation.
- Lowering the supply voltage can reduce dynamic power, but it also changes the inverter's voltage-transfer behaviour and may affect timing and noise margins.
- An Ngspice control loop can automate repeated DC sweeps efficiently.
- Six VTC curves were generated for supply voltages from 1.8 V down to 0.8 V in 0.2 V steps.
- Process variations can change MOSFET electrical characteristics and consequently affect the inverter VTC.
