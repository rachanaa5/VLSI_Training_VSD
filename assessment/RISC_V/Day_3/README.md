# Day 3 — Digital Logic with TL-Verilog and Makerchip

Day 3 introduces **Transaction-Level Verilog (TL-Verilog)** using the **Makerchip IDE** (`myth.makerchip.com`). The labs start with simple combinational logic, move on to sequential logic (counters, Fibonacci, sequential calculator), and finish with **pipelining** and **validity**, the concepts used to build the RISC-V CPU on Days 4 and 5.

## Makerchip IDE layout

Each screenshot shows the same IDE panes:

| Pane | Purpose |
|---|---|
| **EDITOR** | TL-Verilog source code (`\TLV` region) |
| **LOG** | SandPiper (TL-Verilog → SystemVerilog) and Verilator compile/simulation messages |
| **DIAGRAM** | Auto-generated block diagram of the logic, grouped by pipeline (`|calc`, `|cpu`) and stage (`@0`, `@1`, …) |
| **WAVEFORM** | Simulated signal values per clock cycle |
| **VIZ** | Visualisation (used on Day 4 for the register file) |

### TL-Verilog syntax used in these labs

| Syntax | Meaning |
|---|---|
| `$sig` | Pipe signal; it does not need to be declared |
| `*sig` | SystemVerilog signal, e.g. `*reset`, `*cyc_cnt` |
| `$sig[7:0]` | Signal width, needed only where the signal is assigned |
| `|calc` | Pipeline scope |
| `@1`, `@2` … | Pipeline stage; logic in a higher stage is registered relative to a lower stage |
| `>>1$sig` | Value of `$sig` from the previous cycle (one flip-flop) |
| `?$valid` | "When" scope: the logic inside is only meaningful when `$valid` is 1 |

> **Note on the red LOG / `TLV Exit Code: 5`:** many screenshots show `LOGIC_ERROR (UNASSIGNED-SIG)` messages such as *"Signal `$in1` is used but never assigned."* This is expected for these exercises. Inputs such as `$in1`, `$in2`, `$aa`, `$rand1` are deliberately left unassigned, and Makerchip drives them with **random stimulus**. That is why the waveforms still show changing input values. The design compiles and simulates normally.

---

## 1. Combinational Logic

### 1.1 Pipelining tutorial — Pythagoras example

![Day 3.1 – Makerchip pipelining tutorial](img/Day_3.1_tutorial.png)

The first screenshot is Makerchip's built-in **Pipelining Tutorial**, which calculates the length of the hypotenuse:

```tlv
$aa_sq[7:0] = $aa[3:0] ** 2;
$bb_sq[7:0] = $bb[3:0] ** 2;
$cc_sq[8:0] = $aa_sq + $bb_sq;
$cc[4:0]    = sqrt($cc_sq);
```

The DIAGRAM shows the `|calc` pipeline inside `/top`. The WAVEFORM lists every signal for each cycle, e.g. `$aa = 3`, `$aa_sq = 09`, `$bb = d`, `$bb_sq = a9`. The tutorial introduces how the IDE is used before the labs start.

### 1.2 Inverter

```tlv
$reset = *reset;
$out = ! $in1;
```

![Day 3.2 – Inverter](img/Day_3.2_inverter.png)

**Observation:** `$out` is always the complement of `$in1`. In the waveform, whenever `@0$in1` is high `@0$out` is low, and the other way round. The diagram shows a single `$in1 → $out` connection in stage `@0`.

### 1.3 Logic gates — AND (`&`)

```tlv
// Sample logical operators.
// |: OR
// &: AND
// ^: XOR
$out = $in1 & $in2;
```

![Day 3.3 – Two-input AND gate](img/Day_3.3.png)

**Observation:** `$out` is high only in cycles where both `$in1` and `$in2` are high. Replacing `&` with `|` or `^` gives OR or XOR in the same way.

### 1.4 Vector adder

```tlv
$out[4:0] = $in1[3:0] + $in2[3:0];
```

![Day 3.4 – 4-bit vector adder](img/Day_3.4.png)

**Observation:** two 4-bit inputs are added into a 5-bit output, so the carry is kept. Waveform examples (hex): `7 + 5 = 0c`, `3 + 4 = 07`, `c + 5 = 11`, `3 + d = 10`, `f + f = 1e`.

### 1.5 2:1 multiplexer

```tlv
$out = $sel ? $in1 : $in2;
```

![Day 3.5 – 2:1 MUX using the ternary operator](img/Day_3.5.png)

**Observation:** when `$sel = 1` the output follows `$in1`; when `$sel = 0` it follows `$in2`. The diagram shows `$in1`, `$in2` and `$sel` all feeding `$out`.

