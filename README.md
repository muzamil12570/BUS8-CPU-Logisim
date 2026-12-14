# BUS8-CPU-Logisim

**BUS-8: an 8-bit CPU with a shared bus architecture, built in Logisim Evolution.**

Complete Logisim Evolution implementation of the BUS-8 processor from the project proposal:
one shared 8-bit bus, PC, MAR, IR, A, B, OUT, a 3-bit flag register (C, Z, S), a 256 x 8 RAM,
an ALU (ADD, SUB, AND), a control unit made of a T-state counter, a 128 x 17 instruction decoder ROM and
jump logic, a clock section (run / stop, single step, reset, halt), cycle and instruction counters,
and all 14 instructions. The three test programs from the proposal run correctly.

## Folder layout

| Path | What it is |
|---|---|
| `logisim/BUS8_CPU.circ` | **The Logisim project.** Circuits: `main`, `ALU`, `ControlUnit`, `TStateCounter`, `InstructionDecoderROM`, `JumpLogic`, `ClockControl` |
| `programs/*.hex` | RAM images of the three test programs (Logisim "v3.0 hex words addressed" format) |
| `programs/*.asm` | Assembly listing with machine code and expected results |
| `programs/*_trace.txt` | Expected register / bus / control-signal values for every clock cycle (use them while single-stepping) |
| `rom/ROM_CONTENTS.md`, `rom/control_rom.hex` | Control ROM table (already built into the .circ) |
| `docs/DESIGN.md` | Design explanation and viva notes |
| `docs/architecture.png` / `.svg` | Architecture diagram |
| `docs/images/circuit_*.png` | Pictures of every circuit, rendered by Logisim |
| `docs/VERIFICATION.md` | What was tested and the results |
| `verification/` | Test logs and test vectors |
| `tools/` | Python reference model, the .circ generator and the Java test harness used for verification (see `tools/README.md`) |

## How to run a test program

1. Install **Logisim Evolution 3.9.0** (built and tested with this version) and open `logisim/BUS8_CPU.circ`.
2. Right-click the RAM (`RAM256`) in `main`, choose **Load Image...**, and pick `programs/prog1_add.hex`
   (or `prog2_countdown.hex`, `prog3_flags.hex`).
   Logisim Evolution does not store RAM contents inside a .circ file, so the program is loaded from the image.
   The RAM is set to *non-volatile*, so the program stays there when you reset the simulation.
3. Press the **RESET** button (hand/poke tool) to clear PC, registers, T-state and the HALTED flip-flop.
4. Run:
   * **Free run:** keep `RUN = 1` and turn on *Simulate > Auto-Tick Enabled*.
   * **Single step:** set `RUN = 0` and click the **STEP** button once per clock cycle
     (or keep `RUN = 1` and use *Simulate > Tick Full Cycle*).
5. Watch the bus probe, the T-state probe, the control word, the registers and the flags. The machine stops by
   itself at HALT (the red HALTED LED turns on). `CYCLES` and `INSTRS` give the measured CPI.

Expected results (all confirmed in Logisim):

| Program | Display | Cycles | Instructions | CPI | Final state |
|---|---|---|---|---|---|
| 1: 25 + 17 | 42 (0x2A) | 24 | 6 | 4.00 | A = 42, M[0x82] = 42 |
| 2: countdown | 5, 4, 3, 2, 1 | 78 | 22 | 3.55 | A = 0, Z = 1 |
| 3: C and S flags | 200 (0xC8) | 29 | 8 | 3.63 | A = 200, C = 1, S = 1 |

## Command-line check (no GUI)

Download `logisim-evolution-3.9.0-all.jar` from the Logisim Evolution releases page, then:

`java -jar logisim-evolution-3.9.0-all.jar logisim/BUS8_CPU.circ --tty table,halt --load programs/prog2_countdown.hex`

This prints the `DISPLAY`, `CYCLES` and `INSTRS` output pins until the `halt` pin goes to 1.

## More

* Design and viva notes: [`docs/DESIGN.md`](docs/DESIGN.md)
* Verification results: [`docs/VERIFICATION.md`](docs/VERIFICATION.md)
* Control ROM table: [`rom/ROM_CONTENTS.md`](rom/ROM_CONTENTS.md)

![Architecture](docs/architecture.png)
