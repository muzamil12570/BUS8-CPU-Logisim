"""Top level circuit 'main' of BUS-8."""
from circlib import Sheet
from bus8 import assemble, PROGRAMS
from gen_sub import rom_text, alt

BUS_X = 760

def show(s, pt, net, width, radix, caption=None, n=20):
    """tunnel(net) -> short wire -> probe, with an optional caption on top"""
    x, y = pt
    s.add("wiring", "Tunnel", (x, y), facing="east", width=width, label=net)
    s.w((x, y), (x + n, y))
    s.add("wiring", "Probe", (x + n, y), facing="west", radix=radix)
    if caption:
        s.text((x + n + 40, y - 16), caption, 11)

def led(s, pt, net, caption):
    x, y = pt
    s.add("wiring", "Tunnel", (x, y), facing="east", width=1, label=net)
    s.w((x, y), (x + 20, y))
    s.add("io", "LED", (x + 20, y), facing="west", label=caption, labelloc="east")

def reg(s, loc, label, width=8):
    return s.add("memory", "Register", loc, width=width, label=label, appearance="logisim_evolution")

def main(program="prog1_add"):
    p = PROGRAMS[program]
    mem, _ = assemble(p["src"], p["data"])
    s = Sheet("main", "logisim_evolution")
    s.text((760, -10), "BUS-8: 8-bit CPU with a shared bus  (" + p["title"] + ")", 22, True)
    s.text((760, 14), "Every register, the RAM and the ALU talk through ONE 8-bit bus. Only one controlled buffer may drive it per clock cycle.", 12)
    taps = []          # y positions where wires meet the bus

    # ---------------- PC ----------------
    pc = s.add("memory", "Counter", (420, 60), width=8, max="0xff", label="PC", appearance="logisim_evolution")
    s.tun(pc.p(3), "w", "RESET", 1, 120); s.tun(pc.p(4), "w", "PC_LOAD", 1, 20)
    s.const(pc.p(5), "w", 1, 1, 20);     s.tun(pc.p(6), "w", "PC_COUNT", 1, 110)
    s.tun(pc.p(2), "w", "CLK", 1, 20)
    Q = pc.p(0)
    b = s.add("gates", "Controlled Buffer", (Q[0] + 60, Q[1]), facing="east", width=8, control="left")
    s.w(Q, b.p(1)); s.tun(b.p(2), "n", "PC_OUT"); s.w(b.p(0), (BUS_X, Q[1])); taps.append(Q[1])
    D = pc.p(1)
    s.w(D, (D[0] - 20, D[1]), (D[0] - 20, 350), (BUS_X, 350)); taps.append(350)

    # ---------------- MAR + RAM ----------------
    ram = s.add("memory", "RAM", (400, 420), addrWidth=8, dataWidth=8, asyncread=True, type="nonvolatile",
                label="RAM256", labelvisible=True, appearance="logisim_evolution")
    mar = reg(s, (160, 400), "MAR")
    s.w(mar.p(0), ram.p(0))
    D = mar.p(1)
    s.w(D, (D[0] - 20, D[1]), (D[0] - 20, 380), (BUS_X, 380)); taps.append(380)
    s.tun(mar.p(4), "w", "ADDR_IN", 1, 40); s.tun(mar.p(2), "w", "CLK", 1, 40); s.tun(mar.p(3), "s", "RESET")
    s.tun(ram.p(4), "w", "RAM_IN", 1, 20); s.const(ram.p(3), "w", 1, 1, 60); s.tun(ram.p(5), "w", "CLK", 1, 20)
    D = ram.p(2)
    s.w(D, (D[0] - 20, D[1]), (D[0] - 20, 700), (BUS_X, 700)); taps.append(700)
    Q = ram.p(1)
    b = s.add("gates", "Controlled Buffer", (Q[0] + 60, Q[1]), facing="east", width=8, control="left")
    s.w(Q, b.p(1)); s.tun(b.p(2), "n", "RAM_OUT"); s.w(b.p(0), (BUS_X, Q[1])); taps.append(Q[1])

    # ---------------- IR ----------------
    ir = reg(s, (420, 760), "IR")
    D = ir.p(1)
    s.w(D, (D[0] - 20, D[1]), (D[0] - 20, 740), (BUS_X, 740)); taps.append(740)
    s.tun(ir.p(4), "w", "IR_IN", 1, 20); s.tun(ir.p(2), "w", "CLK", 1, 20); s.tun(ir.p(3), "s", "RESET")
    s.tun(ir.p(0), "e", "IR", 8, 40)
    s.text((560, 775), "IR[7:4] = opcode", 11)

    # ---------------- A ----------------
    a = reg(s, (1000, 100), "A")
    s.w((BUS_X, a.p(1)[1]), a.p(1)); taps.append(a.p(1)[1])
    s.tun(a.p(4), "w", "A_IN"); s.tun(a.p(2), "w", "CLK"); s.tun(a.p(3), "s", "RESET")
    Q = a.p(0)
    s.w(Q, (Q[0] + 20, Q[1])); s.tun((Q[0] + 20, Q[1]), "e", "A_REG", 8, 20)
    b = s.add("gates", "Controlled Buffer", (BUS_X + 40, 220), facing="west", width=8)
    s.w((Q[0] + 20, Q[1]), (Q[0] + 20, 220), b.p(1)); s.w(b.p(0), (BUS_X, 220)); taps.append(220)
    s.tun(b.p(2), "n", "A_OUT")

    # ---------------- ALU ----------------
    alu = s.add("", "ALU", (1340, 300))
    for n, net, w in [("A", "A_REG", 8), ("B", "B_REG", 8), ("SUB", "ALU_SUB", 1), ("AND", "ALU_AND", 1)]:
        s.tun(alu.p(n), "w", net, w, 20)
    R = alu.p("RESULT")
    b = s.add("gates", "Controlled Buffer", (BUS_X + 40, 260), facing="west", width=8, control="left")
    s.w(R, (R[0] + 20, R[1]), (R[0] + 20, 260), b.p(1)); s.w(b.p(0), (BUS_X, 260)); taps.append(260)
    s.tun(b.p(2), "s", "ALU_OUT")
    fs = s.add("wiring", "Splitter", (alu.p("C")[0] + 40, alu.p("C")[1] - 10), facing="west", fanout=3, incoming=3,
               appear="left", spacing=2, bit0=0, bit1=1, bit2=2)
    for i, n in enumerate(["C", "Z", "S"]):
        s.w(alu.p(n), fs.p(i + 1))
    s.tun(fs.p(0), "e", "ALU_FLAGS", 3)
    s.text((fs.p(0)[0] + 60, fs.p(0)[1] - 14), "{S,Z,C}", 11)

    # ---------------- B ----------------
    bb = reg(s, (1000, 460), "B")
    s.w((BUS_X, bb.p(1)[1]), bb.p(1)); taps.append(bb.p(1)[1])
    s.tun(bb.p(4), "w", "B_IN"); s.tun(bb.p(2), "w", "CLK"); s.tun(bb.p(3), "s", "RESET")
    s.tun(bb.p(0), "e", "B_REG", 8, 20)

    # ---------------- OUT ----------------
    o = reg(s, (1000, 640), "OUT")
    s.w((BUS_X, o.p(1)[1]), o.p(1)); taps.append(o.p(1)[1])
    s.tun(o.p(4), "w", "DISP_IN"); s.tun(o.p(2), "w", "CLK"); s.tun(o.p(3), "s", "RESET")
    Q = o.p(0)
    sp = s.add("wiring", "Splitter", (Q[0] + 60, Q[1]), fanout=2, incoming=8, appear="left", spacing=2,
               bit0=0, bit1=0, bit2=0, bit3=0, bit4=1, bit5=1, bit6=1, bit7=1)
    s.w(Q, (Q[0] + 20, Q[1]), sp.p(0))
    s.w((Q[0] + 20, Q[1]), (Q[0] + 20, Q[1] + 40), (Q[0] + 60, Q[1] + 40))
    s.add("wiring", "Tunnel", (Q[0] + 60, Q[1] + 40), facing="west", width=8, label="OUT_VAL")
    s.tun(sp.p(1), "e", "OUT_LO", 4, 20); s.tun(sp.p(2), "e", "OUT_HI", 4, 20)
    hx = 1300
    for i, (net, dx) in enumerate([("OUT_HI", 0), ("OUT_LO", 90)]):
        d = s.add("io", "Hex Digit Display", (hx + dx, 720))
        s.tun(d.p(0), "s", net, 4, 20); s.const(d.p(1), "e", 0, 1, 20)
    s.text((hx + 50, 640), "OUT display (hex)", 12, True)
    show(s, (1500, 660), "OUT_VAL", 8, "10unsigned", "unsigned")
    show(s, (1500, 700), "OUT_VAL", 8, "10signed", "signed")
    show(s, (1500, 740), "OUT_VAL", 8, "16", "hex")

    # ---------------- FLAGS ----------------
    f = reg(s, (1100, 840), "FLAGS", 3)
    s.tun(f.p(1), "w", "ALU_FLAGS", 3, 20); s.tun(f.p(4), "w", "FLAG_IN", 1, 60)
    s.tun(f.p(2), "w", "CLK", 1, 20); s.tun(f.p(3), "s", "RESET")
    Q = f.p(0)
    fs = s.add("wiring", "Splitter", (Q[0] + 20, Q[1]), fanout=3, incoming=3, appear="left", spacing=2,
               bit0=0, bit1=1, bit2=2)
    s.w(Q, fs.p(0))
    for i, n in enumerate(["C", "Z", "S"]):
        s.tun(fs.p(i + 1), "e", n, 1, 20)
    s.text((1250, 900), "bit0 = C, bit1 = Z, bit2 = S", 11)
    for i, (n, cap) in enumerate([("C", "CARRY"), ("Z", "ZERO"), ("S", "SIGN")]):
        led(s, (1340, 790 + 30 * i), n, cap)

    # ---------------- the shared bus ----------------
    top, bot = 40, 1000
    s.w((BUS_X, top), (BUS_X, bot))
    s.w((BUS_X, 350), (BUS_X, 350))
    s.add("wiring", "Probe", (BUS_X + 40, 980), facing="west", radix="16", label="BUS")
    s.w((BUS_X, 980), (BUS_X + 40, 980))
    s.text((BUS_X, 1015), "SHARED 8-BIT BUS", 14, True)

    # ---------------- control unit ----------------
    cu = s.add("", "ControlUnit", (560, 1080))
    for n, w in [("IR", 8), ("C", 1), ("Z", 1), ("S", 1), ("CLK", 1), ("RESET", 1)]:
        s.tun(cu.p(n), "w", n, w, 20)
    outs = ["PC_OUT", "PC_LOAD", "PC_COUNT", "ADDR_IN", "RAM_OUT", "RAM_IN", "IR_IN", "A_IN", "A_OUT", "B_IN",
            "ALU_OUT", "ALU_SUB", "ALU_AND", "FLAG_IN", "DISP_IN", "T_RESET", "HALT"]
    for n in outs:
        s.tun(cu.p(n), "e", n, 1, 20)
    for n, w in [("T", 3), ("TSTATE", 8), ("CW", 17), ("TAKEN", 1)]:
        s.tun(cu.p(n), "e", n, w, 20)
    s.text((480, 1040), "CONTROL UNIT", 14, True)
    show(s, (760, 1100), "T", 3, "10unsigned", "T-state")
    show(s, (760, 1140), "TSTATE", 8, "2", "T7..T0 (one-hot)")
    show(s, (760, 1180), "CW", 17, "16", "control word (hex)")
    led(s, (760, 1220), "TAKEN", "JUMP_TAKEN")

    # ---------------- clock section ----------------
    cc = s.add("", "ClockControl", (1300, 1080))
    osc = s.add("wiring", "Clock", (cc.p("CLK")[0] - 140, cc.p("CLK")[1]), facing="east", label="OSC")
    s.w(osc.p(0), cc.p("CLK"))
    s.add("wiring", "Pin", (cc.p("RUN")[0] - 140, cc.p("RUN")[1]), facing="east", width=1, label="RUN", initial="0x1")
    s.w((cc.p("RUN")[0] - 140, cc.p("RUN")[1]), cc.p("RUN"))
    stp = s.add("io", "Button", (cc.p("STEP")[0] - 140, cc.p("STEP")[1]), facing="east", label="STEP")
    s.w(stp.p(0), cc.p("STEP"))
    s.tun(cc.p("HALT"), "w", "HALT", 1, 20)
    s.tun(cc.p("RESET"), "w", "RESET", 1, 20)
    s.tun(cc.p("CPU_CLK"), "e", "CLK", 1, 20); s.tun(cc.p("HALTED"), "e", "HALTED", 1, 20)
    rst = s.add("io", "Button", (1020, 1280), facing="east", label="RESET")
    s.tun(rst.p(0), "e", "RESET", 1, 20)
    s.text((1180, 1040), "CLOCK: run / stop (RUN), single step (STEP), reset (RESET)", 14, True)
    led(s, (1340, 1140), "HALTED", "HALTED_LED")

    # ---------------- measurement counters + outputs for the TTY test ----------------
    def meas(loc, label, en):
        c = s.add("memory", "Counter", loc, width=16, max="0xffff", label=label, appearance="classic")
        s.const(c.p(1), "w", 0, 16, 20); s.const(c.p(4), "w", 0, 1, 60)
        if en == 1: s.const(c.p(6), "w", 1, 1, 100)
        else: s.tun(c.p(6), "w", en, 1, 100)
        s.const(c.p(5), "n", 1, 1, 20)
        s.tun(c.p(2), "s", "CLK", 1, 20)
        cl = c.p(3); s.w(cl, (cl[0], cl[1] + 50), (cl[0] + 40, cl[1] + 50)); s.add("wiring", "Tunnel", (cl[0] + 40, cl[1] + 50), facing="west", label="RESET")
        s.tun(c.p(0), "e", label, 16, 30)
        return c
    meas((1700, 1120), "CYCLE_CNT", 1)
    meas((1700, 1260), "INSTR_CNT", "IR_IN")
    s.text((1680, 1060), "Measurement: CPI = CYCLES / INSTRS", 14, True)
    s.pin_out((2100, 1120), "CYCLES", 16, net="CYCLE_CNT", radix="10unsigned")
    s.pin_out((2100, 1260), "INSTRS", 16, net="INSTR_CNT", radix="10unsigned")
    s.pin_out((2100, 660), "DISPLAY", 8, net="OUT_VAL", radix="10unsigned")
    s.pin_out((2100, 1360), "halt", 1, net="HALTED")
    s.text((2130, 620), "output pins (read by logisim -tty)", 11)
    return s
