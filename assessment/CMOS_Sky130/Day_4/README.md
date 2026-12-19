# Day 4 — CMOS Inverter Noise-Margin Evaluation

## 1. Learning objectives

- Identify the four voltage levels used to describe inverter noise margins.
- Locate the unity-gain points on the voltage-transfer characteristic.
- Calculate low and high noise margins from the simulated VTC.
- Relate noise margins to the inverter's tolerance to input-voltage noise.

## 2. Topics covered

- Introduction to noise margin.
- \(V_{IL}\), \(V_{IH}\), \(V_{OL}\), and \(V_{OH}\).
- Noise-margin equations and interpretation.
- Noise-margin variation with PMOS width.
- SKY130 noise-margin simulation.

## 3. Noise-margin definitions

The two unity-gain points on the VTC occur where:

\[
\frac{dV_{out}}{dV_{in}}=-1
\]

The lower and upper input-voltage limits are denoted by \(V_{IL}\) and
\(V_{IH}\), respectively. The output low and high levels are denoted by
\(V_{OL}\) and \(V_{OH}\).

**Low noise margin**

\[
NM_L=V_{IL}-V_{OL}
\]

**High noise margin**

\[
NM_H=V_{OH}-V_{IH}
\]

- \(NM_L\) represents the noise allowance for a logic-low signal.
- \(NM_H\) represents the noise allowance for a logic-high signal.

## 4. Extracted simulation values

The recorded Ngspice DC analysis (`dc1`) contains **181 data rows**, with
temperature set to **27 °C** and supply voltage set to **1.8 V**.

| Parameter | Recorded value |
|---|---:|
| \(V_{IL}\) | 0.758197 V |
| \(V_{IH}\) | 0.971311 V |
| \(V_{OH}\) | 1.72273 V |
| \(V_{OL}\) | 0.118182 V |

The VTC is a falling characteristic. Therefore, the lower-input unity-gain
point corresponds to \(V_{IL}\) and the high output value \(V_{OH}\), while
the higher-input unity-gain point corresponds to \(V_{IH}\) and the low output
value \(V_{OL}\).

## 5. Noise-margin calculations

### Low noise margin

\[
\begin{aligned}
NM_L &= V_{IL}-V_{OL}\\
     &= 0.758197-0.118182\\
     &= \boxed{0.640015\,V}
\end{aligned}
\]

![Low noise-margin calculation](screenshots/01-noise-margin-low-calculation.webp)

### High noise margin

\[
\begin{aligned}
NM_H &= V_{OH}-V_{IH}\\
     &= 1.72273-0.971311\\
     &= \boxed{0.751419\,V}
\end{aligned}
\]

![High noise-margin calculation](screenshots/02-noise-margin-high-calculation.webp)

## 6. Interpretation

For the recorded 1.8 V supply condition:

- \(NM_L \approx 0.640\,V\), or approximately **35.6%** of \(V_{DD}\).
- \(NM_H \approx 0.751\,V\), or approximately **41.7%** of \(V_{DD}\).

Both calculated margins are positive. The high noise margin is larger than
the low noise margin for this simulated inverter, so the two logic-level noise
allowances are not identical.

These values describe the simulated inverter under the stated model and bias
conditions. They should not be interpreted as guaranteed limits for every
SKY130 process corner or operating condition.

## 7. Key takeaways

- Noise margins quantify the voltage-noise tolerance of logic-low and
  logic-high signals.
- The unity-gain points on the VTC are used to determine \(V_{IL}\) and
  \(V_{IH}\).
- The recorded results give \(NM_L=0.640015\,V\) and
  \(NM_H=0.751419\,V\).
