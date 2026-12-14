"""Run every test program on the generated .circ with the real Logisim engine and compare,
cycle by cycle, against the Python reference model."""
import os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bus8 import PROGRAMS, assemble, simulate, hex_image

# Path to the Logisim Evolution 3.9.0 jar and to the folder with the compiled tools/java classes.
# Override with the LOGISIM_JAR and BUS8_JAVA_CLASSES environment variables.
JAR = os.environ.get("LOGISIM_JAR", "logisim-evolution-3.9.0-all.jar")
TOOLS = os.environ.get("BUS8_JAVA_CLASSES", os.path.join(os.path.dirname(os.path.abspath(__file__)), "java"))
ENV = {k: v for k, v in os.environ.items() if k not in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS")}

def run_sim(circ, hexfile, max_cycles=200):
    out = subprocess.run(["java", "-Djava.awt.headless=true", "-cp", f"{JAR}:{TOOLS}", "Sim", circ, str(max_cycles), hexfile],
                         capture_output=True, text=True, env=ENV, timeout=300).stdout
    rows, ram = [], None
    for line in out.splitlines():
        if line.startswith("CYC"):
            rows.append(dict(kv.split("=") for kv in line.split()[2:]))
        elif line.startswith("RAM"):
            ram = [int(x) for x in line.split()[1:]]
        elif line.strip():
            print("   ", line)
    return rows, ram

def main(circ, imgdir):
    allok = True
    for name, p in PROGRAMS.items():
        mem, _ = assemble(p["src"], p["data"])
        hexfile = os.path.join(imgdir, name + ".hex")
        open(hexfile, "w").write(hex_image(mem))
        final, rmem, trace, disp = simulate(mem)
        rows, ram = run_sim(circ, hexfile)
        bad = []
        for i, t in enumerate(trace):
            if i >= len(rows):
                bad.append(f"cycle {i}: Logisim stopped early"); break
            r = rows[i]
            exp = dict(t_T=t["T"], PC=t["PC"], MAR=t["MAR"], IR=t["IR"], A=t["A"], B=t["B"], OUT=t["OUT"],
                       FLAGS=t["C"] | t["Z"] << 1 | t["S"] << 2, t_CW=t["word"], CYCLE_CNT=i)
            exp["BUS"] = "Z" if t["bus"] is None else t["bus"]
            for k, v in exp.items():
                if str(r[k]) != str(v):
                    bad.append(f"cycle {i} {k}: logisim={r[k]} expected={v}")
        last = rows[-1] if rows else {}
        n = len(trace)
        if len(rows) != n + 1:
            bad.append(f"Logisim rows={len(rows)} expected {n + 1} (halt after {n} cycles)")
        if last.get("halt") != "1": bad.append("did not halt")
        if last.get("CYCLE_CNT") != str(final["CYC"]): bad.append(f"CYCLES {last.get('CYCLE_CNT')} != {final['CYC']}")
        if last.get("INSTR_CNT") != str(final["INS"]): bad.append(f"INSTRS {last.get('INSTR_CNT')} != {final['INS']}")
        if ram != rmem: bad.append("final RAM differs")
        shown = []
        for r in rows:
            if r["OUT"] != (shown[-1] if shown else "0") or (not shown and r["OUT"] != "0"):
                shown.append(r["OUT"])
        ok = not bad
        allok &= ok
        print(f"{name}: Logisim cycles={last.get('CYCLE_CNT')} instrs={last.get('INSTR_CNT')} A={last.get('A')} "
              f"FLAGS(SZC)={int(last.get('FLAGS', 0)):03b} OUT={last.get('OUT')} -> {'PASS' if ok else 'FAIL'}")
        for b in bad[:15]: print("    ", b)
    print("ALL PROGRAMS PASS (cycle-exact match with reference model)" if allok else "FAILURES")
    return allok

if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
