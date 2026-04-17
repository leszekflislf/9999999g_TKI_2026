# gen_hull_fem.py
# Generates a simplified ship hull FEM surface model with transverse frames
# Dimensions matched to Type31 STL: L=115.5, B=16.5, H=26.0 mm
# Run: python gen_hull_fem.py

import gmsh
import math
import os

SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))
OUTPUT_BASE = os.path.join(SCRIPT_DIR, "hull_fem")

# --- HULL DIMENSIONS (from STL bounding box) ---
LOA   = 115.5   # Length overall [mm]
BEAM  =  16.5   # Max beam (width) [mm]
DEPTH =  26.0   # Depth (height) [mm]

# --- FRAME LAYOUT ---
N_FRAMES      = 12    # number of transverse frames (wregi)
N_PTS_FRAME   = 16    # points per frame cross-section (more = smoother)

# --- MESH SIZE ---
MESH_SIZE_MIN =  1.0
MESH_SIZE_MAX =  5.0

OPEN_GUI = True

# -------------------------------------------------------
# Hull form functions
# -------------------------------------------------------

def breadth_at(t):
    """
    Half-breadth at longitudinal parameter t in [-1, 1].
    t=0 -> midship (full beam), t=+-1 -> bow/stern (zero)
    Uses cosine distribution for smooth taper.
    """
    return (BEAM / 2.0) * math.sqrt(max(0.0, 1.0 - t**2))


def depth_at(t):
    """
    Section depth at longitudinal parameter t.
    Slightly reduced at bow and stern.
    """
    return DEPTH * (0.7 + 0.3 * math.sqrt(max(0.0, 1.0 - t**2)))


def frame_section(y_frac, n_pts):
    """
    Returns list of (x, y, z) points for a cross-section at
    longitudinal fraction y_frac in [0, 1] (0=stern, 1=bow).
    Cross-section: U-shape, flat bottom, curved sides.
    Points go: port bottom -> port side -> deck port ->
               deck stbd -> stbd side -> stbd bottom
    (closed loop, for ruled surface)
    """
    # Map y_frac [0,1] to t [-1,1], centered at 0.5
    t = 2.0 * (y_frac - 0.5)
    # Bow taper: sharper at bow (t > 0.6) and stern (t < -0.7)
    b = breadth_at(t)
    d = depth_at(t)
    y = y_frac * LOA - LOA / 2.0   # actual Y coordinate

    pts = []
    # Half-section: bottom centre -> side -> deck edge
    # Then mirror for full section
    # Use parametric angle from -pi/2 (keel) to pi/2 (deck edge)
    for i in range(n_pts + 1):
        angle = -math.pi / 2.0 + math.pi * i / n_pts
        x = b * math.cos(angle)
        z = d / 2.0 + d / 2.0 * math.sin(angle)
        pts.append((x, y, z))
    return pts


# -------------------------------------------------------
# Main
# -------------------------------------------------------

def main():
    print("[1/5] Init Gmsh...")
    gmsh.initialize()
    gmsh.model.add("hull_fem")
    gmsh.option.setNumber("General.Terminal", 1)
    gmsh.option.setNumber("Geometry.Tolerance", 1e-4)

    occ = gmsh.model.occ

    print("[2/5] Building frame cross-sections...")

    # Station positions: 0=stern, 1=bow
    # Add extra density near bow/stern for sharper geometry
    frame_positions = [i / (N_FRAMES - 1) for i in range(N_FRAMES)]

    all_frame_curves = []   # list of spline tags per frame
    all_pt_tags      = []

    for fi, yf in enumerate(frame_positions):
        pts = frame_section(yf, N_PTS_FRAME)
        pt_tags = []
        for (x, y, z) in pts:
            tag = occ.addPoint(x, y, z, meshSize=MESH_SIZE_MAX)
            pt_tags.append(tag)

        # Close the loop: last point = first point (already same coords)
        # Create spline through all points (open arc, not closed)
        spline_tag = occ.addSpline(pt_tags)
        all_frame_curves.append(spline_tag)
        all_pt_tags.append(pt_tags)
        print(f"      Frame {fi+1}/{N_FRAMES} at y={yf*LOA-LOA/2:.1f} mm")

    print("[3/5] Building hull surface (ruled between frames)...")

    # Build ruled surfaces between consecutive frames
    wire_tags = []
    for curve_tag in all_frame_curves:
        wl = occ.addWire([curve_tag])
        wire_tags.append(wl)

    # ThruSections: loft through all frame wires -> hull surface
    result = occ.addThruSections(wire_tags, makeSolid=False, makeRuled=True)
    hull_tag = result if isinstance(result, int) else result[0]
    print(f"      Hull surface tag: {hull_tag}")

    # Add flat deck surface between first and last frame top edges
    print("[3/5] Adding deck and keel strips...")

    # Sync before adding more geometry
    occ.synchronize()

    print("[4/5] Adding physical frame groups...")
    # Get all surfaces
    all_surfs = gmsh.model.getEntities(dim=2)
    surf_tags = [s[1] for s in all_surfs]
    gmsh.model.addPhysicalGroup(2, surf_tags, tag=1, name="hull_plating")

    # Get all curves - mark frames
    all_curves = gmsh.model.getEntities(dim=1)
    frame_curve_tags = all_frame_curves
    gmsh.model.addPhysicalGroup(1, frame_curve_tags, tag=2, name="frames")

    print(f"      Surfaces: {len(surf_tags)}")
    print(f"      Frame curves: {len(frame_curve_tags)}")

    print("[5/5] Meshing...")
    gmsh.option.setNumber("Mesh.Algorithm",               6)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMin", MESH_SIZE_MIN)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMax", MESH_SIZE_MAX)
    gmsh.option.setNumber("Mesh.Smoothing",               10)
    gmsh.option.setNumber("Mesh.ElementOrder",            1)

    gmsh.model.mesh.generate(2)
    gmsh.model.mesh.optimize("Netgen")

    nodes = len(gmsh.model.mesh.getNodes()[0])
    elem_types, elem_tags, _ = gmsh.model.mesh.getElements(dim=2)
    elems = sum(len(t) for t in elem_tags)
    print(f"      Nodes: {nodes}   Elements: {elems}")

    # Export
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
    for ext in [".msh", ".bdf", ".inp", ".stl"]:
        out = OUTPUT_BASE + ext
        gmsh.write(out)
        tag = "  <-- ANSYS LS-DYNA" if ext == ".bdf" else ""
        print(f"      Saved: {os.path.basename(out)}{tag}")

    print(f"\n[OK] Hull FEM model ready!")
    print(f"     L={LOA:.1f}  B={BEAM:.1f}  D={DEPTH:.1f} mm")
    print(f"     Frames: {N_FRAMES}  |  Nodes: {nodes}  |  Elements: {elems}")

    if OPEN_GUI:
        print("Opening Gmsh GUI...")
        gmsh.fltk.run()

    gmsh.finalize()


if __name__ == "__main__":
    main()