### 1.6 Combinational calculator (32-bit)

```tlv
$val1[31:0] = $rand1[3:0];
$val2[31:0] = $rand2[3:0];
$add[31:0]  = $val1 + $val2;
$sub[31:0]  = $val1 - $val2;
$mul[31:0]  = $val1 * $val2;
$div[31:0]  = $val1 / $val2;
$out[31:0]  = $op[1] ? ($op[0] ? $add : $sub) : ($op[0] ? $mul : $div);
```

![Day 3.6 – 32-bit combinational calculator](img/Day_3.6.png)

The calculator computes all four operations in parallel, and the 2-bit `$op` selects which result goes to `$out`:

| `$op` | Operation |
|---|---|
| `2'b00` | divide |
| `2'b01` | multiply |
| `2'b10` | subtract |
| `2'b11` | add |

**Observation:** in the highlighted cycle `$rand1 = 7`, `$rand2 = 0`, `$op = 3` → `$out = $add = 0000_0007`. A subtraction such as `1 - 7` appears as `ffff_fffa`, the two's-complement form of −6.

### 1.7 Calculator without bit widths (1-bit signals)

```tlv
$val1 = $rand1;
$val2 = $rand2;
$add  = $val1 + $val2;
...
$out  = $op[1] ? ($op[0] ? $add : $sub) : ($op[0] ? $mul : $div);
```

![Day 3.7 – Calculator with default 1-bit signals](img/Day_3.7.png)

**Observation:** when no width is given, TL-Verilog treats each signal as **1 bit**. The diagram has the same structure as the 32-bit version, but the waveform shows single-bit high/low traces instead of hex values. This shows why the widths in 1.6 are needed.

---

## 2. Sequential Logic

### 2.1 Fibonacci series

```tlv
$num[15:0] = *reset ? 1
                    : >>1$num + >>2$num;
```

![Day 3.8 – Fibonacci sequence](img/Day_3.8.png)

`>>1$num` and `>>2$num` are the values of `$num` one and two cycles earlier. Each new value is the sum of the previous two. During reset the output is held at 1.

**Observation:** the waveform values are hex: `0001, 0002, 0003, 0005, 0008, 000d, 0015, 0022, 0037, 0059, 0090, 00e9` = 1, 2, 3, 5, 8, **13, 21, 34, 55, 89, 144, 233**. The diagram shows the feedback path from stages `@1`/`@2` back to `$num` in `@0`.

### 2.2 Sequential calculator

The calculator from 1.6 is made sequential: the previous result is fed back as the first operand, as on a real calculator.

```tlv
$val1[31:0] = $rand1[3:0];
$val2[31:0] = $rand2[3:0];
...
$out[31:0]  = $reset ? 0 : ($op[1] ? ($op[0] ? ...   // (line continues off-screen)
$val1[31:0] = >>1$out[31:0];
```

![Day 3.9 – Sequential calculator](img/Day_3.9.png)

**Observation:** the new line `$val1 = >>1$out` takes the output from the previous cycle as the next operand. `$out` is cleared to 0 on reset. The diagram shows `$out` going through a flip-flop in `@1` and back.

> The screenshot was taken while editing: line 16 (`$val1 = $rand1[3:0]`) is still present alongside the new line 23. In the final version only the `>>1$out` assignment should drive `$val1`, because a signal can have only one assignment.

---

## 3. Pipelining

### 3.1 Pipelined Pythagoras with validity

```tlv
|calc
   ?$valid
      // Pythagoras's Theorem
      @1
         $aa_sq[7:0] = $aa[3:0] ** 2;
         $bb_sq[7:0] = $bb[3:0] ** 2;
      @2
         $cc_sq[8:0] = $aa_sq + $bb_sq;
      @3
         $cc[4:0] = sqrt($cc_sq);
```

![Day 3.10 – Pipelined Pythagoras with ?$valid](img/Day_3.10.png)

The computation is split across stages `@1`, `@2` and `@3`. TL-Verilog inserts the pipeline flip-flops between stages automatically; there is no need to write them by hand. The `?$valid` scope means the calculation only matters when `$valid` is 1, here derived from `$rand_valid` in `@0`.

**Observation:** the diagram shows the three stages side by side with automatically inserted flops (grey squares). In the waveform, `$cc` appears in `@3` two cycles after `$aa_sq`/`$bb_sq` are computed in `@1`. Example: `aa = 0, bb = 3` → `aa_sq = 00`, `bb_sq = 09`, `cc = 3`.

### 3.2 Pythagoras pipeline — 32-bit, square by multiplication

