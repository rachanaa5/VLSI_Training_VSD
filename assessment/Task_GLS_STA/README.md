# VSDBabySoC — Gate-Level Simulation and Multi-Corner STA

## Task Description
Synthesize `VSDBabySoC` using Yosys (`tt_025C_1v80` Sky130 standard-cell library), verify pre-synthesis RTL vs. post-synthesis gate-level waveforms at the assigned checkpoint (**63.98 µs**), and perform multi-corner Static Timing Analysis (STA) across all **13 PVT corners** using OpenSTA.

| Parameter | Assigned Value | Description |
| :--- | :--- | :--- |
| **Synthesis Library Corner** | `tt_025C_1v80` | Sky130 standard-cell library used for Yosys logic synthesis. |
| **GLS Checkpoint** | `63.98 µs` | Simulation timestamp where `RV_TO_DAC[9:0]` and `OUT` are compared. |
| **Reference Clock Period** | `10.00 ns` | Baseline clock period on `pll/CLK` with zero clock uncertainty. |
| **Custom Clock Period** | `10.50 ns` | Assigned clock period on `pll/CLK` for custom multi-corner STA. |
| **Setup Uncertainty** | `0.30 ns` | Timing margin subtracted from the capture edge for setup checks. |
| **Hold Uncertainty** | `0.03 ns` | Timing margin added to the capture edge for hold checks. |
| **Focus Corner** | `ss_100C_1v60` | Slow-process corner (100 °C, 1.60 V) used for detailed path deep-dive. |

---

## Hand-Drawn GLS + STA Flow & Step 3 Predictions
### GLS + STA Flow Diagram
![GLS + STA Flow Diagram](handwritten/hw1.jpg)

### Step 3 — Handwritten Slack Predictions & Corner Sketch
![Step 3 Handwritten Predictions](handwritten/hw2.jpg)

### Flow Summary
- **VSDBabySoC RTL & Pre-Synthesis Simulation:** Simulated the RTL design with Icarus Verilog (`iverilog`) to generate `waveforms/pre_synth_sim.vcd`.
- **Yosys Synthesis (`tt_025C_1v80`):** Synthesized the design into the gate-level netlist (`vsdbabysoc.synth.v`) mapped to Sky130 standard cells (`reports/yosys.log`).
- **Post-Synthesis Gate-Level Simulation (GLS):** Compiled the synthesized netlist with Sky130 cell models (`-DPOST_SYNTH_SIM`) to generate `waveforms/post_synth_sim.vcd` and verified waveform equivalence at **63.98 µs**.
- **OpenSTA Multi-Corner Sweep (13 PVT Corners):** Evaluated worst setup slack and worst hold slack across all 13 Sky130 corners comparing the **10.00 ns reference** run against the **10.50 ns custom** run.

---

## Step 1 — Gate-Level Simulation vs. RTL Comparison

### Pre-Synthesis RTL Waveform (`63.98 µs`)
![Pre-Synthesis RTL Waveform](waveforms/Screenshot%202026-12-08%20195721.png)

### Post-Synthesis Gate-Level Waveform (`63.98 µs`)
![Post-Synthesis GLS Waveform](waveforms/Screenshot%202026-12-08%20195921.png)

### Checkpoint Verification (`63.98 µs`)
| Signal at `63.98 µs` | Pre-Synthesis (RTL) | Post-Synthesis (GLS) | Status |
| :--- | :--- | :--- | :--- |
| **`tb_RV_TO_DAC[9:0]`** | `0x0FD` (`11111101` / `253`) | `0x0FD` (`11111101` / `253`) | **Match** |
| **`OUT`** | `0` | `0` | **Match** |

### Startup Behavior: RTL vs Gate-Level Simulation

The VCD files use a timescale of 1 ps. At simulation
start, `tb_RV_TO_DAC[9:0]` is initially unknown (`X`)
in both simulations.

The first fully defined binary value is observed at:

| Simulation | First defined time |
|---|---:|
| Pre-synthesis RTL | 162.5 ns |
| Post-synthesis GLS | 163.5 ns |

The gate-level output becomes fully defined 1.0 ns
later than the RTL output. This difference is consistent
with the propagation and initialization behavior of the
synthesized standard-cell implementation.

At the assigned checkpoint of 63.98 us, the uploaded
waveform comparison shows:

- RV_TO_DAC[9:0] = 0x0FD in both simulations.
- OUT = 0 in both simulations.

Therefore, the startup difference does not indicate a
mismatch at the assigned checkpoint.

---

## Step 2 & Step 4 — Multi-Corner STA Results (13 PVT Corners)

### 13-Corner Reference vs. Custom Timing Summary
Full automated sweep results are stored in [`reports/multicorner_results.csv`](reports/multicorner_results.csv):

| PVT Corner | Ref Setup Slack (ns) | Custom Setup Slack (ns) | Ref Hold Slack (ns) | Custom Hold Slack (ns) |
| :--- | :---: | :---: | :---: | :---: |
| `tt_025C_1v80` | `-0.6006` | `-0.4006` | `+0.3156` | `+0.2856` |
| `ff_100C_1v65` | `+0.8536` | `+1.0536` | `+0.2545` | `+0.2245` |
| `ff_100C_1v95` | `+2.3544` | `+2.5544` | `+0.2007` | `+0.1707` |
| `ff_n40C_1v56` | `-0.6071` | `-0.4071` | `+0.2978` | `+0.2678` |
| `ff_n40C_1v65` | `+0.4706` | `+0.6706` | `+0.2609` | `+0.2309` |
| `ff_n40C_1v76` | `+1.4009` | `+1.6009` | `+0.2296` | `+0.1996` |
| `ss_100C_1v40` | `-15.8080` | `-15.6080` | `+0.9140` | `+0.8840` |
| **`ss_100C_1v60` (Focus)** | **`-8.5235`** | **`-8.3235`** | **`+0.6491`** | **`+0.6191`** |
| `ss_n40C_1v28` | `-83.9996` | `-83.7996` | `+1.8393` | `+1.8093` |
| `ss_n40C_1v35` | `-50.3618` | `-50.1618` | `+1.3567` | `+1.3267` |
| `ss_n40C_1v40` | `-37.1827` | `-36.9827` | `+1.1337` | `+1.1037` |
| `ss_n40C_1v44` | `-30.8468` | `-30.6468` | `+0.9987` | `+0.9687` |
| `ss_n40C_1v76` | `-6.7292` | `-6.5292` | `+0.5104` | `+0.4804` |

*(Note: Due to unlinked analog blackboxes `avsdpll` and `avsddac` in the synthesized netlist, OpenSTA reports aggregate `WNS`/`TNS` as `-INF`, while exact register-to-register worst setup and hold path slacks are extracted per corner.)*

---

## Step 3 — Handwritten Prediction vs. OpenSTA Verification (`ss_100C_1v60`)

- **Setup Slack Equation:**
  $$\text{Slack}_{\text{setup, custom}} = \text{Slack}_{\text{setup, ref}} + (T_{\text{new}} - T_{\text{ref}}) - T_{\text{setup\_unc}} = -8.5235 + (10.50 - 10.00) - 0.30 = \mathbf{-8.3235\text{ ns}}$$
- **Hold Slack Equation:**
  $$\text{Slack}_{\text{hold, custom}} = \text{Slack}_{\text{hold, ref}} - T_{\text{hold\_unc}} = +0.6491 - 0.03 = \mathbf{+0.6191\text{ ns}}$$

| Timing Check (`ss_100C_1v60`) | 10.00 ns Reference | Hand Prediction | OpenSTA Custom Result | Error |
| :--- | :---: | :---: | :---: | :---: |
| **Worst Setup Slack (`max`)** | `-8.5235 ns` | `-8.3235 ns` | `-8.3235 ns` | `0.0000 ns` |
| **Worst Hold Slack (`min`)** | `+0.6491 ns` | `+0.6191 ns` | `+0.6191 ns` | `0.0000 ns` |

---

## Multi-Corner Comparison Plots (Reference vs. Custom)

### 1. Worst Setup Slack vs. PVT Corner
![Worst Setup Slack vs Corner](plots/graph1_setup_slack.png)

### 2. Worst Hold Slack vs. PVT Corner
![Worst Hold Slack vs Corner](plots/graph2_hold_slack.png)

### 3. WNS Status Across Corners
![WNS Status Across Corners](plots/graph3_wns_status.png)

### 4. TNS Status Across Corners
![TNS Status Across Corners](plots/graph4_tns_status.png)

---

