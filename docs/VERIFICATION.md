# Verification

All checks below were run with the real **Logisim Evolution 3.9.0** engine (`logisim-evolution-3.9.0-all.jar`)
on the delivered `logisim/BUS8_CPU.circ`. Logs are in `verification/`.

| # | Check | How | Result |
|---|---|---|---|
| 1 | File loads without errors | Logisim loader, all 7 circuits | OK |
| 2 | Connections | Every component pin checked for a wire / tunnel / component on it (`connection_check_log.txt`) | No unconnected **inputs**. The only open pins are unused outputs (carry-out of PC and the two measurement counters, comparator `>`/`<`, flip-flop `Q'`), plus the two free ends of the bus wire |
| 3 | ALU unit test | Logisim test vector (`-w ALU`), 1,230 vectors incl. 255+1, 0-1, 200+100, 44-100, 128+0, AND, random values | 1,230 passed, 0 failed |
| 4 | Jump logic unit test | Logisim test vector (`-w JumpLogic`), all 96 legal input combinations | 96 passed, 0 failed |
| 5 | Full CPU, cycle by cycle | Java harness (`tools/java/Sim.java`) loads each program image, clocks the circuit and compares T-state, PC, MAR, IR, A, B, OUT, FLAGS, bus value and the 17-bit control word against the Python reference model (`tools/bus8.py`) at **every** clock cycle, then compares the whole RAM after HALT | All 3 programs: exact match on every cycle (`cycle_by_cycle_check_log.txt`) |
| 6 | Official CLI run | `logisim --tty table,halt --load programs/progN.hex` (`tty_prog*.txt`) | Program 1: DISPLAY 42, CYCLES 24, INSTRS 6. Program 2: DISPLAY 5,4,3,2,1, CYCLES 78, INSTRS 22. Program 3: DISPLAY 200, CYCLES 29, INSTRS 8 |
| 7 | Bus conflicts | The reference model asserts if two drivers are enabled in one state; in Logisim the bus never shows an error (E) value in any cycle of the three programs | None |
| 8 | Oscillation / timing | Logisim reports no oscillation in any run; all clocked parts share one clock net | OK |

The cycle counts match the proposal exactly (24, 78 and 29 cycles).

## What was not verified
* The circuit was tested in Logisim Evolution **3.9.0** only. Older versions (2.x, original Logisim) cannot
  open Evolution files; newer 3.x versions should, but were not tried.
* The GUI itself (clicking STEP / RESET, auto-tick) was not driven by a person here; the same circuit was
  clocked through Logisim's simulation engine instead. Pictures in `docs/images` were rendered by Logisim's own
  drawing code.
* Instructions not used by the three programs (NOP, AND, JS not-taken paths etc.) are covered by the ROM table
  and the ALU / jump-logic unit tests, but there is no separate whole-CPU program for each of them.

## Re-running the checks
`tools/gen.py` regenerates the .circ, `tools/verify.py <circ> <dir>` runs check 5
(needs Java and the Logisim jar; paths are set at the top of the scripts).
