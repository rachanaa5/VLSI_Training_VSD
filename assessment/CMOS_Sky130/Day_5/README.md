# Day 5 — CMOS Inverter Robustness: Supply and Device Variation

## 1. Learning objectives

- Understand how supply-voltage changes affect CMOS inverter behaviour.
- Automate multiple DC sweeps using an Ngspice control loop.
- Review the impact of manufacturing variations on MOSFET and inverter
  characteristics.
- Relate supply and device variation to inverter switching behaviour.

## 2. Topics covered

### Supply-voltage variation

- SPICE simulation of supply-voltage variation.
- Advantages and disadvantages of operating at a lower supply voltage.
- SKY130 supply-variation lab.

### Device variation

- Sources of variation associated with etching and effective device dimensions.
- Oxide-thickness variation.
- SPICE simulation and interpretation of device variation.

## 3. Theoretical background

### Supply-voltage scaling

The dynamic power of a CMOS circuit is commonly approximated by:

\[
P_{dyn}=\alpha C V_{DD}^{2}f
\]

where \(\alpha\) is the switching activity factor, \(C\) is the effective
switched capacitance, \(V_{DD}\) is the supply voltage, and \(f\) is the
switching frequency.

Reducing \(V_{DD}\) can reduce dynamic power substantially. However, lower
supply voltage also reduces available voltage headroom and can affect
switching speed, noise margins, and the ability of a circuit to meet timing.

### Device and process variation

Variations in effective channel dimensions and gate-oxide thickness can change
MOSFET electrical characteristics, including threshold voltage and drive
strength. These changes can shift the inverter VTC and switching threshold.
The amount and direction of the shift depend on the device, process corner,
bias, and nature of the variation.

## 4. Supply-voltage variation simulation

### Netlist and automated DC sweeps

The inverter uses a PMOS with \(W=1\,\mu m\), an NMOS with \(W=0.36\,\mu m\),
and a channel length of \(L=0.15\,\mu m\) for both devices. A 50 fF load
capacitor is connected to the output.

```spice
* Model description
.param temp=27

* Include SKY130 models
.lib "sky130_fd_pr/models/sky130.lib.spice" tt

* CMOS inverter
XM1 out in vdd vdd sky130_fd_pr__pfet_01v8 w=1 l=0.15
XM2 out in 0 0 sky130_fd_pr__nfet_01v8 w=0.36 l=0.15

Cload out 0 50fF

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

![Supply-voltage variation netlist](screenshots/01-supply-variation-netlist.webp)

The loop performs six DC sweeps. The values used for the six plotted runs are:

| DC plot | Supply voltage |
|---|---:|
| `dc1` | 1.8 V |
| `dc2` | 1.6 V |
| `dc3` | 1.4 V |
| `dc4` | 1.2 V |
| `dc5` | 1.0 V |
| `dc6` | 0.8 V |

Each sweep varies the input from 0 V to 1.8 V in 0.01 V increments. The
resulting VTC curves can be overlaid to compare the inverter response at
different supply voltages.

## 5. Device-variation study

The workshop topics include variation associated with etching and oxide
thickness. Such process changes can alter effective channel dimensions and
gate-oxide properties, which in turn affect threshold voltage and transistor
drive strength.

The original workshop notes record a device-variation VTC cursor point of:

- Input coordinate: \(x_0=0.995902\,V\)
- Output coordinate: \(y_0=0.859091\,V\)

This point is retained as a value from the supplied notes. A separate
device-variation netlist, sweep configuration, and corresponding result
screenshot were not included in the supplied screenshot batch, so no further
quantitative conclusion is drawn here.

## 6. Key takeaways

- Supply voltage is a major factor in dynamic power and inverter switching
  behaviour.
- The Ngspice control loop automates six VTC sweeps from 1.8 V down to 0.8 V.
- Device/process variation can shift MOSFET characteristics and the inverter
  VTC.
- Quantitative device-variation conclusions require the corresponding
  simulation setup and result data.
