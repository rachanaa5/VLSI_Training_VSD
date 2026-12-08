# Task 21 — Pipeline and Retiming in RVMYTH

| | |
|---|---|
| **Project** | [VSDBabySoC](https://github.com/manili/VSDBabySoC) |
| **Topic** | Analysis — pipeline stages and retiming in the RVMYTH core |
| **Tools** | SandPiper (`sandpiper-saas`), Icarus Verilog (`iverilog` / `vvp`), GTKWave |
| **File modified** | `src/module/rvmyth.tlv` |
| **Expression studied** | `*OUT = \|cpu/xreg[17]>>N$value;` with N = 5 (baseline), 1, 8 |

---

## Contents

1. [Objective](#1-objective)
2. [What `>>5` means](#2-what-5-means)
3. [Simulation flow and commands](#3-simulation-flow-and-commands)
4. [Hand-drawn block diagram and calculations](#4-hand-drawn-block-diagram-and-calculations)
5. [Predictions (made before simulating)](#5-predictions-made-before-simulating)
6. [Experiments and results](#6-experiments-and-results)
7. [CPI measurement](#7-cpi-measurement)
8. [Why the author added this retiming](#8-why-the-author-added-this-retiming)
9. [Conclusion](#9-conclusion)

---

## 1. Objective

The output `OUT` of the RVMYTH core is driven by register `x17` of the register file:

```verilog
*OUT = |cpu/xreg[17]>>5$value;
```

This task:

1. Runs the VSDBabySoC pre-synthesis simulation as a baseline and captures `REF`, `CLK`, `reset`, `RV_TO_DAC[9:0]` and `OUT`.
2. Works out what `>>5` means, then changes it to `>>1` and `>>8` and observes the effect.
3. Predicts by hand, before simulating, the delay between the register write and the `OUT` change for each case.
4. Explains why the author retimed this signal, and measures CPI using the valid and PC signals.

## 2. What `>>5` means

In TL-Verilog, `>>N` is the **ahead-of** (retiming) operator. `$sig>>N` means "the value `$sig` had **N clock cycles earlier**". SandPiper builds this by placing **N flip-flops** in series after the point where the signal is produced.

So `|cpu/xreg[17]>>5$value` is the value of `x17` delayed by 5 cycles. Changing N changes only **when** the value appears at `OUT`, not **what** the value is:

| Stage marker | Meaning | Expected effect on `OUT` |
|---|---|---|
| `>>1` | 1 cycle of delay | Fails to compile (see §6.2) |
| `>>5` | 5 cycles of delay (baseline) | Reference timing |
| `>>8` | 8 cycles of delay | Same values, 3 cycles later than `>>5` |

## 3. Simulation flow and commands

```text
rvmyth.tlv ──SandPiper──▶ rvmyth.v / rvmyth_gen.v ──iverilog──▶ pre_synth_sim.out ──vvp──▶ pre_synth_sim.vcd ──▶ GTKWave
```

```bash
# 1. Edit the stage marker
nano src/module/rvmyth.tlv          # change >>5 to >>1 or >>8

# 2. Recompile TL-Verilog and run the pre-synthesis simulation
make -B pre_synth_sim

# 3. View the waveform
gtkwave output/pre_synth_sim/pre_synth_sim.vcd
```

> **Watch out for the Makefile:** the `pre_synth_sim` target runs `iverilog`/`vvp` only
> `if [ ! -f output/pre_synth_sim/pre_synth_sim.vcd ]`. If an old VCD is present, SandPiper
> recompiles but **the simulation does not rerun**, so GTKWave shows the previous waveform.
> Delete the VCD before every experiment:
>
> ```bash
> rm -f output/pre_synth_sim/pre_synth_sim.vcd
> make -B pre_synth_sim
> ```

## 4. Hand-drawn block diagram and calculations

![Hand-drawn notes: clock calculation, retiming delays, CPI and block diagram](images/IMG_20261206_202759.jpg)

**Left page:** clock period and frequency, and the predicted retiming delays for `>>1`, `>>5` and `>>8`.
**Right page:** the relative shifts between cases, the CPI calculation, and the block diagram:
`REF → PLL → CLK → RVMYTH pipeline (@0 PC → @1 Decode → @2 Reg-file read → @3 RF write) → >>1 / >>5 / >>8 flip-flop chains → DAC → OUT`.

## 5. Predictions (made before simulating)

### Clock

| Signal | Period | Frequency |
|---|---|---|
| `REF` | T<sub>REF</sub> = 2 × 141.665 ns = **283.33 ns** | f = 1 / 283.33 ns ≈ **3.53 MHz** |
| `tb_CLK` (PLL output, ×8) | T<sub>CLK</sub> = 283.33 ns / 8 = **35.42 ns** | f = 1 / 35.42 ns ≈ **28.24 MHz** |

### Delay from register write to `OUT` change

```text
Δt = N × T_CLK = N × 35.42 ns
```

| Case | Δ cycles | Δ time |
|---|---|---|
| `>>1` | 1 | 1 × 35.42 ns = ***35.42 ns** |
| `>>5` | 5 | 5 × 35.42 ns = **177.10 ns** |
| `>>8` | 8 | 8 × 35.42 ns = **283.33 ns** |

### Relative shifts

| Comparison | Δ cycles | Δ time |
|---|---|---|
| `>>8` vs `>>5` | 8 − 5 = 3 | 3 × 35.42 ns ≈ **106.25 ns** |
| `>>5` vs `>>1` | 5 − 1 = 4 | 4 × 35.42 ns ≈ **141.67 ns** |

## 6. Experiments and results

### 6.1 Baseline — `>>5`

```verilog
*OUT = |cpu/xreg[17]>>5$value;
```

**Result:** compiled and simulated successfully.

Full 85 µs run: `OUT` toggles regularly, which shows the program loop running and `x17` changing.

![Baseline >>5, full run: REF, OUT, reset](images/baseline.png)

Zoomed to the first ~2.5 µs: `reset`, `REF`, `tb_CLK`, `OUT` and `tb_RV_TO_DAC[9:0]`.
`RV_TO_DAC` steps through `011 → 000 → 001 → 003 → 006 → 00A → 00F → 015 → 01C → 024 → 02D → 037 → 042 → 04E …`.

During the first ~400 ns `(xxx → 011)`, `avsdpll` is still in start-up frequency settling (where transient clock periods of `25 ns` and `33.3 ns` appear before locking).
 
Once the PLL locks (after `1 µs`), `T_CLK` stabilizes at 35.42 ns, and each new sum step on `RV_TO_DAC[9:0] `updates every ~177 ns (`5 × T_CLK` = 5 clock cycles), matching the 5-cycle loop duration.

![Baseline >>5, zoomed: CLK, REF, reset, RV_TO_DAC](images/baseline_f.png)

### 6.2 Experiment — `>>1`

```verilog
*OUT = |cpu/xreg[17]>>1$value;
```

**Result:** **compilation failed.** SandPiper reports:

```text
DEFERRED_ERROR(8) (EARLY-USE): File 'rvmyth.tlv' Line 243 (char 17)
        Signal |cpu/xreg$value is used earlier than it is assigned.
SandPiper returning status 8.
make: *** [Makefile:44: output/compiled_tlv] Error 8
```

`|cpu/xreg$value` is written late in the pipeline (the RF-write stage). With only one cycle of
retiming, `OUT` would have to read the value **before it has been written**. SandPiper checks pipeline
timing when it compiles, so it rejects this. No waveform is produced, which means the 50 ns
prediction for `>>1` cannot be measured.

![>>1 EARLY-USE compile error](images/exp1_1.png)

### 6.3 Experiment — recompile after editing `rvmyth.tlv`

**Result:** after `rvmyth.tlv` was edited again, SandPiper compiled with **no errors** (`rvmyth.v` and `rvmyth_gen.v` generated).
The log also shows that the **`iverilog`/`vvp` step was skipped** because `pre_synth_sim.vcd` already existed (see the warning in §3).
The GTKWave session opened after this run therefore showed the **previous** simulation, not a new one.

![Successful recompile; simulation skipped because VCD exists](images/exp1_2.png)

![Compile and GTKWave log](images/ref1.png)

### 6.4 Experiment — `>>8`

```verilog
*OUT = |cpu/xreg[17]>>8$value;
```

**Result:** compiled and simulated successfully.

The `RV_TO_DAC` sequence is the **same** as in the baseline (`011, 000, 001, 003, 006, 00A, 00F, 015 …`).
Each value appears **later** than in the baseline. Retiming changes only the latency, not what is computed.

![>>8 waveform](images/8pipeline.png)

### 6.5 Predicted vs measured
**Cursor measurements after PLL lock (`Base: 387.5 ns`):**

* **1 cycle (`T_CLK`):** `B+35416 ps` = **35.42 ns** (`35416 ÷ 1000`)
  ![1 cycle cursor measurement (T_CLK = 35.42 ns)](images/1cycle_8.png)

* **5 cycles (`>>5` write → `OUT`):** `B+177080 ps` = **177.08 ns** (`177080 ÷ 1000`)
  ![5 cycles cursor measurement (>>5 = 177.08 ns)](images/5cycle.png)

* **8 cycles (`>>8` write → `OUT`):** `B+283700 ps` = **283.70 ns** (`283700 ÷ 1000`)
  ![8 cycles cursor measurement (>>8 = 283.70 ns)](images/8cycle.png)
  
| Quantity | Predicted | Measured in GTKWave |
|---|---|---|
| T<sub>CLK</sub> | 35.42 ns (28.24 MHz) | 35.416 ns |
| `>>5` write → `OUT` | 5 cycles / 177.1 ns | 177.08 ns |
| `>>8` write → `OUT` | 8 cycles / 283.3 ns | 283.70 ns |
| `>>8` − `>>5` shift | 3 cycles / 106.25 ns | 106.62 ns |
| `>>1` | 1 cycle / 35.42 ns | Not measurable - compilation failed|

## 7. CPI measurement

In `rvmyth.tlv` (and therefore in the generated `rvmyth_gen.v`), `$valid` is defined at stage `@3`:

```verilog
$valid = !(>>1$valid_taken_br || >>2$valid_taken_br || >>1$valid_load ||
           >>2$valid_load    || >>1$valid_jump      || >>2$valid_jump);
```
* **1 loop iteration (`3964.52 ns` → `4141.60 ns`):** `B+177080 ps` = **177.08 ns** (`5` `tb_CLK` cycles: `3` valid cycles + `2` bubble cycles → `CPI = 5 / 3 ≈ 1.67`)
  ![CPI waveform measurement showing tb_CLK, tb_pc, and tb_valid](images/cpi.png)
  
After a taken branch, a load or a jump, the next **2 cycles are invalid** (bubbles). During those cycles `$pc` is
redirected to the branch target, which `$pc` computes from `>>3$br_tgt_pc`. Only cycles where `$valid` is high retire an instruction.

From the hand calculation (one loop iteration):

```text
Total cycles per iteration = 1 + 1 + 3 = 5 cycles   (two 1-cycle instructions + a taken branch costing 3 cycles)
Valid instructions          = 3

CPI = total cycles / valid instructions = 5 / 3 ≈ 1.67
```

A CPI above 1 is the cost of the 3-cycle branch penalty: RVMYTH resolves branches at `@3` and does not predict them.

## 8. Why the author added this retiming

- **To avoid early use.** `xreg[17]` is written in a late pipeline stage. Reading it with too few retiming stages
  (`>>1`) asks for the value before it exists, and SandPiper rejects that. `>>5` reads the value after it is safely written.
- **To get a clean output from a flip-flop.** The retiming flops sit between the register file and the DAC.
  `OUT` therefore comes straight from a flip-flop instead of from register-file and write-back logic. This keeps the
  combinational path into the analog DAC short, so the DAC input changes cleanly once per clock edge.
- **To change timing without touching logic.** In TL-Verilog, timing is separate from function. Changing `>>N` moves the
  observation point by whole cycles while the computed values stay the same, as the `>>5` vs `>>8` waveforms show.
  The cost is latency (3 cycles = 106.62 ns more for `>>8`) plus extra flip-flops.

## 9. Conclusion

- Deriving the clock from `testbench.v` (`141.665 ns` half-period) gives `T_REF = 283.33 ns` (`3.53 MHz`) and `T_CLK = 35.42 ns` (`28.24 MHz`). Measuring in GTKWave after PLL lock (`Base: 387.5 ns`) confirms **`35.416 ns`** for `T_CLK`, **`177.08 ns`** (`5 × T_CLK`) for `>>5`, **`283.70 ns`** (`8 × T_CLK`) for `>>8`, and a **`106.62 ns`** (`3 × T_CLK`) shift between `>>5` and `>>8`.
- Earlier `25 ns` and `33.3 ns` readings during the first `400 ns` (`xxx → 011`) reflected `avsdpll` start-up settling before frequency lock.
- The `>>8` simulation produced the **same `RV_TO_DAC` sequence (`011 → 000 → 001 → 003 → 006 → 00A…`), shifted later in time by 3 cycles (`106.62 ns`)**, confirming that output retiming changes latency without altering functional logic.
- The `>>1` case could not be measured because SandPiper's **EARLY-USE** check rejected reading `xreg[17]` before `@3` writeback (with `>>4` being the smallest valid retiming depth).
- Differences between initial hand estimates and waveform timestamps came from assuming `T_REF = 400 ns` instead of `283.33 ns`, measuring during early PLL start-up, and the 3-stage pipeline latency (`@0` fetch to `@3` RF write) plus `reset` cycles before loop execution.
- Counting `$valid` cycles over a 100-clock GTKWave window after `1 µs` gives **60 valid instructions / 100 cycles = CPI 1.67**, confirming that branch bubbles at `@3` govern throughput and remain unchanged across retiming depths.

## Files

```text
Task/
├── README.md
└── images/
    ├── IMG_20261206_202759.jpg   # hand-drawn block diagram, predictions, CPI
    ├── baseline.png              # >>5 full-run waveform
    ├── baseline_f.png            # >>5 zoomed waveform (CLK, REF, reset, RV_TO_DAC)
    ├── 8pipeline.png             # >>8 waveform
    ├── exp1_1.png                # >>1 EARLY-USE compile error
    ├── exp1_2.png                # recompile log (simulation skipped: VCD present)
    └── ref1.png                  # compile + GTKWave log
```
