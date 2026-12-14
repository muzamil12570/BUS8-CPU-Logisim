import com.cburch.logisim.file.*;
import com.cburch.logisim.circuit.*;
import com.cburch.logisim.comp.*;
import com.cburch.logisim.data.*;
import com.cburch.logisim.proj.Project;
import com.cburch.logisim.std.memory.*;
import com.cburch.logisim.instance.*;
import java.io.File;
import com.cburch.logisim.gui.hex.HexFile;
import java.util.*;

/** Cycle-by-cycle simulation of BUS-8 main circuit using the real Logisim engine.
 *  Prints one line per clock cycle (state before the rising edge). */
public class Sim {
  static CircuitState cs;
  static Map<String, Location> probes = new LinkedHashMap<>();
  static String val(String n) {
    Value v = cs.getValue(probes.get(n));
    if (!v.isFullyDefined()) return v.isErrorValue() ? "E" : "Z";
    return Long.toString(v.toLongValue());
  }
  public static void main(String[] a) {
    try { run(a); } catch (Throwable t) { t.printStackTrace(); System.exit(2); }
    System.exit(0);
  }
  static void run(String[] a) throws Exception {
    Loader loader = new Loader(null) { @Override public void showError(String msg) { System.out.println("LOADERROR " + msg); } };
    LogisimFile f = loader.openLogisimFile(new File(a[0]));
    int max = Integer.parseInt(a[1]);
    Project proj = new Project(f);
    Circuit main = f.getMainCircuit();
    cs = new CircuitState(proj, main);
    Component ram = null;
    for (Component c : main.getNonWires()) {
      String fac = c.getFactory().getName();
      String label = c.getAttributeSet().containsAttribute(StdAttr.LABEL) ? c.getAttributeSet().getValue(StdAttr.LABEL) : "";
      if (fac.equals("Register") || fac.equals("Counter") || (fac.equals("Probe") && !label.isEmpty()) || fac.equals("Pin"))
        if (!label.isEmpty()) probes.put(label, c.getEnd(0).getLocation());
      if (fac.equals("Tunnel") && (label.equals("T") || label.equals("CW") || label.equals("HALTED")) && !probes.containsKey("t_" + label))
        probes.put("t_" + label, c.getEnd(0).getLocation());
      if (fac.equals("RAM")) ram = c;
    }
    if (a.length > 2) {
      MemContents mc = ((Ram) ram.getFactory()).getContents(cs.getInstanceState(ram));
      HexFile.open(mc, new File(a[2]));
    }
    Propagator prop = cs.getPropagator();
    prop.propagate();
    String[] cols = {"t_T", "PC", "MAR", "IR", "A", "B", "OUT", "FLAGS", "BUS", "t_CW", "CYCLE_CNT", "INSTR_CNT", "halt", "RUN", "DISPLAY"};
    for (int cyc = 0; cyc <= max; cyc++) {
      StringBuilder sb = new StringBuilder("CYC " + cyc);
      for (String c : cols) sb.append(" ").append(c).append("=").append(val(c));
      System.out.println(sb);
      if (val("halt").equals("1")) break;
      prop.toggleClocks(); prop.propagate();   // rising edge
      if (prop.isOscillating()) { System.out.println("OSCILLATION"); break; }
      prop.toggleClocks(); prop.propagate();   // falling edge
    }
    Ram rf = (Ram) ram.getFactory();
    MemContents m = rf.getContents(cs.getInstanceState(ram));
    StringBuilder sb = new StringBuilder("RAM");
    for (int i = 0; i < 256; i++) sb.append(" ").append(m.get(i));
    System.out.println(sb);
  }
}
