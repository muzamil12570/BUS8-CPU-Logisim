import com.cburch.logisim.file.*;
import com.cburch.logisim.circuit.*;
import com.cburch.logisim.comp.*;
import com.cburch.logisim.data.*;
import com.cburch.logisim.proj.Project;
import com.cburch.logisim.std.memory.*;
import com.cburch.logisim.gui.hex.HexFile;
import java.awt.Color; import java.awt.Graphics; import java.awt.Graphics2D; import java.awt.RenderingHints;
import java.awt.image.BufferedImage;
import java.io.File;
import javax.imageio.ImageIO;

/** Render every circuit of a .circ file to PNG with Logisim's own drawing code.
 *  args: file outdir scale [hexImage cycles] */
public class Render {
  public static void main(String[] a) {
    try { run(a); } catch (Throwable t) { t.printStackTrace(); System.exit(2); }
    System.exit(0);
  }
  static void run(String[] a) throws Exception {
    Loader loader = new Loader(null) { @Override public void showError(String msg) { System.out.println("LOADERROR " + msg); } };
    LogisimFile f = loader.openLogisimFile(new File(a[0]));
    Project proj = new Project(f);
    double scale = Double.parseDouble(a[2]);
    Circuit main = f.getMainCircuit();
    CircuitState cs = new CircuitState(proj, main);
    proj.setCircuitState(cs);
    if (a.length > 4) {
      for (Component c : main.getNonWires())
        if (c.getFactory() instanceof Ram) HexFile.open(((Ram) c.getFactory()).getContents(cs.getInstanceState(c)), new File(a[3]));
      Propagator p = cs.getPropagator(); p.propagate();
      int n = Integer.parseInt(a[4]);
      for (int i = 0; i < 2 * n; i++) { p.toggleClocks(); p.propagate(); }
    }
    javax.swing.JPanel canvas = new javax.swing.JPanel();
    for (Circuit c : f.getCircuits()) {
      BufferedImage tmp = new BufferedImage(10, 10, BufferedImage.TYPE_INT_RGB);
      Bounds bds = c.getBounds(tmp.getGraphics()).expand(10);
      int w = (int) Math.round(bds.getWidth() * scale), h = (int) Math.round(bds.getHeight() * scale);
      BufferedImage img = new BufferedImage(w, h, BufferedImage.TYPE_INT_RGB);
      Graphics base = img.getGraphics();
      Graphics g = base.create();
      g.setColor(Color.white); g.fillRect(0, 0, w, h); g.setColor(Color.black);
      Graphics2D g2 = (Graphics2D) g;
      g2.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
      g2.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
      g2.scale(scale, scale); g.translate(-bds.getX(), -bds.getY());
      CircuitState st = c == main ? cs : proj.getCircuitState(c);
      ComponentDrawContext ctx = new ComponentDrawContext(canvas, c, st, base, g, false);
      c.draw(ctx, null);
      File out = new File(a[1], c.getName() + ".png");
      ImageIO.write(img, "PNG", out);
      System.out.println("wrote " + out + " " + w + "x" + h);
    }
  }
}
