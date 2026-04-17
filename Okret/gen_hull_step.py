# gen_hull_step.py
# Parametric ship hull with frames -> STEP + BDF
# L=115.5  B=16.5  D=26.0 mm  (Type31 STL dimensions)
# Run: python gen_hull_step.py

import gmsh
import math
import os

SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))
OUTPUT_BASE = os.path.join(SCRIPT_DIR, "hull_parametric")

LOA      = 115.5
BEAM     =  16.5
DEPTH    =  26.0
N_FRAMES =  14
N_PTS    =  18    # points on hull arc (excluding endpoints)
OPEN_GUI = True


def taper(yf):
    """Smooth taper factor 0..1, max at midship (yf=0.5)."""
    t = 2.0 * (yf - 0.5)
    return math.sqrt(max(1e-6, 1.0 - t ** 2))


def section_coords(yf, n):
    """
    Cross-section at longitudinal fraction yf in [0,1].
    Returns points for open arc: deck_port -> keel -> deck_stbd
    + separately the two deck endpoints for the closing line.
    """
    tp = taper(yf)
    b  = (BEAM  / 2.0) * tp
    d  = DEPTH  * (0.5 + 0.5 * tp)
    y  = yf * LOA - LOA / 2.0

    # Arc from deck port (angle=0) down to keel (angle=pi/2) to deck stbd (angle=pi)
    # Using: x = b*cos(angle),  z = d*(1 - sin(angle-pi/2)) ... let me use clear mapping:
    # angle in [0, pi]:  x = -b*cos(angle),  z = d*sin(angle) ... no
    # Simple: parametric half-ellipse
    # x = b * cos(theta),  z = d * sin(theta),  theta: pi/2 -> 0 -> -pi/2  => deck->keel->deck mirror
    pts = []
    for i in range(2 * n + 1):
        theta = math.pi / 2.0 - math.pi * i / (2 * n)
        x = b * math.cos(theta)
        z = d * math.sin(theta)
        pts.append((x, y, z))
    # pts[0]  = (b,  y, 0)  -> deck port   (z=0 is keel, z=d is... wait)

    # Rethink: keel at z=0, deck at z=D
    # Use: half-ellipse where keel=bottom, deck=top
    # theta from pi/2 (port deck) -> -pi/2 (stbd deck), passing through 0 = port keel... no
    # Cleanest: parametric circle mapped to ellipse
    # x in [-b..+b], z in [0..D]
    # Parametrize as: angle from 0 to pi
    # x =  b * cos(angle)     (b at angle=0 [port], -b at angle=pi [stbd])
    # z =  d * sin(angle)     (0 at 0 and pi [deck edges], d at angle=pi/2 [keel top])
    # That gives inverted hull. Flip z:
    # z =  d - d * sin(angle) ... no, let's just be explicit:

    pts = []
    for i in range(2 * n + 1):
        angle = math.pi * i / (2 * n)          # 0 .. pi
        x = b * math.cos(angle)                # +b .. 0 .. -b
        z = d * (1.0 - math.sin(angle))        # d .. 0 .. d  (keel at z=0, deck at z=d)
    # That's wrong too (z goes d->0->d which is v-shape not u-shape)

    # CORRECT U-shape: keel at z=0 (bottom), deck at z=d (top)
    # angle from 0 to pi:
    #   x =  b * cos(angle)  => port deck (+b) to keel (0) to stbd deck (-b) ... x not right
    # Let's use:
    #   angle from -pi/2 to +pi/2:
    #   x =  b * sin(angle)  => -b to 0 to +b
    #   z =  d * (1 + cos(angle)) / 2 ... no
    #
    # FINAL clean approach: ellipse bottom half
    #   angle from pi to 0 (port to stbd, through bottom)
    #   x = b * cos(angle)   => -b (port) -> +b (stbd)
    #   z = d/2 - (d/2)*sin(angle) ...
    #
    # Just use direct formula that works:
    # Section is D-shape: flat top (deck), curved bottom (hull)
    # keel at z=0, deck at z=DEPTH
    # half-beam at waterline = BEAM/2
    # Use semi-ellipse: center at (0, y, DEPTH), a=BEAM/2, b=DEPTH
    # angle from 0 (port) to pi (stbd) going DOWN:
    # x = (BEAM/2) * cos(angle)     => +b/2 .. 0 .. -b/2
    # z = DEPTH - DEPTH*sin(angle)  => DEPTH .. 0 .. DEPTH  -- wrong
    # z = DEPTH * (1 - sin(angle))  => DEPTH(1-0)=D at 0, DEPTH(1-1)=0 at pi/2, DEPTH(1-0)=D at pi

    pts = []
    for i in range(2 * n + 1):
        angle = math.pi * i / (2 * n)   # 0 -> pi
        x = b * math.cos(angle)          # +b -> 0 -> -b  (port to stbd)
        z = d * (1.0 - math.sin(angle))  # d -> 0 -> d    (deck -> keel -> deck) -- this is V-shape!

    # Actually V-shape at the keel is fine for a warship. But let's make it U-shape (flat keel):
    # Use: z = d * (cos(angle))**2   -- gives d at ends, 0 at middle (still V-ish)
    # Better: use a "raised cosine" for z:
    # z = d/2 * (1 - cos(2*angle)) ... = d*sin^2(angle) -- 0 at 0 and pi, max at pi/2 -- inverted

    # SIMPLEST CORRECT APPROACH:
    # port deck point: (b, y, d)
    # stbd deck point: (-b, y, d)
    # keel point:      (0, y, 0)
    # Arc: semi-ellipse going from port deck -> keel -> stbd deck
    # Parametric: center=(0,y,d), semi-axes a=b (horizontal), c=d (vertical, downward)
    # angle from 0 (port) through -pi/2 (keel) to -pi (stbd):
    #   x = b * cos(alpha)     alpha from 0 to -pi
    #   z = d + d * sin(alpha) = d*(1 + sin(alpha))
    #       alpha=0:    x=+b, z=d   (port deck)  OK
    #       alpha=-pi/2: x=0,  z=0   (keel)       OK
    #       alpha=-pi:  x=-b, z=d   (stbd deck)  OK

    pts = []
    for i in range(2 * n + 1):
        alpha = -math.pi * i / (2 * n)       # 0 -> -pi
        x = b * math.cos(alpha)
        z = d * (1.0 + math.sin(alpha))
        pts.append((x, y, z))

    return pts   # pts[0]=(+b,y,d), pts[-1]=(-b,y,d), midpoint=(0,y,0)


