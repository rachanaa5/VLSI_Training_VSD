# Day 2 — Short-Channel Effects and Velocity Saturation

## 1. Learning objectives

- Compare long-channel and short-channel NMOS behaviour.
- Understand why velocity saturation becomes important at smaller channel
  lengths.
- Observe the drain-current response as the gate bias changes.
- Connect MOSFET current-voltage characteristics to the foundations of CMOS
  inverter voltage-transfer characteristics (VTC).

## 2. Topics covered

- SPICE simulation for lower technology nodes.
- Drain current versus gate voltage for long- and short-channel devices.
- Carrier velocity saturation at high lateral electric fields.
- Short-channel drain-current behaviour and channel-length modulation.
- MOSFET switching behaviour and the PMOS/NMOS characteristics used to form a
  CMOS inverter VTC.

## 3. Velocity saturation

In a MOSFET, carrier drift velocity initially increases with lateral electric
field. At sufficiently high fields, the carrier velocity approaches a
saturation value \(v_{sat}\). This effect is particularly important in
short-channel devices because a large portion of the applied drain-source
voltage can fall across a short channel.

As a result, short-channel drain current does not follow the ideal long-channel
square-law relationship over the full operating range. Its dependence on
overdrive voltage can become closer to linear in velocity-saturated operation.

**Channel-length modulation** also causes the drain current to increase
somewhat with \(V_{DS}\) after the device enters saturation. Therefore, the
saturation curves may have a positive slope instead of being perfectly flat.

## 4. Short-channel NMOS DC simulation

### Netlist

The short-channel test uses an NMOS with \(W=0.39\,\mu m\) and
\(L=0.15\,\mu m\).

```spice
* Model description
.param temp=27

* Include SKY130 models
.lib "sky130_fd_pr/models/sky130.lib.spice" tt

* NMOS device and bias network
XM1 Vdd n1 0 0 sky130_fd_pr__nfet_01v8 w=0.39 l=0.15
R1 n1 in 55

Vdd vdd 0 1.8V
Vin in 0 1.8V

* Operating point and DC sweep
.op
.dc Vdd 0 1.8 0.1 Vin 0 1.8 0.2

.control
run
display
setplot dc1
.endc

.end
```

![Short-channel NMOS netlist](screenshots/01-short-channel-nmos-netlist.webp)

### \(I_D\) versus \(V_{DS}\)

The current was plotted using:

```text
plot -vdd#branch
```

The recorded DC plot contains **190 data rows** at **27 °C**. Compared with the
long-channel result from Day 1, the short-channel curves show a different
spacing trend and a noticeable upward slope in the saturation region. This is
consistent with short-channel effects, including velocity saturation and
channel-length modulation.

The highest plotted current is approximately **198 µA** under the shown bias
conditions.

![Short-channel NMOS drain-current versus drain-source voltage](screenshots/02-short-channel-id-vds-plot.webp)

### \(I_D\) versus \(V_{GS}\)

The gate-bias characteristic was also inspected using the current plot:

```text
plot -vdd#branch
```

The device begins conducting significantly in the region of approximately
\(V_{GS}=0.6\,V\), which is the threshold-voltage region for this simulated
device and bias setup. The current then rises with increasing gate voltage.
The plotted response is not expected to follow the ideal long-channel
quadratic relationship across the entire range.

![Short-channel NMOS drain-current versus gate-source voltage](screenshots/03-short-channel-id-vgs-plot.webp)

## 5. Connection to CMOS inverter VTC

A CMOS inverter combines a PMOS pull-up transistor and an NMOS pull-down
transistor. For a low input, the PMOS is on and the NMOS is off, pulling the
output high. For a high input, the NMOS is on and the PMOS is off, pulling the
output low.

The inverter's voltage-transfer characteristic is obtained by considering the
current balance between the PMOS and NMOS devices as the input voltage is
varied. This provides the foundation for the inverter simulations performed
on Day 3.

## 6. Key takeaways

- Shorter channel length increases the importance of high-field effects.
- Velocity saturation changes the relationship between gate overdrive and
  drain current compared with the ideal long-channel square-law model.
- Channel-length modulation explains the non-zero slope visible in the
  saturation region.
- Device current-voltage characteristics form the basis for understanding
  CMOS inverter operation.
