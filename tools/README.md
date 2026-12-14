# Tools

These scripts were used to generate and verify `logisim/BUS8_CPU.circ`. You do not need them to open or run the CPU.

| File | Purpose |
|---|---|
| `bus8.py` | Assembler and cycle-accurate Python reference model of BUS-8 |
| `gen.py`, `gen_main.py`, `gen_sub.py`, `circlib.py`, `geom.json` | Generator that writes the `.circ` file |
| `verify.py` | Runs every test program in the real Logisim engine and compares each cycle with the reference model |
| `java/*.java` | Small Java harness (`Sim`, `Inspect`, `Render`) that drives Logisim headlessly |

## Setup

1. Download `logisim-evolution-3.9.0-all.jar` from the Logisim Evolution releases page.
2. Compile the harness against it:
   ```
   javac -cp logisim-evolution-3.9.0-all.jar -d tools/java tools/java/*.java
   ```
3. Point the scripts at the jar (and, if you compiled elsewhere, at the class folder):
   ```
   export LOGISIM_JAR=/path/to/logisim-evolution-3.9.0-all.jar
   export BUS8_JAVA_CLASSES=/path/to/classes   # defaults to tools/java
   ```

## Usage

```
python3 tools/gen.py out/BUS8_CPU.circ        # regenerate the circuit
mkdir -p out
python3 tools/verify.py logisim/BUS8_CPU.circ out   # run the cycle-by-cycle checks (writes .hex images to out/)
```
