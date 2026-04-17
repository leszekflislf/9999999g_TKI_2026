# mesh_stl.py - STL surface mesh export for ANSYS LS-DYNA
# Run: python mesh_stl.py

import gmsh
import os
import sys

SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))
STL_FILE    = os.path.join(SCRIPT_DIR, "Type_31_-_fixed_gun_UPDATED.stl")
OUTPUT_BASE = os.path.join(SCRIPT_DIR, "Type31_surface")

OPEN_GUI = True


def main():
    if not os.path.isfile(STL_FILE):
        print("[ERROR] File not found: " + STL_FILE)
        sys.exit(1)

    print("[1/4] Init Gmsh...")
    gmsh.initialize()
    gmsh.model.add("Type31")
    gmsh.option.setNumber("General.Terminal", 1)

    print("[2/4] Loading STL: " + os.path.basename(STL_FILE))
    gmsh.merge(STL_FILE)

    # Sprawdz ilosc elementow
    elem_types, elem_tags, _ = gmsh.model.mesh.getElements(dim=2)
    elems = sum(len(t) for t in elem_tags)
    nodes = len(gmsh.model.mesh.getNodes()[0])
    print("[2/4] Triangles: " + str(elems) + "  Nodes: " + str(nodes))

    # Proba classifySurfaces - opcjonalna, nie zatrzymuje skryptu
    print("[3/4] Classifying surfaces...")
    try:
        gmsh.model.mesh.classifySurfaces(
            angle      = 25.0 * 3.14159265 / 180.0,
            boundary   = True,
            curveAngle = 3.14159265
        )
        print("      classifySurfaces OK")
    except Exception as e:
        print("      classifySurfaces skipped: " + str(e))

    # Proba createGeometry - opcjonalna
    try:
        gmsh.model.mesh.createGeometry()
        print("      createGeometry OK")
    except Exception as e:
        print("      createGeometry skipped: " + str(e))

    # Przypisz grupe fizyczna do wszystkich powierzchni 2D
    surfaces = gmsh.model.getEntities(dim=2)
    if surfaces:
        surf_tags = [s[1] for s in surfaces]
        gmsh.model.addPhysicalGroup(2, surf_tags, tag=1, name="hull")
        print("      Physical group: " + str(len(surf_tags)) + " surfaces")
    else:
        # Fallback: uzyj wezlow i elementow bezposrednio
        print("      Using raw mesh elements")
        gmsh.model.addPhysicalGroup(2, [1], tag=1, name="hull")

    print("[4/4] Saving files...")
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)

    out_msh = OUTPUT_BASE + ".msh"
    out_bdf = OUTPUT_BASE + ".bdf"
    out_inp = OUTPUT_BASE + ".inp"
    out_stl = OUTPUT_BASE + "_clean.stl"

    gmsh.write(out_msh)
    print("      Saved: " + os.path.basename(out_msh))

    gmsh.write(out_bdf)
    print("      Saved: " + os.path.basename(out_bdf) + "  <-- ANSYS LS-DYNA")

    gmsh.write(out_inp)
    print("      Saved: " + os.path.basename(out_inp))

    gmsh.write(out_stl)
    print("      Saved: " + os.path.basename(out_stl))

    # Koncowe statystyki
    elem_types, elem_tags, _ = gmsh.model.mesh.getElements(dim=2)
    elems = sum(len(t) for t in elem_tags)
    nodes = len(gmsh.model.mesh.getNodes()[0])
    print("\n[OK] Done!  Nodes=" + str(nodes) + "  Elements=" + str(elems))
    print("     Import to ANSYS: External Model -> " + os.path.basename(out_bdf))

    if OPEN_GUI:
        print("Opening Gmsh GUI...")
        gmsh.fltk.run()

    gmsh.finalize()


if __name__ == "__main__":
    main()
