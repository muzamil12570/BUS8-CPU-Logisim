"""Subcircuits of BUS-8."""
from circlib import Sheet
from bus8 import SIGNALS, rom_contents

APP = "logisim_evolution"

def title(s, txt, sub=None):
    s.text((380, 30), txt, 18, True)
    if sub:
        s.text((380, 52), sub, 12)

def alu():
    s = Sheet("ALU", APP)
    title(s, "ALU: ADD / SUB / AND with Carry, Zero, Sign flags",
          "OP = {AND,SUB}: 00 = A+B, 01 = A-B, 10 = A AND B.  C = carry (ADD) or borrow (SUB), 0 for AND")
    s.pin_in((60, 100), "A", 8); s.pin_in((60, 160), "B", 8)
    s.pin_in((60, 220), "SUB"); s.pin_in((60, 280), "AND")
    s.pin_out((900, 100), "RESULT", 8); s.pin_out((900, 160), "C")
    s.pin_out((900, 220), "Z"); s.pin_out((900, 280), "S")
    # adder
    ad = s.add("arith", "Adder", (300, 130), width=8)
    s.tun(ad.p(0), "w", "A", 8); s.tun(ad.p(1), "w", "B", 8); s.const(ad.p(3), "n", 0)
    s.tun(ad.p(2), "e", "SUM", 8); s.tun(ad.p(4), "s", "CADD")
    s.text((350, 95), "A + B", 12)
    # subtractor
    sb = s.add("arith", "Subtractor", (300, 250), width=8)
    s.tun(sb.p(0), "w", "A", 8); s.tun(sb.p(1), "w", "B", 8); s.const(sb.p(3), "n", 0)
    s.tun(sb.p(2), "e", "DIFF", 8); s.tun(sb.p(4), "s", "BORROW")
    s.text((350, 215), "A - B", 12)
    # and
    g = s.add("gates", "AND Gate", (300, 370), width=8, size=30)
    s.tun(g.p(1), "w", "A", 8); s.tun(g.p(2), "w", "B", 8); s.tun(g.p(0), "e", "ANDV", 8)
    s.text((280, 340), "A AND B", 12)
    # op select combiner: bit0 = SUB, bit1 = AND
    sp = s.add("wiring", "Splitter", (300, 500), facing="west", fanout=2, incoming=2, appear="left", spacing=2, bit0=0, bit1=1)
    s.tun(sp.p(0), "e", "OP", 2); s.tun(sp.p(1), "w", "SUB"); s.tun(sp.p(2), "w", "AND")
    s.text((300, 470), "OP = {AND, SUB}", 12)
    # result mux
    m = s.add("plexers", "Multiplexer", (600, 160), select=2, width=8)
    s.tun(m.p(0), "w", "SUM", 8, 20); s.tun(m.p(1), "w", "DIFF", 8, 100)
    s.tun(m.p(2), "w", "ANDV", 8, 20); s.tun(m.p(3), "w", "ANDV", 8, 100)
    s.tun(m.p(4), "s", "OP", 2); s.tun(m.p(5), "e", "RESULT", 8)
    s.text((600, 110), "result select", 12)
    # carry mux
    cm = s.add("plexers", "Multiplexer", (600, 300), select=2, width=1)
    s.tun(cm.p(0), "w", "CADD", 1, 20); s.tun(cm.p(1), "w", "BORROW", 1, 100)
    s.const(cm.p(2), "w", 0, 1, 20); s.const(cm.p(3), "w", 0, 1, 100)
    s.tun(cm.p(4), "s", "OP", 2); s.tun(cm.p(5), "e", "C")
    s.text((600, 250), "carry select", 12)
    # zero flag
    cp = s.add("arith", "Comparator", (600, 430), width=8, mode="unsigned")
    s.tun(cp.p(0), "w", "RESULT", 8); s.const(cp.p(1), "w", 0, 8); s.tun(cp.p(3), "e", "Z")
    s.text((590, 390), "Z = (RESULT == 0)", 12)
    # sign flag = bit 7
    ss = s.add("wiring", "Splitter", (580, 540), fanout=1, incoming=8, appear="left",
               **{f"bit{i}": ("none" if i < 7 else 0) for i in range(8)})
    s.tun(ss.p(0), "w", "RESULT", 8); s.tun(ss.p(1), "e", "S")
    s.text((590, 500), "S = RESULT bit 7", 12)
    return s