```tlv
`include "sqrt32.v";
...
|calc
   @1
      $aa_sq[31:0] = $aa[3:0] * $aa;
      $bb_sq[31:0] = $bb[3:0] * $bb;
   @2
      $cc_sq[31:0] = $aa_sq + $bb_sq;
   @3
      $cc[31:0] = sqrt($cc_sq);
```

![Day 3.12 – Pythagoras pipeline with sqrt32.v](img/Day_3.12.png)

**Observation:** this version includes the `sqrt32.v` module, widens all signals to 32 bits and squares by multiplication. The diagram shows a clean 3-stage pipeline: `@1` (square) → `@2` (sum) → `@3` (square root).

### 3.3 Total distance accumulator

```tlv
@4
   $total_dis[63:0] =
      *reset ? '0 :
      $valid ? >>1$total_dis + $cc :
               >>1$total_dis;
```

![Day 3.13 – Accumulating total distance in @4](img/Day_3.13.png)

A fourth stage keeps a running total of all valid hypotenuse results. The total is cleared on reset, `$cc` is added only when `$valid` is 1, and otherwise the previous total is held.

**Observation:** the diagram now has stages `@1` to `@5`, with `$total_dis` in `@4` fed back to itself. In the waveform `@4$total_dis` only grows, e.g. `…001d → …0027 → …0035 → …003f → …0077 …`.

### 3.4 Calculator with validity — 2-cycle calculator

```tlv
|calc
   @1
      $reset = *reset;
      $val1[31:0] = >>2$out;
      $val2[31:0] = $rand2[3:0];
      $add[31:0]  = $val1 + $val2;
      $sub[31:0]  = $val1 - $val2;
      $mul[31:0]  = $val1 * $val2;
      $div[31:0]  = $val1 / $val2;
      $valid = $reset ? 0 : (>>1$valid + 1);
   @2
      $out[31:0] = $reset_or_valid ? 0 : ( $op[1] ? ( $op[0] ? ...   // (line continues off-screen)
      $reset_or_valid = $reset || ( ~($valid) );
```

![Day 3.11 – 2-cycle calculator with $valid toggle](img/Day_3.11.png)

The calculation is split over two stages, so a new result is ready only every **two cycles**:
- `$valid` toggles 0 → 1 → 0 … (`>>1$valid + 1` on a 1-bit signal).
- `$val1 = >>2$out` uses the result from two cycles earlier, which matches the 2-stage pipeline.
- `$reset_or_valid` clears `$out` during reset and in the cycles where `$valid` is 0.

**Observation:** the diagram shows `|calc` split into `@1` (operands and arithmetic) and `@2` (output mux). In the waveform `@2$out` holds a result for one cycle and goes to `0000_0000` in the alternate cycles.

### 3.5 Calculator with validity — `$valid_or_reset`

![Day 3.14 – Calculator with $valid and $valid_or_reset](img/Day_3.14.png)

```tlv
@1
   ...
   $sub[31:0] = $val1 - $val2;
   $mul[31:0] = $val1 * $val2;
   $div[31:0] = $val1 / $val2;
@2
   $out[31:0] = $op[1] ? ($op[0] ? $add : $sub) : ( ...   // (line continues off-screen)
```

This is the reworked validity version, closer to the RISC-V coding style. The signals `$valid` and `$valid_or_reset` are computed in `@1`, the arithmetic in `@1`, and the output selection in `@2`.

**Observation:** in the waveform `@1$valid` and `@1$valid_or_reset` toggle each cycle. Values shown greyed out with `*` are cycles where the signal is **invalid**: Makerchip greys out values that are not valid, so the meaningful results are easy to read. The diagram shows the `@1` → `@2` → `@3` flow for `$out`.

---

## Day 3 Summary

- Used the Makerchip IDE to write, simulate and debug TL-Verilog, and learned what the EDITOR, LOG, DIAGRAM and WAVEFORM panes show.
- Built combinational logic: inverter, logic gates, vector adder, 2:1 MUX and a 4-operation calculator, and saw how bit widths change the design.
- Built sequential logic with `>>N$sig` (previous-cycle values): a Fibonacci series and a calculator that reuses its previous result.
- Pipelined a design with `@N` stages; TL-Verilog inserts the stage flip-flops automatically.
- Used **validity** (`?$valid`, `$valid`, `$reset_or_valid`) so that only meaningful cycles produce results, including a running-total accumulator.
- These ideas (pipe stages, `>>N` references, validity) are the base for the RISC-V CPU built on Days 4 and 5.

## Tools Used

- **Makerchip IDE** (`myth.makerchip.com`): browser-based TL-Verilog editor and simulator
- **SandPiper**: TL-Verilog → SystemVerilog compiler
- **Verilator**: SystemVerilog simulator used by Makerchip
- Reference: `stevehoover/RISC-V_MYTH_Workshop` on GitHub