def main():
    print("[1/5] Init Gmsh...")
    gmsh.initialize()
    gmsh.model.add("hull")
    gmsh.option.setNumber("General.Terminal", 1)
    gmsh.option.setNumber("Geometry.Tolerance", 1e-6)
    occ = gmsh.model.occ

    print("[2/5] Building frame sections...")
    wire_tags = []

    for fi in range(N_FRAMES):
        yf = fi / (N_FRAMES - 1)
        pts = section_coords(yf, N_PTS)
        y_val = pts[0][1]

        # Add all points
        pt_tags = []
        for (x, y, z) in pts:
            tag = occ.addPoint(x, y, z)
            pt_tags.append(tag)

        # Hull arc: open spline from port-deck through keel to stbd-deck
        arc = occ.addSpline(pt_tags)

        # Closing deck line: stbd-deck back to port-deck (straight)
        deck_line = occ.addLine(pt_tags[-1], pt_tags[0])

        # Closed wire = arc + deck line
        wire = occ.addWire([arc, deck_line])
        wire_tags.append(wire)

        print(f"      Frame {fi+1:2d}/{N_FRAMES}  y={y_val:+.1f} mm  b={taper(yf)*BEAM/2:.2f}  d={DEPTH*(0.5+0.5*taper(yf)):.2f}")

    print("[3/5] Lofting hull surface...")
    try:
        result = occ.addThruSections(wire_tags, makeSolid=False, makeRuled=True)
        print(f"      Loft result: {result}")
    except Exception as e:
        print(f"[ERROR] Loft failed: {e}")
        gmsh.finalize()
        return

    occ.synchronize()

    surfs = gmsh.model.getEntities(dim=2)
    print(f"      Surfaces created: {len(surfs)}")

    if surfs:
        gmsh.model.addPhysicalGroup(2, [s[1] for s in surfs], tag=1, name="hull")

    print("[4/5] Meshing for preview...")
    gmsh.option.setNumber("Mesh.CharacteristicLengthMin", 1.5)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMax", 6.0)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    gmsh.model.mesh.generate(2)

    nodes = len(gmsh.model.mesh.getNodes()[0])
    etypes, etags, _ = gmsh.model.mesh.getElements(dim=2)
    elems = sum(len(t) for t in etags)
    print(f"      Nodes: {nodes}   Elements: {elems}")

    print("[5/5] Saving files...")
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)

    files = [
        (".stp", "ANSYS SpaceClaim/DesignModeler  <-- MAIN"),
        (".bdf", "ANSYS LS-DYNA mesh"),
        (".msh", "Gmsh preview"),
        (".stl", "STL preview"),
    ]
    for ext, label in files:
        f = OUTPUT_BASE + ext
        gmsh.write(f)
        print(f"      {os.path.basename(f):35s} {label}")

    print(f"\n[OK] Done!  L={LOA}  B={BEAM}  D={DEPTH} mm  |  Frames={N_FRAMES}")
    print(f"     Import to ANSYS: hull_parametric.stp")

    if OPEN_GUI:
        gmsh.fltk.run()

    gmsh.finalize()


if __name__ == "__main__":
    main()
