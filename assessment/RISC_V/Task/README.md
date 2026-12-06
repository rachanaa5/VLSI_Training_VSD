# TASK 21 --- Pipeline and Retiming in RVMYTH

**Project:** VSDBabySoC\
**Assessment:** Pipeline and retiming in RVMYTH\
**Simulation tools:** SandPiper, Icarus Verilog (`iverilog`/`vvp`),
GTKWave\
**Source file:** `src/module/rvmyth.tlv`

------------------------------------------------------------------------

## 1. Objective

The objective of this task is to examine the timing of the RVMYTH
processor output while changing the pipeline stage marker used to
observe the value of `cpu/xreg[17]`.

The experiments compare the baseline stage marker `>>5` with stage
marker `>>8`, and investigate stage marker `>>1`. The generated Verilog
and simulation waveforms are used to analyze signal availability, output
timing, and pipeline behavior.

## 2. Simulation flow

``` text
TL-Verilog source (rvmyth.tlv)
          |
          v
      SandPiper
          |
          v
  Generated Verilog
          |
          v
 Icarus Verilog simulation
          |
          v
  VCD waveform output
          |
          v
      GTKWave
```

The TL-Verilog source is edited for each experiment. SandPiper generates
the Verilog, Icarus runs the simulation, and GTKWave is used to inspect
the VCD waveform.

## 3. Handwritten notes

Attach clear photographs or scans of the handwritten calculations and
diagram in the `images/handwritten/` folder.

### 3.1 Block diagram

![Handwritten RVMYTH block
diagram](images/handwritten/block_diagram.jpg)

> Replace the image path above with the exact filename of your
> handwritten block diagram.

### 3.2 Handwritten timing predictions and calculations

![Handwritten timing predictions and
calculations](images/handwritten/timing_calculations.jpg)

> Include your predicted behavior for `>>5`, `>>1`, and `>>8`, along
> with the measured cycle and time differences.

### 3.3 Handwritten CPI calculation

![Handwritten CPI calculation](images/handwritten/cpi_calculation.jpg)

> Include the valid instruction count, total cycles used, and the final
> CPI calculation. Use the measurement method and signal definitions
> from your assessment.

## 4. Experiment results

The expression under investigation is:

``` verilog
*OUT = |cpu/xreg[17]>>N$value;
```

Here, `N` is the stage marker being tested.

### 4.1 Baseline --- `>>5`

**Source expression:**

``` verilog
*OUT = |cpu/xreg[17]>>5$value;
```

**Result:** Baseline simulation completed successfully.

**Waveform:**

![Baseline GTKWave output](images/baseline.webp)

**Explanation:**

Stage five is used as the reference experiment. The waveform is
inspected to observe the clock (`tb_CLK`), reset, reference signal
(`REF`), output (`OUT`), and exposed `RV_TO_DAC[9:0]` signal. The
baseline timing is compared against the stage-eight experiment.

### 4.2 Pipeline experiment --- `>>8`

**Source expression:**

``` verilog
*OUT = |cpu/xreg[17]>>8$value;
```

**Result:** Compilation and simulation completed successfully.

**Waveform:**

![Stage eight GTKWave output](images/8pipeline.webp)

**Explanation:**

The stage marker was changed from five to eight. The resulting waveform
was compared with the baseline waveform to observe the change in signal
timing. Record the exact transition and cycle difference measured in
GTKWave in the handwritten calculations and below.

  -----------------------------------------------------------------------
  Measurement                    Baseline `>>5`          Experiment `>>8`
  ------------------- ------------------------- -------------------------
  Clock period              Fill measured value       Fill measured value

  Relevant                  Fill measured value       Fill measured value
  register-change                               
  cycle                                         

  `OUT` transition          Fill measured value       Fill measured value
  cycle                                         

  Cycle difference          Fill measured value       Fill measured value

  Time difference           Fill measured value       Fill measured value
  -----------------------------------------------------------------------

**Measured timing calculation:**

``` text
Δcycles = output transition cycle − relevant register-change cycle

Δtime = Δcycles × clock period
```

Use the actual GTKWave cursor readings. Do not estimate or invent the
measured values.

### 4.3 Experiment 1_1 --- `>>1`

**Source expression:**

``` verilog
*OUT = |cpu/xreg[17]>>1$value;
```

**Result:** SandPiper reported an `EARLY-USE` compilation error.

**Explanation:**

The signal was accessed at a stage earlier than the stage at which it
was available. Since compilation failed, this experiment did not produce
a valid simulation waveform or measurable output delay. Document the
compiler error as the result of this experiment rather than treating it
as a successful waveform measurement.

