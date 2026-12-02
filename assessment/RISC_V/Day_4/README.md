# Day 4 — Building a Single-Cycle RISC-V CPU Core in TL-Verilog

Day 4 uses the TL-Verilog skills from Day 3 to build a basic **RV32I RISC-V CPU** in Makerchip, step by step. The CPU runs a small test program that adds the numbers 1 to 9, the same calculation done in C and assembly on [Day 2](../Day_2/README.md). The labs follow the microarchitecture blocks in order:

```
PC → Instruction Fetch (IMem) → Decode → Register File Read → ALU → Register File Write
                                                         └──→ Branch logic → next PC
```

The starter code comes from the `stevehoover/RISC-V_MYTH_Workshop` repository and provides the instruction memory (`M4_IMEM`), the register-file macro (`/xreg[31:0]`) and the test program written with `m4_asm(...)`.

> As on Day 3, the red **LOG** tab shows warnings for signals that are not used yet while the CPU is still being built. These go away once the whole design is in place; see the final result in section 11.

---

## 1. Program Counter (PC) and Instruction Fetch

```tlv
|cpu
   @0
      $reset = *reset;
      $pc[31:0] = >>1$reset ? 0 : (>>1$pc + 32'd4);

      $imem_rd_en = ~$reset;
      $imem_rd_addr[M4_IMEM_INDEX_CNT-1:0] = $pc[M4_IMEM_INDEX_CNT+1:2];

   @1
      $instr[31:0] = $imem_rd_data[31:0];
```

![Day 4.1 – PC and instruction fetch](img/Screenshot%202026-12-01%20110033.png)

- **PC:** reset to 0, then incremented by 4 every cycle, because each RISC-V instruction is 4 bytes.
- **Instruction memory read:** the memory is word-addressed, so `$pc[…:2]` (the PC with the 2 low bits dropped) is used as the read address. Reads are disabled during reset.
- **Fetch:** the 32-bit instruction read from memory becomes `$instr` in stage `@1`.

**Observation:** the waveform shows `$pc` stepping `0000_0004 → 0000_0008 …` while `$imem_rd_addr` steps `1, 2, …`, and `$instr` follows `$imem_rd_data` (e.g. `48c2_e0e5`). The diagram shows `$pc → $imem_rd_addr` in `@0` and `$imem_rd_data → $instr` in `@1`.

---

## 2. Decode — Instruction Type

RISC-V instructions are grouped by format (I, R, S, B, J, U). The format is set by opcode bits `instr[6:2]` (bits `[1:0]` are always `11` for 32-bit instructions).

```tlv
$is_i_instr = ($instr[6:2] ==? 5'b0000x) || ($instr[6:2] ==? 5'b001x0) || ($instr[6:2] ==? 5'b11001) || ...
$is_r_instr = ($instr[6:2] ==? 5'b01011) || ($instr[6:2] ==? 5'b011x0) || ($instr[6:2] ==? 5'b10100);
$is_s_instr = ($instr[6:2] ==? 5'b0100x);
$is_b_instr = ($instr[6:2] ==? 5'b11000);
$is_j_instr = ($instr[6:2] ==? 5'b11011);
$is_u_instr = ($instr[6:2] ==? 5'b0x101);
```

![Day 4.2 – Instruction type decode](img/Screenshot%202026-12-01%20113824.png)

`==?` is a **wildcard compare**: an `x` bit in the pattern matches both 0 and 1, so several opcodes can be matched with one pattern.

**Observation:** `$imem_rd_addr` counts `0 … 7` and then wraps, as the program loops. The program runs from the start of instruction memory.

---

## 3. Decode — Immediate Value

```tlv
$imm[31:0] = $is_i_instr ? { {21{$instr[31]}}, $instr[30:20] } :
             $is_s_instr ? { {21{$instr[31]}}, $instr[30:25], $instr[11:7] } :
             $is_b_instr ? { {20{$instr[31]}}, $instr[7], $instr[30:25], $instr[11:8], 1'b0 } :
             $is_u_instr ? { $instr[31:12], 12'b0 } :
             $is_j_instr ? { {12{$instr[31]}}, $instr[19:12], $instr[20], $instr[30:21], 1'b0 } :
                           32'b0;  // R-type has no immediate
```

![Day 4.3 – Immediate decode](img/Screenshot%202026-12-01%20115007.png)

