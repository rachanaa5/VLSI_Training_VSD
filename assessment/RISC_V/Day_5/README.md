# Day 5 — Pipelining the RISC-V CPU, Hazards, Loads/Stores and Jumps

Day 5 takes the single-cycle CPU from [Day 4](../Day_4/README.md) and turns it into a **pipelined RISC-V core**. It deals with the hazards that pipelining creates, adds the rest of the RV32I instructions, adds **load/store** support with a small data memory, and adds the **jump** instructions `jal` and `jalr`.

![Day 5 – Pipelined RISC-V CPU in Makerchip](Day_5.png)

---

## 1. Why pipeline?

In the single-cycle CPU, every instruction goes through fetch, decode, register read, execute and write-back in one clock cycle, so the clock period must cover the whole path. Splitting the work across stages (`@0`, `@1`, `@2`, `@3`, …) shortens the logic per stage and allows a faster clock. In TL-Verilog this mostly means moving logic to a different `@N` stage; the pipeline flip-flops are inserted automatically.

Pipelining causes **hazards**, which the core must handle:

| Hazard | Cause | How it is handled |
|---|---|---|
| **Control (branch) hazard** | The branch result is known only in a later stage, but the next instructions have already been fetched | Mark the following instructions invalid (`$valid`) and redirect the PC to the branch target 3 cycles later |
| **Read-after-write (data) hazard** | An instruction reads a register that the previous instruction has not written yet | Register **bypass/forwarding**: use the previous instruction's `$result` instead of the stale register-file value |
| **Load hazard** | Load data comes from memory a few stages later | Invalidate the following instructions and re-insert the loaded value into the pipeline |

---

## 2. Next-PC logic in the pipelined core

The code in the screenshot is the final **PC mux** in stage `@0`:

```tlv
|cpu
   @0
      $reset = *reset;
      $pc[31:0] = >>1$reset ? 32'd0 :
                  >>3$valid_taken_br ? >>3$br_tgt_pc :
                  >>3$valid_load ? >>3$inc_pc :
                  >>3$valid_jump && >>3$is_jal  ? >>3$br_tgt_pc :
                  >>3$valid_jump && >>3$is_jalr ? >>3$jalr_tgt_pc :
                  >>1$inc_pc;
      $imem_rd_en = !$reset;
      $imem_rd_addr[M4_IMEM_INDEX_CNT - 1:0] = $pc[M4_IMEM_INDEX_CNT ...];
   @1
      $inc_pc[31:0] = $pc + 32'd4;
      $instr[31:0] = $imem_rd_data[31:0];
      $is_i_instr = ($instr[6:2] ==? 5'b0000x) || ...
      $is_r_instr = ($instr[6:2] ==? 5'b01011) || ...
      $is_s_instr = ($instr[6:2] ==? 5'b0100x);
      $is_b_instr = ($instr[6:2] ==? 5'b11000);
```

How each line works:

- **`>>1$reset ? 32'd0`**: start from address 0 after reset.
- **`>>3$valid_taken_br ? >>3$br_tgt_pc`**: a branch is resolved **3 cycles** after it is fetched, so the PC looks 3 cycles back (`>>3`). If that branch was valid and taken, fetch continues at the branch target.
- **`>>3$valid_load ? >>3$inc_pc`**: after a load, the instructions fetched during the load are dropped and fetch restarts at the instruction after the load, once the loaded data is available.
- **`>>3$valid_jump && >>3$is_jal ? >>3$br_tgt_pc`**: `jal` jumps to `PC + imm`, using the same adder as branches.
- **`>>3$valid_jump && >>3$is_jalr ? >>3$jalr_tgt_pc`**: `jalr` jumps to `rs1 + imm`, a register-relative target.
- **`>>1$inc_pc`**: the normal case, the next sequential instruction (`PC + 4`, now computed in `@1` as `$inc_pc`).

The `valid_*` signals do the hazard handling. An instruction fetched in the shadow of a taken branch, load or jump is marked **invalid**, so it does not write the register file or memory, and the PC is redirected to the correct address.

---

## 3. Load / Store and the test program

```tlv
// Optional:
m4_asm(SW, r0, r10, 10000)     // Store final sum in memory
m4_asm(LW, r15, r0, 10000)     // Load sum back from memory
m4_define_hier(['M4_IMEM'], M4_NUM_INSTRS)
```

The test program is the **sum of 1 to 9** used on Day 2 and Day 4. Two instructions are added at the end to test memory access:

- **`SW r10, …(r0)`** stores the final sum in `r10` into data memory at the address given by `r0 + offset`.
- **`LW r15, …(r0)`** loads the same memory location back into `r15`.

If the store/load path works, `r15` ends up with the same value as `r10`. Supporting these needs:
- **Address calculation:** for both `LW` and `SW`, the memory address is `rs1 + imm`, computed by the ALU.
- **Data memory (DMem):** a small memory read for loads and written with `rs2` for stores.
- **Load write-back:** the loaded data is written to `rd` a couple of cycles later. That is why `$valid_load` invalidates the following instructions and the PC mux re-fetches from `>>3$inc_pc`.

`m4_define_hier(['M4_IMEM'], M4_NUM_INSTRS)` sizes the instruction memory to the number of instructions in the program.

---

## 4. Completing the RV32I instruction set

Besides branches, `addi` and `add` from Day 4, the decode and ALU are extended to the rest of the RV32I base integer instructions:

| Group | Instructions |
|---|---|
| Arithmetic / logic (R) | `add`, `sub`, `and`, `or`, `xor`, `sll`, `srl`, `sra`, `slt`, `sltu` |
| Immediate (I) | `addi`, `andi`, `ori`, `xori`, `slli`, `srli`, `srai`, `slti`, `sltiu` |
| Upper immediate (U) | `lui`, `auipc` |
| Branch (B) | `beq`, `bne`, `blt`, `bge`, `bltu`, `bgeu` |
| Jump (J/I) | `jal`, `jalr` |
| Memory (I/S) | `load` (treated as `lw`), `store` (treated as `sw`) |

Each instruction gets an `$is_<instr>` decode signal built from `$dec_bits`, as on Day 4, and a matching term in the `$result` mux.

---

## 5. Diagram

The DIAGRAM pane on the right of the screenshot shows the full pipelined core. Compared with Day 4, the logic is now spread over **several pipeline stages** (separate green stage blocks inside `|cpu`). There are two new hierarchy blocks:

- **`/imem[9:0]`**: instruction memory
- **`/xreg[31:0]`**: the 32-entry register file

with many more connections between stages for bypass and redirect paths.

---

## Day 5 Summary

- Turned the single-cycle CPU into a **pipelined** RISC-V core by spreading logic over `@N` stages.
- Handled **control hazards** with valid signals and a 3-cycle redirect of the PC (`>>3$valid_taken_br`).
- Handled **read-after-write hazards** with register bypass/forwarding.
- Added **load/store** with a data memory and tested it by storing the sum (`SW`) and reading it back (`LW`).
- Added **jumps** (`jal`, `jalr`) and the rest of the RV32I instructions.
- Completed the RISC-V MYTH workshop flow: from C and assembly on Days 1–2, through TL-Verilog basics on Day 3, to a working pipelined RISC-V CPU on Days 4–5.

## Tools Used

- **Makerchip IDE** (`myth.makerchip.com`) with SandPiper and Verilator
- **RISC-V MYTH Workshop** starter code and macros (`m4_asm`, `m4_define_hier`, `M4_IMEM`, `/xreg`)