def jump_logic():
    s = Sheet("JumpLogic", APP)
    title(s, "Jump logic", "COND = IR[5:4]: 00 JMP (always), 01 JZ, 10 JC, 11 JS. Not taken -> PC <- PC+1 (skip operand)")
    for i, (n, w) in enumerate([("PC_IN", 1), ("PC_INC", 1), ("COND", 2), ("Z", 1), ("C", 1), ("S", 1)]):
        s.pin_in((60, 100 + 60 * i), n, w)
    for i, n in enumerate(["PC_LOAD", "PC_COUNT", "TAKEN"]):
        s.pin_out((860, 100 + 60 * i), n)
    m = s.add("plexers", "Multiplexer", (330, 200), select=2, width=1)
    s.const(m.p(0), "w", 1, 1, 20); s.tun(m.p(1), "w", "Z", 1, 80)
    s.tun(m.p(2), "w", "C", 1, 20); s.tun(m.p(3), "w", "S", 1, 80)
    s.tun(m.p(4), "s", "COND", 2); s.tun(m.p(5), "e", "TAKEN")
    s.text((330, 150), "flag select", 12)
    a1 = s.add("gates", "AND Gate", (600, 120), size=30)
    s.tun(a1.p(1), "w", "PC_IN"); s.tun(a1.p(2), "w", "TAKEN"); s.tun(a1.p(0), "e", "PC_LOAD")
    n1 = s.add("gates", "NOT Gate", (450, 330), size=30)
    s.tun(n1.p(1), "w", "TAKEN"); s.tun(n1.p(0), "e", "NOT_TAKEN")
    a2 = s.add("gates", "AND Gate", (600, 330), size=30)
    s.tun(a2.p(1), "w", "PC_IN", 1, 40); s.tun(a2.p(2), "w", "NOT_TAKEN", 1, 40)
    s.tun(a2.p(0), "e", "SKIP")
    o1 = s.add("gates", "OR Gate", (760, 240), size=30)
    s.tun(o1.p(1), "w", "PC_INC"); s.tun(o1.p(2), "w", "SKIP"); s.tun(o1.p(0), "e", "PC_COUNT")
    s.text((600, 80), "PC_LOAD = PC_IN AND TAKEN", 12)
    s.text((620, 380), "PC_COUNT = PC_INC OR (PC_IN AND NOT TAKEN)", 12)
    return s

def tstate():
    s = Sheet("TStateCounter", APP)
    title(s, "T-state counter (T0..T7) with 3-to-8 decoder",
          "T_RESET loads 0 on the next clock edge (synchronous); HALT freezes the count")
    for i, n in enumerate(["CLK", "RESET", "T_RESET", "HALT"]):
        s.pin_in((60, 100 + 60 * i), n)
    s.pin_out((900, 100), "T", 3); s.pin_out((900, 160), "TSTATE", 8)
    c = s.add("memory", "Counter", (300, 100), width=3, max="0x7", label="TCOUNT", appearance="logisim_evolution")
    s.tun(c.p(3), "w", "RESET", 1, 60); s.tun(c.p(4), "w", "T_RESET", 1, 20)
    s.const(c.p(5), "w", 1, 1, 20); s.tun(c.p(6), "w", "NOT_HALT", 1, 60); s.tun(c.p(2), "w", "CLK", 1, 20)
    s.const(c.p(1), "w", 0, 3, 20); s.tun(c.p(0), "e", "T", 3)
    n = s.add("gates", "NOT Gate", (200, 400), size=30)
    s.tun(n.p(1), "w", "HALT"); s.tun(n.p(0), "e", "NOT_HALT")
    d = s.add("plexers", "Decoder", (600, 400), select=3, enable=False)
    s.tun(d.p(8), "s", "T", 3)
    # combiner: one-hot T0..T7 -> 8-bit TSTATE (splitter ends sit on the decoder outputs' rows)
    D = d.loc
    sp = s.add("wiring", "Splitter", (D[0] + 60, D[1] - 90), facing="west", fanout=8, incoming=8, appear="left",
               spacing=1, **{f"bit{i}": i for i in range(8)})
    for k in range(8):
        s.w(d.p(k), sp.p(k + 1))
    s.tun(sp.p(0), "e", "TSTATE", 8)
    s.text((600, 260), "3-to-8 decoder: TSTATE bit k = 1 in state Tk", 12)
    return s