Each format stores its immediate in different instruction bits. The bits are put back together and **sign-extended** by repeating `instr[31]`. B- and J-type immediates always have bit 0 = 0, because branch targets are aligned to 2 bytes.

**Observation:** `$imm` changes with each instruction type, e.g. `0000_02a1`, `ffff_f8ba` (a negative, sign-extended value) and `7358_1000` (a U-type value with the low 12 bits zero). `$is_i_instr` and `$is_b_instr` go high for the matching instructions.

---

## 4. Decode — Instruction Fields

```tlv
$funct7[6:0] = $instr[31:25];
$rs2[4:0]    = $instr[24:20];
$rs1[4:0]    = $instr[19:15];
$funct3[2:0] = $instr[14:12];
$rd[4:0]     = $instr[11:7];
$opcode[6:0] = $instr[6:0];
```

![Day 4.4 – Instruction field extraction](img/Screenshot%202026-12-01%20115847.png)

These are the fixed bit positions of the RV32I fields: source registers `rs1`/`rs2`, destination register `rd`, and the function codes `funct3`/`funct7`, which tell instructions with the same opcode apart.

**Observation:** the waveform shows `$funct3` and `$funct7` changing every cycle as each new instruction is fetched.

---

## 5. Decode — Field Validity

Not every format has every field. For example, an I-type instruction has no `rs2` or `funct7`. Each field is given a validity signal and wrapped in a `?$…_valid` scope:

```tlv
$funct7_valid = $is_r_instr;
?$funct7_valid
   $funct7[6:0] = $instr[31:25];
$rs2_valid = $is_r_instr || $is_s_instr || $is_b_instr;
?$rs2_valid
   $rs2[4:0] = $instr[24:20];
$rs1_valid = $is_r_instr || $is_i_instr || $is_s_instr || ...
?$rs1_valid
   $rs1[4:0] = $instr[19:15];
$funct3_valid = $is_r_instr || $is_i_instr || $is_s_instr || ...
?$funct3_valid
   $funct3[2:0] = $instr[14:12];
$rd_valid = $is_r_instr || $is_i_instr || $is_u_instr || ...
?$rd_valid
   $rd[4:0] = $instr[11:7];
$opcode[6:0] = $instr[6:0];
```

![Day 4.5 – Field validity decode](img/Screenshot%202026-12-01%20115955.png)

**Observation:** the diagram in `@1` now shows the `$is_*_instr` signals driving `$funct7_valid`, `$rs2_valid`, `$rs1_valid`, `$funct3_valid` and `$rd_valid`, which in turn gate the matching fields. In the waveform, invalid fields are greyed out, as with validity on Day 3.

---

## 6. Decode — Individual Instructions

`funct7[5]`, `funct3` and `opcode` are joined into an 11-bit vector and compared against each instruction needed for the test program:

```tlv
$dec_bits[10:0] = {$funct7[5], $funct3, $opcode};
$is_beq  = $dec_bits ==? 11'bx_000_1100011;
$is_bne  = $dec_bits ==? 11'bx_001_1100011;
$is_blt  = $dec_bits ==? 11'bx_100_1100011;
$is_bge  = $dec_bits ==? 11'bx_101_1100011;
$is_bltu = $dec_bits ==? 11'bx_110_1100011;
$is_bgeu = $dec_bits ==? 11'bx_111_1100011;
$is_addi = $dec_bits ==? 11'bx_000_0010011;
$is_add  = $dec_bits ==? 11'b0_000_0110011;
```

![Day 4.6 – Instruction decode with dec_bits](img/Screenshot%202026-12-01%20122807.png)

- All branches share opcode `1100011`; `funct3` tells them apart.
- `funct7[5]` is a don't-care (`x`) for branches and `addi`, because they have no `funct7`. For `add` it must be `0`, which separates `add` from `sub`.

**Observation:** the diagram now shows `$dec_bits` feeding a column of `$is_beq … $is_add` decode outputs.

---

## 7. Register File Read

```tlv
$rf_rd_en1         = $rs1_valid;
$rf_rd_index1[4:0] = $rs1;
$rf_rd_en2         = $rs2_valid;
$rf_rd_index2[4:0] = $rs2;
$rf_wr_en          = $rd_valid;
$rf_wr_index[4:0]  = $rd;
$src1_value[31:0]  = $rf_rd_data1;
$src2_value[31:0]  = $rf_rd_data2;
```

