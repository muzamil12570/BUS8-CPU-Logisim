import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from circlib import *
from gen_sub import *
from gen_main import main
# Path to the Logisim Evolution 3.9.0 jar and to the folder with the compiled tools/java classes.
# Override with the LOGISIM_JAR and BUS8_JAVA_CLASSES environment variables.
JAR = os.environ.get("LOGISIM_JAR", "logisim-evolution-3.9.0-all.jar")
TOOLS = os.environ.get("BUS8_JAVA_CLASSES", os.path.join(os.path.dirname(os.path.abspath(__file__)), "java"))

def build(program="prog1_add"):
    return [main(program), alu(), control_unit(), tstate(), control_rom(), jump_logic(), clock_control()]

def generate(path, program="prog1_add"):
    for _ in range(5):
        sheets = build(program)
        if not measure(sheets, JAR, TOOLS):
            break
    open(path, "w").write(project_xml(build(program), "main"))

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join("out", "BUS8_CPU.circ")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    generate(out, sys.argv[2] if len(sys.argv) > 2 else "prog1_add")
    print("wrote", out)