def control_rom():
    s = Sheet("InstructionDecoderROM", APP)
    title(s, "Instruction decoder ROM (128 x 17)", "address = OPCODE (IR[7:4]) x 8 + T-state;  data = the 17 control signals")
    s.pin_in((60, 100), "OPCODE", 4); s.pin_in((60, 160), "T", 3)
    sp = s.add("wiring", "Splitter", (240, 260), facing="west", fanout=2, incoming=7, appear="left", spacing=2,
               bit0=0, bit1=0, bit2=0, bit3=1, bit4=1, bit5=1, bit6=1)
    s.tun(sp.p(1), "w", "T", 3); s.tun(sp.p(2), "w", "OPCODE", 4)
    s.text((200, 330), "ADDR = {OPCODE, T}", 12)
    rom = s.add("memory", "ROM", (300, 120), addrWidth=7, dataWidth=17, label="CONTROL_ROM",
                contents=rom_text(rom_contents(), 7, 17))
    s.tun(sp.p(0), "e", "ADDR", 7); s.tun(rom.p(0), "w", "ADDR", 7)
    R = rom.p(1)
    sp = s.add("wiring", "Splitter", (R[0] + 40, R[1] + 180), facing="east", fanout=17, incoming=17, appear="left",
               spacing=2, **{f"bit{i}": i for i in range(17)})
    s.w(R, (R[0] + 20, R[1]), (R[0] + 20, sp.p(0)[1]), sp.p(0))
    for k, name in enumerate(SIGNALS):
        p = sp.p(k + 1)
        s.w(p, (p[0] + 140, p[1]))
        s.add("wiring", "Pin", (p[0] + 140, p[1]), facing="west", output=True, width=1, label=name, labelloc="east")
        s.text((p[0] + 70, p[1] - 5), f"bit {k}", 10)
    s.tun(R, "n", "CW", 17, 40)
    s.pin_out((240, 640), "CW", 17)
    s.text((330, 600), "CW = whole control word (for the hex probe)", 12)
    return s

def rom_text(words, aw, dw):
    lines, row = [], []
    for i, w in enumerate(words):
        row.append(format(w, "x"))
        if len(row) == 8:
            lines.append(" ".join(row)); row = []
    if row: lines.append(" ".join(row))
    return f"addr/data: {aw} {dw}\n" + "\n".join(lines) + "\n"

def clock_control():
    s = Sheet("ClockControl", APP)
    title(s, "Clock control: run / stop, single step, halt", "CPU_CLK = ((CLK AND RUN) OR STEP) AND NOT HALTED;  HALT sets HALTED on the next edge")
    for i, n in enumerate(["CLK", "RUN", "STEP", "HALT", "RESET"]):
        s.pin_in((60, 100 + 60 * i), n)
    s.pin_out((860, 100), "CPU_CLK"); s.pin_out((860, 160), "HALTED")
    a1 = s.add("gates", "AND Gate", (300, 130), size=30)
    s.tun(a1.p(1), "w", "CLK"); s.tun(a1.p(2), "w", "RUN"); s.tun(a1.p(0), "e", "RUN_CLK")
    o1 = s.add("gates", "OR Gate", (300, 230), size=30)
    s.tun(o1.p(1), "w", "RUN_CLK"); s.tun(o1.p(2), "w", "STEP"); s.tun(o1.p(0), "e", "RAW_CLK")
    n1 = s.add("gates", "NOT Gate", (300, 330), size=30)
    s.tun(n1.p(1), "w", "HALTED"); s.tun(n1.p(0), "e", "RUNNING")
    a2 = s.add("gates", "AND Gate", (560, 230), size=30)
    s.tun(a2.p(1), "w", "RAW_CLK"); s.tun(a2.p(2), "w", "RUNNING"); s.tun(a2.p(0), "e", "CPU_CLK")
    ff = s.add("memory", "D Flip-Flop", (600, 360), label="HALT_FF")
    s.tun(ff.p(0), "w", "HALT", 1, 30); s.tun(ff.p(1), "w", "CPU_CLK", 1, 30)
    s.tun(ff.p(2), "e", "HALTED", 1, 30); s.tun(ff.p(4), "s", "RESET"); s.const(ff.p(5), "n", 0)
    return s


