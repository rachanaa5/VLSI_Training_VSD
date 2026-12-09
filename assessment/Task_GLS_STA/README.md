# BabySoC GLS and Multi-Corner STA

## Objective
Perform gate-level simulation and static timing analysis on the BabySoC design using the Sky130 HD standard-cell library.

## Design Flow
RTL / TL-Verilog
    ↓
SandPiper compilation
    ↓
Pre-synthesis simulation (Icarus Verilog)
    ↓
Yosys synthesis
    ↓
Synthesized netlist
    ↓
Post-synthesis simulation
    ↓
OpenSTA timing analysis

## 1. Gate-Level Simulation
Pre-synthesis and post-synthesis VCD files are available in `waveforms/`.

At the inspected checkpoint, RV_TO_DAC was observed as 11111101 in both waveforms. OUT differed between the two runs. Therefore, complete waveform equivalence has not been established.

## 2. Synthesis
Yosys synthesis completed and generated the synthesized netlist.

Evidence:
- `reports/yosys.log`
- `reports/yosys_synthesis.log`

## 3. Focus-Corner STA
Focus corner: ss_100C_1v60

Clock period: 10.50 ns
Setup uncertainty: 0.30 ns
Hold uncertainty: 0.03 ns

Observed detailed path report:
- Setup slack: -8.3235 ns (VIOLATED)
- Hold slack: +0.6191 ns (MET)

The OpenSTA log reports syntax warnings/errors in the generated STA netlist and aggregate WNS/TNS as -INF. The detailed path values are preserved as tool-reported observations; aggregate metrics and full corner analysis are not considered validated.

## 4. Modified SDC
The modified constraints are in `sdc/modified.sdc`.

## 5. Multi-Corner Analysis
The available Sky130 HD Liberty corner inventory is documented in the project evidence. The required 13-corner sweep and comparison plots are pending; no corner results or plots are fabricated.

## 6. Evidence
- `screenshots/` — terminal and GTKWave screenshots
- `handwritten/` — pipeline/block diagram and handwritten calculations
- `waveforms/` — pre-synthesis and post-synthesis VCD files
- `reports/` — synthesis and STA logs/scripts
- `sdc/` — modified timing constraints

## Conclusion
Synthesis and simulation artifacts were generated, and detailed focus-corner timing paths were obtained. Further validation is required to resolve the OpenSTA netlist parsing issue and complete the prescribed multi-corner analysis.

## Baseline vs Modified SDC Comparison

The baseline clock period was 10.00 ns. The modified clock period was
10.50 ns. Setup uncertainty was 0.30 ns and hold uncertainty was 0.03 ns
for both runs.

| Metric | Baseline | Modified |
|---|---:|---:|
| Clock period | 10.00 ns | 10.50 ns |
| Worst setup path slack | -8.8235 ns | -8.3235 ns |
| Worst hold path slack | +0.6191 ns | +0.6191 ns |

Increasing the clock period by 0.50 ns improved the reported setup-path
slack by 0.50 ns. The setup path remains violated, while the reported
hold path remains met.

OpenSTA reported WNS and TNS as -INF. These aggregate values are not
treated as valid measurements; the detailed setup and hold path reports
are retained for analysis.

## Focus-Corner Timing Analysis

Focus corner: `ss_100C_1v60`

### Detailed setup path

- Startpoint: `_10392_` (`dfxtp_1`)
- Endpoint: `_10233_` (`dfxtp_1`)
- Cell sequence: `dfxtp_1 -> clkinv_1 -> o21ai_0 -> a21oi_1 -> dfxtp_1`
- Data arrival: 18.1395 ns
- Data required: 9.8160 ns
- Setup slack: -8.3235 ns (VIOLATED)

### Detailed hold path

- Startpoint: `_9423_` (`dfxtp_1`)
- Endpoint: `_10265_` (`dfxtp_1`)
- Cell sequence: `dfxtp_1 -> dfxtp_1`
- Data arrival: 0.5368 ns
- Data required: -0.0823 ns
- Hold slack: +0.6191 ns (MET)

### Clock uncertainty

Setup uncertainty reduces the time available for data to arrive before
the capture edge. Hold uncertainty increases the minimum delay required
after the capture edge. Therefore, setup slack decreases with added
setup uncertainty, and hold slack decreases with added hold uncertainty.

### Prediction and comparison

At the focus corner, reference setup slack was -8.5235 ns and modified
setup slack was -8.3235 ns. The net improvement is 0.20 ns:
0.50 ns added clock period minus 0.30 ns setup uncertainty.

Reference hold slack was +0.6491 ns and modified hold slack was
+0.6191 ns, a reduction of 0.03 ns due to hold uncertainty.

### Aggregate metric limitation

OpenSTA returned `-INF` for WNS and TNS in the current runs. These
values are not treated as valid numeric aggregate metrics. The reports
and plots preserve this limitation rather than inventing values.