## Step 5 — Focus-Corner Deep Dive (`ss_100C_1v60`)

### OpenSTA Path Report Snapshot
![Focus Corner Setup and Hold Report](waveforms/Screenshot%202026-12-08%20204006.png)

### Hand-Drawn Worst Setup & Hold Paths
## Step 6 — Conceptual Analysis
![Step 6 Handwritten Answer](handwritten/hw3.jpg)

- **Worst Setup Path (`-8.3235 ns`, VIOLATED):**
  - **Startpoint:** `_10392_` (`sky130_fd_sc_hd__dfxtp_1`)
  - **Logic Path:** `_10392_/Q` (`7.2659 ns`) $\rightarrow$ `_8062_/Y` (`clkinv_1`, `9.4399 ns`) $\rightarrow$ `_9277_/Y` (`o21ai_0`, `1.1689 ns`) $\rightarrow$ `_9278_/Y` (`a21oi_1`, `0.2614 ns`) $\rightarrow$ `_10233_/D` (`0.0034 ns`)
  - **Data Arrival Time:** `18.1395 ns` vs. **Data Required Time:** `9.8160 ns` (`10.50 - 0.30 - 0.3840`)
- **Worst Hold Path (`+0.6191 ns`, MET):**
  - **Startpoint:** `_9423_` (`sky130_fd_sc_hd__dfxtp_1`) $\rightarrow$ **Endpoint:** `_10265_` (`sky130_fd_sc_hd__dfxtp_1`)
  - **Data Arrival Time:** `0.5368 ns` vs. **Data Required Time:** `-0.0823 ns` (`0.03 - 0.1123`)

---

## Step 6 — Conceptual Analysis
- **Effect of Clock Period & Uncertainty on Setup vs. Hold:** Setup timing checks data arrival at the *next* clock edge ($T_{\text{clk}}$), so increasing the period from `10.00 ns` to `10.50 ns` (`+0.50 ns`) minus `0.30 ns` setup uncertainty produces a net **`+0.20 ns`** setup slack improvement across every corner. Hold timing checks data stability at the *same* launch clock edge ($t = 0$), making it completely independent of $T_{\text{clk}}$; adding `0.03 ns` hold uncertainty reduces hold slack by **`-0.03 ns`** across all corners.
- **Corner & Temperature Inversion Behavior:** Slow-process low-voltage corners (`ss_100C_1v60` and especially `ss_n40C_1v28`, where low voltage and cold temperature inversion increase cell delay) suffer severe setup violations while having large positive hold slack, whereas fast corners (`ff_100C_1v95`) easily meet setup timing but exhibit the smallest hold margins.

---

## Repository Structure & Scripts
- [`sdc/reference.sdc`](sdc/reference.sdc) & [`sdc/baseline.sdc`](sdc/baseline.sdc) — 10.00 ns baseline clock constraints
- [`sdc/modified.sdc`](sdc/modified.sdc) — 10.50 ns clock with 0.30 ns setup and 0.03 ns hold uncertainty
- [`reports/run_13_corners.py`](reports/run_13_corners.py) — Multi-corner OpenSTA automation script across all 13 Sky130 corners
- [`reports/plot_13_corners.py`](reports/plot_13_corners.py) — Matplotlib script generating the 4 reference vs. custom comparison plots
- [`reports/focus_corner.tcl`](reports/focus_corner.tcl) & [`reports/deep_dive.tcl`](reports/deep_dive.tcl) — OpenSTA scripts for `ss_100C_1v60` max/min path reports
- [`reports/multicorner_results.csv`](reports/multicorner_results.csv) — Extracted setup and hold slack table for all 13 corners

## Conclusion
Pre-synthesis RTL and post-synthesis gate-level simulations matched at the **63.98 µs** checkpoint with `tb_RV_TO_DAC[9:0] = 0x0FD` and `OUT = 0`. Across all 13 PVT corners in OpenSTA, changing `pll/CLK` from `10.00 ns` to `10.50 ns` with `0.30 ns` setup uncertainty and `0.03 ns` hold uncertainty shifted setup slack by `+0.20 ns` (`-8.5235 ns` to `-8.3235 ns` at `ss_100C_1v60`) and hold slack by `-0.03 ns` (`+0.6491 ns` to `+0.6191 ns`), matching hand predictions to four decimal places.
