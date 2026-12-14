# BUS-8 design notes (for the viva)

## 1. Data path
* One 8-bit bus. Devices that **drive** the bus do it through a *Controlled Buffer* (tri-state):
  PC (`PC_OUT`), RAM (`RAM_OUT`), A (`A_OUT`) and the ALU (`ALU_OUT`). When a buffer's control is 0 its output
  is floating, so only the enabled device decides the bus value.
* Devices that **load** from the bus are registers with an enable input: MAR (`ADDR_IN`), IR (`IR_IN`),
  A (`A_IN`), B (`B_IN`), OUT (`DISP_IN`), PC (load) and the RAM write port (`RAM_IN`). They load on the rising
  edge of the CPU clock.
* The ALU takes A and B directly (not through the bus) and puts its result on the bus with `ALU_OUT`,
  so no temporary register is needed. It also produces C, Z and S, which go into the FLAGS register when
  `FLAG_IN` is 1.
* MAR drives the RAM address. The RAM is 256 x 8, with separate data-in / data-out and asynchronous read,
  so `M[MAR]` is available in the same cycle.

## 2. Instruction format and ISA
Byte 1 = opcode in bits [7:4] (bits [3:0] = 0). Byte 2 (8 instructions) = address or immediate.

| Op | Mnemonic | Operation | Cycles |
|---|---|---|---|
| 0 | NOP | nothing | 3 |
| 1 | LDA addr | A <- M[addr] | 5 |
| 2 | LDB addr | B <- M[addr] | 5 |
| 3 | STA addr | M[addr] <- A | 5 |
| 4 | LDI imm | A <- imm | 4 |
| 5 | ADD | A <- A + B, sets C Z S | 3 |
| 6 | SUB | A <- A - B, sets C Z S (C = borrow, i.e. 1 when A < B unsigned) | 3 |
| 7 | AND | A <- A AND B, sets Z S, clears C | 3 |
| 8 | JMP addr | PC <- addr | 4 |
| 9 | JZ addr | if Z, PC <- addr | 4 |
| A | JC addr | if C, PC <- addr | 4 |
| B | JS addr | if S, PC <- addr | 4 |
| C | OUT | OUT <- A (display) | 3 |
| F | HALT | stop the clock | 3 |

D and E are reserved (they behave like NOP).

## 3. Register transfers (microcode)
Every instruction: **T0** `PC_OUT, ADDR_IN` (MAR <- PC); **T1** `RAM_OUT, IR_IN, PC_INC` (IR <- M[MAR], PC++).

| Instr | T2 | T3 | T4 |
|---|---|---|---|
| LDA / LDB | PC_OUT, ADDR_IN | RAM_OUT, ADDR_IN, PC_INC | RAM_OUT, A_IN / B_IN, T_RESET |
| STA | PC_OUT, ADDR_IN | RAM_OUT, ADDR_IN, PC_INC | A_OUT, RAM_IN, T_RESET |
| LDI | PC_OUT, ADDR_IN | RAM_OUT, A_IN, PC_INC, T_RESET | |
| ADD / SUB / AND | ALU_OUT, A_IN, FLAG_IN (+ALU_SUB / ALU_AND), T_RESET | | |
| JMP / JZ / JC / JS | PC_OUT, ADDR_IN | RAM_OUT, PC_IN, T_RESET | |
| OUT | A_OUT, DISP_IN, T_RESET | | |
| NOP | T_RESET | | |
| HALT | HALT | | |

The whole table is in `rom/ROM_CONTENTS.md`.

## 4. Control unit (circuit `ControlUnit`)
* **TStateCounter**: 3-bit counter. `T_RESET` makes it load 0 on the next clock edge (synchronous, so the
  last state of an instruction still completes). `HALT` stops it counting. A 3-to-8 decoder gives T0..T7
  (shown as the one-hot `TSTATE` probe).
* **InstructionDecoderROM**: 128 x 17 ROM. Address = `{IR[7:4], T}` = opcode x 8 + T. Data = 17 control
  signals (bit 0 = PC_OUT ... bit 16 = HALT). A splitter breaks the word into individual wires.
  Choosing opcode + T (7 bits, 2,176 ROM bits) instead of opcode + T + flags (10 bits, 17,408 ROM bits) is the
  trade-off from the proposal; the flags are handled by the jump logic instead.
* **JumpLogic**: the ROM asks for `PC_IN` in T3 of every jump. `COND = IR[5:4]` selects the condition with a
  4-input multiplexer: 00 = always (JMP, opcode 8), 01 = Z (JZ, 9), 10 = C (JC, A), 11 = S (JS, B).
  * `PC_LOAD = PC_IN AND TAKEN` (jump),
  * `PC_COUNT = PC_INC OR (PC_IN AND NOT TAKEN)` (not taken: skip the operand byte, PC <- PC + 1).
  So a conditional jump always takes 4 cycles, taken or not.

## 5. Clock section (`ClockControl`)
`CPU_CLK = ((OSC AND RUN) OR STEP) AND NOT HALTED`. HALT (T2 of the HALT instruction) sets the `HALT_FF`
flip-flop on the next edge, which blocks the clock. RESET clears PC, all registers, the T-state counter, the
HALTED flip-flop and both measurement counters (not the RAM).

## 6. Timing rule (why it works)
* All registers, the counters, the RAM write port and the HALTED flip-flop use the **same** `CLK` net
  (no extra gates in front of any clock input), so they all sample their inputs at the same rising edge.
* Control signals come from the ROM, whose address depends only on IR and T (both registers), so the control
  word is stable for the whole cycle and changes only after an edge.
* Exactly one bus driver per state: checked for every state of every instruction in the reference model
  (it asserts on a bus conflict) and in Logisim (the bus never shows an error value during the tests).
* T_RESET is synchronous (counter *load* input, not *clear*), so the final micro-step is not cut short.

## 7. Measured CPI
Program 1: 24 / 6 = 4.00, program 2: 78 / 22 = 3.55, program 3: 29 / 8 = 3.63. The proposal's estimate for
its instruction mix was 3.90. Two cycles of every instruction are fetch (T0, T1), so fetch is 50% (prog 1),
56% (prog 2) and 55% (prog 3) of all cycles: this is the cost of the shared bus.

## 8. Stretch goal
The OUT value is shown on two hex digits and on three probes: unsigned decimal, signed decimal and hex.

## 9. Likely viva questions
* *Why controlled buffers?* Several devices share one wire set; tri-state buffers let exactly one drive it.
* *Why is LDA 5 cycles and not 4?* Two fetch states, then T2 to point MAR at the operand, T3 to read the
  address byte into MAR, T4 to read the data.
* *What happens to a not-taken JZ?* The jump logic changes PC_IN into PC_INC, so PC skips the operand byte.
* *What does the ROM address 0x4B hold?* 0x4B = opcode 9 (JZ), T3: RAM_OUT, PC_IN, T_RESET (hex 0x08012).
* *Carry after SUB?* It is the borrow: 44 - 100 gives C = 1, S = 1, result 200 (0xC8).
