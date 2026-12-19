# Day 1 — NMOS Fundamentals and Sky130 SPICE Setup

## 1. Learning objectives

- Review the NMOS operating regions and the relationship between drain current,
  gate-source voltage, and drain-source voltage.
- Set up Ngspice with the SKY130 device models.
- Inspect the NFET model, statistical parameters, and process-corner library.
- Simulate the drain-current versus drain-source-voltage characteristics of a
  long-channel NMOS.

## 2. Topics covered

- Introduction to circuit simulation and SPICE.
- NMOS structure, strong inversion, and threshold voltage \(V_t\).
- Body effect and the effect of substrate bias on threshold voltage.
- Resistive (triode) and saturation operating regions.
- SPICE syntax, technology-model inclusion, and basic DC analysis.

## 3. NMOS operating regions

For an NMOS transistor, the ideal long-channel model divides operation into
three regions:

| Region | Approximate condition | Behaviour |
|---|---|---|
| Cut-off | \(V_{GS} < V_t\) | No strong inversion channel; \(I_D\) is approximately zero |
| Linear / triode | \(V_{GS} > V_t\), \(0 \le V_{DS} < V_{GS}-V_t\) | The channel behaves approximately as a voltage-controlled resistance |
| Saturation | \(V_{GS} > V_t\), \(V_{DS} \ge V_{GS}-V_t\) | The channel pinches off near the drain; current ideally becomes less dependent on \(V_{DS}\) |

The ideal long-channel equations are:

**Linear region**

\[
I_D = \mu_n C_{ox}\frac{W}{L}
\left[(V_{GS}-V_t)V_{DS}-\frac{V_{DS}^{2}}{2}\right]
\]

**Saturation region**

\[
I_D = \frac{1}{2}\mu_n C_{ox}\frac{W}{L}(V_{GS}-V_t)^2
\]

These equations are useful for understanding the operating regions. The SKY130
model used in simulation is a BSIM4 model, so simulated results can differ from
the ideal square-law equations.

## 4. SKY130 PDK inspection

The workshop repository was cloned and the device-model files were inspected
under `design/sky130_fd_pr/`.

### Repository and model-file navigation

The terminal screenshot records cloning the workshop repository and navigating
to the NFET model directory.

![Workshop repository and model directory](screenshots/01-workshop-setup.webp)

### NFET model definition

The inspected NFET model uses **BSIM4 Level 54**, model version **4.5**. The
model file also defines statistical mismatch parameters, including slopes for
oxide thickness, threshold voltage, and offset voltage.

![NFET model statistics](screenshots/02-nfet-model-statistics.webp)

### Typical-corner bin parameters

The inspected typical-corner model file reports 63 bins. The screenshot shows
Bin 000 with \(W=1.26\) and \(L=0.15\), along with selected model parameters.

![Typical-corner bin parameters](screenshots/03-typical-corner-bin-parameters.webp)

### Process-corner library

The `sky130.lib.spice` file contains model-library sections for process corners.
The screenshot shows the `tt`, `sf`, `ff`, and `ss` sections and their model
includes.

![SKY130 process-corner library](screenshots/04-process-corner-library.webp)

## 5. Long-channel NMOS DC simulation

### Netlist

The long-channel NMOS test uses \(W=5\,\mu m\) and \(L=2\,\mu m\). The gate
bias is stepped while the drain voltage is swept.

```spice
* Model description
.param temp=27

* Include SKY130 models
.lib "sky130_fd_pr/models/sky130.lib.spice" tt

* NMOS device and bias network
XM1 Vdd n1 0 0 sky130_fd_pr__nfet_01v8 w=5 l=2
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

![Long-channel NMOS netlist](screenshots/05-long-channel-nmos-netlist.webp)

### Simulation result

The current was plotted using:

```text
plot -vdd#branch
```

The DC analysis uses a drain-voltage sweep from 0 V to 1.8 V and gate-bias
steps of 0.2 V. The plotted curves show the low-\(V_{DS}\) linear region and a
more level saturation region. The curve spacing increases with gate bias,
consistent with the qualitative long-channel square-law trend.

The recorded cursor point is:

- \(V_{DS}\) cursor: **1.26577 V**
- Drain-current magnitude: **0.000198 A = 198 µA**

Ngspice plots the current through the voltage source using its branch-current
sign convention; the leading minus sign in `plot -vdd#branch` is used to show
the drain-current magnitude as positive.

![Long-channel NMOS drain-current plot](screenshots/06-long-channel-id-vds-plot.webp)

## 6. Key takeaways

- The SKY130 PDK provides detailed device models and process-corner definitions.
- The long-channel NMOS simulation demonstrates the transition from the linear
  region into saturation as \(V_{DS}\) increases.
- The ideal square-law model is a useful reference, while the PDK's BSIM4 model
  is used for the actual circuit simulation.