**Compiler output / screenshot:**

![Experiment 1_1 result](images/exp1_1.webp)

> Add the screenshot of the `>>1` compilation error at this path.

### 4.4 Experiment 1_2

**Stage marker / source expression:**
`<!-- Enter the exact stage marker tested for exp1_2 -->`

**Result:** `<!-- Enter the actual compile and simulation result -->`

**Waveform or output screenshot:**

![Experiment 1_2 result](images/exp1_2.webp)

**Explanation:** `<!-- Describe the actual observation from exp1_2. -->`

> Replace this section with the actual experiment details. Do not assume
> the stage marker or result if it differs from the experiments above.

### 4.5 REF waveform

**Purpose:** The `REF` signal is included as a reference signal in the
simulation waveform and is compared alongside the clock, reset, and
output signals.

![REF waveform](images/ref1.webp)

> Add the relevant REF waveform screenshot at this path and explain the
> specific timing relationship you observed.

## 5. Timing formulas used

### Clock period

``` text
Tclk = time between consecutive rising edges of CLK
```

### Cycle-to-time conversion

``` text
Δt = Δcycles × Tclk
```

### Cycle difference

``` text
Δcycles = cycle at OUT transition − cycle at the reference event
```

State which reference event you used (for example, the relevant register
update) so the calculation can be reproduced.

## 6. CPI calculation

CPI means **Cycles Per Instruction**.

``` text
CPI = total clock cycles / number of instructions retired
```

Use the valid and PC-related signals in the generated Verilog to
identify valid instruction activity and track instruction flow. Do not
count invalid pipeline bubbles as retired instructions.

  CPI quantity                                                  Value
  ----------------------------- -------------------------------------
  Total clock cycles included                     Fill measured count
  Instructions retired                            Fill measured count
  CPI                             Total cycles ÷ retired instructions

**Calculation:**

``` text
CPI = __________ cycles / __________ retired instructions
    = __________
```

Document the measurement window and the signals used to count valid
instructions. Keep the method consistent when comparing results.

## 7. Retiming explanation

Retiming is a timing optimization technique in which registers or
pipeline boundaries are moved or adjusted to redistribute logic delay
across pipeline stages.

In a pipelined processor, a signal becomes available at a particular
stage. Accessing it before that point can cause an early-use problem.
The `>>1` experiment demonstrated this constraint through the SandPiper
`EARLY-USE` error.

The successful `>>5` and `>>8` experiments allowed waveform comparison
and showed that the selected observation stage affects the timing seen
at the output.

In general, a well-balanced pipeline can reduce the maximum
combinational delay per stage and help achieve a higher clock frequency.
The design must still preserve correct functionality and valid
instruction sequencing.

## 8. Comments and commands used

### Source comment / experiment annotation

Use comments in the source or README to identify the experiment and
stage marker, for example:

``` verilog
// Baseline experiment: observe xreg[17] at stage 5
*OUT = |cpu/xreg[17]>>5$value;
```

``` verilog
// Experiment: observe xreg[17] at stage 8
*OUT = |cpu/xreg[17]>>8$value;
```

``` verilog
// Experiment: stage 1; compilation reports EARLY-USE
*OUT = |cpu/xreg[17]>>1$value;
```

Only retain the comment corresponding to the active experiment in the
source file, or document each experiment separately.

### Commands

``` bash
# Run the pre-synthesis simulation
make pre_synth_sim

# If an existing VCD prevents the simulation target from rerunning:
rm -f output/pre_synth_sim/pre_synth_sim.vcd
make -B pre_synth_sim

# Open the waveform
gtkwave output/pre_synth_sim/pre_synth_sim.vcd
```

## 9. Files and evidence

Include the following evidence in the repository:

-   [ ] Handwritten block diagram
-   [ ] Handwritten timing predictions and calculations
-   [ ] Handwritten CPI calculation
-   [ ] Baseline `>>5` waveform
-   [ ] `>>8` waveform
-   [ ] `>>1` compiler error / experiment result
-   [ ] `exp1_2` result and explanation
-   [ ] `REF` waveform
-   [ ] Generated Verilog snippets showing relevant valid and PC signals
-   [ ] Simulation commands and relevant source/testbench files

## 10. Conclusion

This task provided practical experience with the RVMYTH pipeline and the
TL-Verilog simulation flow. The baseline and stage-eight experiments
were compared using GTKWave, while the stage-one experiment demonstrated
an early-use constraint during compilation. Timing calculations and CPI
analysis were used to connect the observed waveforms with pipeline
behavior.

**Final conclusion:** Update this paragraph with your measured
cycle/time values and final CPI result before submitting the assessment.
