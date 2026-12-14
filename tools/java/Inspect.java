import com.cburch.logisim.file.*;
import com.cburch.logisim.circuit.*;
import com.cburch.logisim.comp.*;
import com.cburch.logisim.data.*;
import java.io.File;
import java.util.*;

public class Inspect {
  public static void main(String[] a) throws Exception { try { main2(a); } catch (Throwable t) { t.printStackTrace(); System.exit(2);} }
  public static void main2(String[] a) throws Exception {
    Loader loader = new Loader(null) { @Override public void showError(String msg) { System.out.println("LOADERROR " + msg); } };
    LogisimFile f = loader.openLogisimFile(new File(a[0]));
    boolean verbose = a.length > 1 && a[1].equals("-v");
    if (a.length > 1 && a[1].equals("-geom")) {
      for (Circuit c : f.getCircuits()) {
        if (!c.getName().equals("geomprobe")) continue;
        for (Component comp : c.getNonWires()) {
          java.util.List<?> ps = null;
          try { java.lang.reflect.Method m = com.cburch.logisim.instance.InstanceComponent.class.getDeclaredMethod("getPorts"); m.setAccessible(true); ps=(java.util.List<?>)m.invoke(comp);} catch(Exception ex) {}
          int i=0;
          for (EndData e : comp.getEnds()) {
            Location l = e.getLocation();
            String tip = (ps!=null && i<ps.size()) ? String.valueOf(((com.cburch.logisim.instance.Port)ps.get(i)).getToolTip()) : "";
            System.out.println("G\t"+comp.getLocation().getX()+"\t"+comp.getLocation().getY()+"\t"+i+"\t"+(l.getX()-comp.getLocation().getX())+"\t"+(l.getY()-comp.getLocation().getY())+"\t"+e.getWidth().getWidth()+"\t"+(e.isInput()&&e.isOutput()?"io":e.isInput()?"in":"out")+"\t"+tip);
            i++;
          }
          Bounds b = comp.getBounds();
          System.out.println("B\t"+comp.getLocation().getX()+"\t"+comp.getLocation().getY()+"\t"+(b.getX()-comp.getLocation().getX())+"\t"+(b.getY()-comp.getLocation().getY())+"\t"+b.getWidth()+"\t"+b.getHeight());
        }
      }
      System.exit(0);
    }
    int problems = 0;
    for (Circuit c : f.getCircuits()) {
      System.out.println("=== circuit " + c.getName() + "  comps=" + c.getNonWires().size() + " wires=" + c.getWires().size());
      // count attachments per location
      Map<Location,Integer> cnt = new HashMap<>();
      for (Component comp : c.getNonWires())
        for (EndData e : comp.getEnds()) cnt.merge(e.getLocation(), 1, Integer::sum);
      for (Wire w : c.getWires()) { cnt.merge(w.getEnd0(),1,Integer::sum); cnt.merge(w.getEnd1(),1,Integer::sum); }
      for (Component comp : c.getNonWires()) {
        String name = comp.getFactory().getName();
        AttributeSet as = comp.getAttributeSet();
        String label = "";
        for (Attribute<?> at : as.getAttributes()) if (at.getName().equals("label")) label = String.valueOf(as.getValue(at));
        if (verbose) {
          System.out.println(name + " @" + comp.getLocation() + " label=" + label);
          StringBuilder sb = new StringBuilder("   attrs:");
          for (Attribute<?> at : as.getAttributes()) { Object v = as.getValue(at); String s = String.valueOf(v); if (s.length()>40) s=s.substring(0,40); sb.append(" ").append(at.getName()).append("=").append(s); }
          System.out.println(sb);
          int i=0;
          for (EndData e : comp.getEnds()) {
            Location l = e.getLocation();
            String tip=""; try { if (comp instanceof com.cburch.logisim.instance.InstanceComponent) { java.lang.reflect.Method m = com.cburch.logisim.instance.InstanceComponent.class.getDeclaredMethod("getPorts"); m.setAccessible(true); java.util.List<?> ps=(java.util.List<?>)m.invoke(comp); if (i<ps.size()) tip=String.valueOf(((com.cburch.logisim.instance.Port)ps.get(i)).getToolTip()); } } catch(Exception ex) {tip="?";}
            System.out.println("   end"+(i++)+" ["+tip+"] "+(e.isInput()&&e.isOutput()?"io":e.isInput()?"in":"out")+" w"+e.getWidth().getWidth()+" d=("+(l.getX()-comp.getLocation().getX())+","+(l.getY()-comp.getLocation().getY())+")");
          }
        }
        if (name.equals("Text")) continue;
        int i=0;
        for (EndData e : comp.getEnds()) {
          if (cnt.get(e.getLocation()) < 2) { System.out.println("  UNCONNECTED " + name + " '" + label + "' @" + comp.getLocation() + " end" + i + " at " + e.getLocation()); problems++; }
          i++;
        }
      }
      for (Wire w : c.getWires()) for (Location l : new Location[]{w.getEnd0(), w.getEnd1()})
        if (cnt.get(l) < 2) { System.out.println("  DANGLING wire end " + l); problems++; }
    }
    System.out.println("PROBLEMS " + problems);
    System.exit(0);
  }
}