![Day 4.7 – Register file read](img/Screenshot%202026-12-01%20134229.png)

The register file has **two read ports** and **one write port**. The read ports are enabled only when the instruction actually uses `rs1`/`rs2`. The read data becomes the ALU operands `$src1_value` and `$src2_value`.

**Observation:** a new `/xreg[31:0]` block, holding the 32 general-purpose registers `x0`–`x31`, appears in the diagram. It has its own `@1` (write) and `@2` stages.

---

## 8. ALU

```tlv
$result[31:0] = $is_addi ? $src1_value + $imm :
                $is_add  ? $src1_value + $src2_value :
                ...
```

![Day 4.8 – ALU](img/Screenshot%202026-12-01%20135120.png)

For this test program the ALU only needs `addi` (register + immediate) and `add` (register + register). Other instructions are added on Day 5.

**Observation:** the diagram shows `$src1_value`, `$src2_value` and `$imm` going into `$result`.

---

## 9. Register File Write and Branch Condition

```tlv
$rf_wr_en = ($rd == 5'b0) ? 1'b0 : $rd_valid;
$rf_wr_index[4:0] = $rd;
...
$rf_wr_data[31:0] = $result;

$taken_br = $is_beq  ? ($src1_value == $src2_value) :
            $is_bne  ? ($src1_value != $src2_value) :
            $is_blt  ? (($src1_value <  $src2_value) ^ ...) :
            $is_bge  ? (($src1_value >= $src2_value) ^ ...) :
            $is_bltu ? ($src1_value <  $src2_value) :
            $is_bgeu ? ($src1_value >= $src2_value) :
                       1'b0;
```

![Day 4.9 – Register write and branch condition](img/Screenshot%202026-12-01%20151158.png)

- **Register write:** the ALU result is written back to register `rd`. Writes to **`x0` are blocked** (`$rd == 0` → write disabled), because `x0` must always read as zero in RISC-V.
- **Branch condition:** `$taken_br` is 1 when the branch condition is true. `blt`/`bge` are signed comparisons: the extra `^ (…)` term (cut off in the screenshot) flips the result when the two operands have different sign bits. `bltu`/`bgeu` are plain unsigned comparisons.

---

## 10. Branch Target

```tlv
$br_tgt_pc[31:0] = $pc + $imm;
```

![Day 4.10 – Branch target PC](img/Day_4.png)

A taken branch jumps to `PC + imm`, the B-type offset decoded in section 3. The branch target (`$br_tgt_pc`) and condition (`$taken_br`) then go to the PC logic in `@0`, so the next PC is either `$pc + 4` or `$br_tgt_pc`. This closes the loop: the CPU can now run the loop in the test program.

**Observation:** the full diagram shows `$taken_br`, `$br_tgt_pc` and `$result` in `@1`, with the `/xreg[31:0]` register file and the `@0` PC/fetch logic.

---

## 11. Result — Simulation PASSED

![Day 4.11 – Simulation passed, r10 = 45](img/Day4_result.png)

The LOG ends with:

```text
Simulating and tracing...
Simulation PASSED!!!
```

and the status bar shows **`TLV Exit Code: 0`**: the design compiled without errors and met the test's pass condition.

The **VIZ** tab shows the register file contents after the program finishes. Register **`r10 = 45`**, which is 1 + 2 + … + 9 = **45**, the same sum produced by the C/assembly program on Day 2. The program has run correctly on the TL-Verilog CPU built in this lab.

---

## Day 4 Summary

- Built a single-cycle RISC-V (RV32I subset) CPU in TL-Verilog, one block at a time:
  PC → instruction fetch → type decode → immediate decode → field decode and validity → instruction decode → register file read → ALU → register file write → branch condition and target.
- Used `==?` wildcard compares for compact opcode decoding.
- Reconstructed and sign-extended the immediates for each instruction format.
- Kept `x0` hard-wired to zero by blocking writes when `rd == 0`.
- Ran the sum-1-to-9 test program: **Simulation PASSED**, with `r10 = 45`.

## Tools Used

- **Makerchip IDE** (`myth.makerchip.com`) with SandPiper and Verilator
- **RISC-V MYTH Workshop** starter code (`stevehoover/RISC-V_MYTH_Workshop`): `M4_IMEM`, `/xreg` register file macro, `m4_asm` test program
- **VIZ** pane for register-file visualisation