def alt(s, ports, d, labels, widths=None, short=20, long=20):
    """tunnels on consecutive ports, alternating stub length so labels do not overlap"""
    for i, (p, lab) in enumerate(zip(ports, labels)):
        if lab is None: continue
        w = widths[i] if widths else 1
        s.tun(p, d, lab, w, short if i % 2 == 0 else long)

def control_unit():
    s = Sheet("ControlUnit", APP)
    title(s, "Control unit = T-state counter + instruction decoder ROM + jump logic",
          "Inputs: IR, flags, clock. Outputs: the control signals that drive the shared bus data path")
    ins = [("IR", 8), ("C", 1), ("Z", 1), ("S", 1), ("CLK", 1), ("RESET", 1)]
    for i, (n, w) in enumerate(ins):
        s.pin_in((60, 100 + 40 * i), n, w)
    outs = ["PC_OUT", "PC_LOAD", "PC_COUNT", "ADDR_IN", "RAM_OUT", "RAM_IN", "IR_IN", "A_IN", "A_OUT", "B_IN",
            "ALU_OUT", "ALU_SUB", "ALU_AND", "FLAG_IN", "DISP_IN", "T_RESET", "HALT"]
    for i, n in enumerate(outs):
        s.pin_out((1500, 100 + 40 * i), n)
    extra = [("T", 3), ("TSTATE", 8), ("CW", 17), ("TAKEN", 1)]
    for i, (n, w) in enumerate(extra):
        s.pin_out((1500, 100 + 40 * (len(outs) + i)), n, w)
    # IR[7:4] -> OPCODE, IR[5:4] -> COND
    sp = s.add("wiring", "Splitter", (200, 600), fanout=1, incoming=8, appear="left",
               bit0="none", bit1="none", bit2="none", bit3="none", bit4=0, bit5=0, bit6="none", bit7="none")
    s.tun(sp.p(0), "w", "IR", 8); s.tun(sp.p(1), "e", "COND", 2)
    sp2 = s.add("wiring", "Splitter", (200, 720), fanout=1, incoming=8, appear="left",
                bit0="none", bit1="none", bit2="none", bit3="none", bit4=0, bit5=0, bit6=0, bit7=0)
    s.tun(sp2.p(0), "w", "IR", 8); s.tun(sp2.p(1), "e", "OPCODE", 4)
    s.text((200, 540), "OPCODE = IR[7:4],  COND = IR[5:4]", 12)
    # T-state counter
    tc = s.add("", "TStateCounter", (520, 150))
    alt(s, [tc.p(n) for n in ["CLK", "RESET", "T_RESET", "HALT"]], "w", ["CLK", "RESET", "T_RESET", "HALT"])
    alt(s, [tc.p("T"), tc.p("TSTATE")], "e", ["T", "TSTATE"], [3, 8])
    # ROM
    rom = s.add("", "InstructionDecoderROM", (520, 400))
    alt(s, [rom.p("OPCODE"), rom.p("T")], "w", ["OPCODE", "T"], [4, 3])
    names = ["PC_OUT", "PC_IN", "PC_INC", "ADDR_IN", "RAM_OUT", "RAM_IN", "IR_IN", "A_IN", "A_OUT", "B_IN",
             "ALU_OUT", "ALU_SUB", "ALU_AND", "FLAG_IN", "DISP_IN", "T_RESET", "HALT"]
    alt(s, [rom.p(n) for n in names] + [rom.p("CW")], "e", names + ["CW"], [1] * 17 + [17])
    # jump logic
    jl = s.add("", "JumpLogic", (1000, 150))
    jin = ["PC_IN", "PC_INC", "COND", "Z", "C", "S"]
    alt(s, [jl.p(n) for n in jin], "w", jin, [1, 1, 2, 1, 1, 1])
    alt(s, [jl.p(n) for n in ["PC_LOAD", "PC_COUNT", "TAKEN"]], "e", ["PC_LOAD", "PC_COUNT", "TAKEN"])
    return s
