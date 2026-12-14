# Instruction decoder ROM (128 x 17)

ROM address = `OPCODE * 8 + T` (OPCODE = IR[7:4], T = T-state 0..7). Each word is one control word.

## Control word bit assignment

| bit | signal | meaning |
|---|---|---|
| 0 | PC_OUT | PC drives the bus |
| 1 | PC_IN | load PC from bus (via jump logic) |
| 2 | PC_INC | PC <- PC + 1 |
| 3 | ADDR_IN | MAR loads from bus |
| 4 | RAM_OUT | RAM[MAR] drives the bus |
| 5 | RAM_IN | RAM[MAR] <- bus (write) |
| 6 | IR_IN | IR loads from bus |
| 7 | A_IN | A loads from bus |
| 8 | A_OUT | A drives the bus |
| 9 | B_IN | B loads from bus |
| 10 | ALU_OUT | ALU result drives the bus |
| 11 | ALU_SUB | ALU does A - B |
| 12 | ALU_AND | ALU does A AND B |
| 13 | FLAG_IN | flag register loads C,Z,S |
| 14 | DISP_IN | OUT register loads from bus |
| 15 | T_RESET | T-state counter goes back to T0 on the next edge |
| 16 | HALT | stop the clock |

## Contents (non-zero words)

| addr | opcode | T | hex | active signals |
|---|---|---|---|---|
| 00 | 0 NOP | T0 | 00009 | PC_OUT, ADDR_IN |
| 01 | 0 NOP | T1 | 00054 | PC_INC, RAM_OUT, IR_IN |
| 02 | 0 NOP | T2 | 08000 | T_RESET |
| 08 | 1 LDA | T0 | 00009 | PC_OUT, ADDR_IN |
| 09 | 1 LDA | T1 | 00054 | PC_INC, RAM_OUT, IR_IN |
| 0A | 1 LDA | T2 | 00009 | PC_OUT, ADDR_IN |
| 0B | 1 LDA | T3 | 0001C | PC_INC, ADDR_IN, RAM_OUT |
| 0C | 1 LDA | T4 | 08090 | RAM_OUT, A_IN, T_RESET |
| 10 | 2 LDB | T0 | 00009 | PC_OUT, ADDR_IN |
| 11 | 2 LDB | T1 | 00054 | PC_INC, RAM_OUT, IR_IN |
| 12 | 2 LDB | T2 | 00009 | PC_OUT, ADDR_IN |
| 13 | 2 LDB | T3 | 0001C | PC_INC, ADDR_IN, RAM_OUT |
| 14 | 2 LDB | T4 | 08210 | RAM_OUT, B_IN, T_RESET |
| 18 | 3 STA | T0 | 00009 | PC_OUT, ADDR_IN |
| 19 | 3 STA | T1 | 00054 | PC_INC, RAM_OUT, IR_IN |
| 1A | 3 STA | T2 | 00009 | PC_OUT, ADDR_IN |
| 1B | 3 STA | T3 | 0001C | PC_INC, ADDR_IN, RAM_OUT |
| 1C | 3 STA | T4 | 08120 | RAM_IN, A_OUT, T_RESET |
| 20 | 4 LDI | T0 | 00009 | PC_OUT, ADDR_IN |
| 21 | 4 LDI | T1 | 00054 | PC_INC, RAM_OUT, IR_IN |
| 22 | 4 LDI | T2 | 00009 | PC_OUT, ADDR_IN |
| 23 | 4 LDI | T3 | 08094 | PC_INC, RAM_OUT, A_IN, T_RESET |
| 28 | 5 ADD | T0 | 00009 | PC_OUT, ADDR_IN |
| 29 | 5 ADD | T1 | 00054 | PC_INC, RAM_OUT, IR_IN |
| 2A | 5 ADD | T2 | 0A480 | A_IN, ALU_OUT, FLAG_IN, T_RESET |
| 30 | 6 SUB | T0 | 00009 | PC_OUT, ADDR_IN |
| 31 | 6 SUB | T1 | 00054 | PC_INC, RAM_OUT, IR_IN |
| 32 | 6 SUB | T2 | 0AC80 | A_IN, ALU_OUT, ALU_SUB, FLAG_IN, T_RESET |
| 38 | 7 AND | T0 | 00009 | PC_OUT, ADDR_IN |
| 39 | 7 AND | T1 | 00054 | PC_INC, RAM_OUT, IR_IN |
| 3A | 7 AND | T2 | 0B480 | A_IN, ALU_OUT, ALU_AND, FLAG_IN, T_RESET |
| 40 | 8 JMP | T0 | 00009 | PC_OUT, ADDR_IN |
| 41 | 8 JMP | T1 | 00054 | PC_INC, RAM_OUT, IR_IN |
| 42 | 8 JMP | T2 | 00009 | PC_OUT, ADDR_IN |
| 43 | 8 JMP | T3 | 08012 | PC_IN, RAM_OUT, T_RESET |
| 48 | 9 JZ | T0 | 00009 | PC_OUT, ADDR_IN |
| 49 | 9 JZ | T1 | 00054 | PC_INC, RAM_OUT, IR_IN |
| 4A | 9 JZ | T2 | 00009 | PC_OUT, ADDR_IN |
| 4B | 9 JZ | T3 | 08012 | PC_IN, RAM_OUT, T_RESET |
| 50 | A JC | T0 | 00009 | PC_OUT, ADDR_IN |
| 51 | A JC | T1 | 00054 | PC_INC, RAM_OUT, IR_IN |
| 52 | A JC | T2 | 00009 | PC_OUT, ADDR_IN |
| 53 | A JC | T3 | 08012 | PC_IN, RAM_OUT, T_RESET |
| 58 | B JS | T0 | 00009 | PC_OUT, ADDR_IN |
| 59 | B JS | T1 | 00054 | PC_INC, RAM_OUT, IR_IN |
| 5A | B JS | T2 | 00009 | PC_OUT, ADDR_IN |
| 5B | B JS | T3 | 08012 | PC_IN, RAM_OUT, T_RESET |
| 60 | C OUT | T0 | 00009 | PC_OUT, ADDR_IN |
| 61 | C OUT | T1 | 00054 | PC_INC, RAM_OUT, IR_IN |
| 62 | C OUT | T2 | 0C100 | A_OUT, DISP_IN, T_RESET |
| 68 | D (reserved, acts as NOP) | T0 | 00009 | PC_OUT, ADDR_IN |
| 69 | D (reserved, acts as NOP) | T1 | 00054 | PC_INC, RAM_OUT, IR_IN |
| 6A | D (reserved, acts as NOP) | T2 | 08000 | T_RESET |
| 70 | E (reserved, acts as NOP) | T0 | 00009 | PC_OUT, ADDR_IN |
| 71 | E (reserved, acts as NOP) | T1 | 00054 | PC_INC, RAM_OUT, IR_IN |
| 72 | E (reserved, acts as NOP) | T2 | 08000 | T_RESET |
| 78 | F HALT | T0 | 00009 | PC_OUT, ADDR_IN |
| 79 | F HALT | T1 | 00054 | PC_INC, RAM_OUT, IR_IN |
| 7A | F HALT | T2 | 10000 | HALT |

All other words are 0. Opcodes D and E are reserved and behave as NOP.
