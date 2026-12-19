# Day 3 — CMOS Inverter VTC and Transient Simulation

## 1. Learning objectives

- Build and simulate a CMOS inverter using SKY130 PMOS and NMOS models.
- Observe the static voltage-transfer characteristic (VTC).
- Understand the inverter switching threshold \(V_M\).
- Examine the time-domain response of the inverter to a pulsed input.

## 2. Topics covered

- SPICE deck creation and simulation of a CMOS inverter.
- CMOS inverter switching threshold.
- Analytical relationship between switching threshold and PMOS/NMOS sizing.
- Static and transient simulation.
- Effect of increasing PMOS width on inverter behaviour.
- CMOS inverter applications in clock networks and static timing analysis.

## 3. Switching threshold and transistor sizing

The inverter switching threshold \(V_M\) is the input voltage at which the
input and output voltages are equal:

\[
V_{in}=V_{out}=V_M
\]

For an approximately symmetric inverter supplied by \(V_{DD}=1.8\,V\), the
switching threshold is expected to be near:

\[
V_M \approx \frac{V_{DD}}{2}=0.9\,V
\]

The PMOS is commonly made wider than the NMOS because hole mobility is lower
than electron mobility. Adjusting the PMOS-to-NMOS sizing ratio changes the
relative pull-up and pull-down strengths and therefore shifts the VTC and
switching threshold. The required ratio depends on the device models and
design targets; it should not be treated as a universal fixed value.

## 4. Static simulation — voltage-transfer characteristic

The DC transfer curve was plotted using:

```text
plot out vs in
```

The recorded simulation contains **181 data rows** at **27 °C**. As the input
moves from 0 V toward 1.8 V, the output changes from a high level near 1.8 V
to a low level near 0 V. The steep transition region is centred approximately
around **0.85–0.9 V** in the displayed plot.

![CMOS inverter voltage-transfer characteristic](screenshots/01-cmos-inverter-vtc.webp)

## 5. Dynamic simulation — transient response

The transient waveform was plotted using:

```text
plot out vs time in
```

The displayed transient result contains **97 data rows** over **0 to 10 ns**.
The input pulse (blue) switches between approximately 0 V and 1.8 V. The
output (red) responds inversely: it goes low when the input is high and goes
high when the input is low.

The output edges are not instantaneous. Their finite slopes result from the
time required to charge and discharge the load capacitance through the
conducting PMOS and NMOS devices.

![CMOS inverter transient response](screenshots/02-cmos-inverter-transient.webp)

## 6. Key takeaways

- The DC VTC shows the inverter's static input-output relationship.
- The switching threshold is the point where \(V_{in}=V_{out}\).
- PMOS/NMOS sizing affects the balance between pull-up and pull-down
  behaviour and shifts the VTC.
- The transient simulation demonstrates the inverter's time-domain response
  and the effect of load capacitance on transition edges.
