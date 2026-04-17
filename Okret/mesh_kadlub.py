"""
mesh_kadlub.py
==============
Automatyczne generowanie siatki powierzchniowej FEM z pliku STEP.

INSTALACJA (jednorazowo):
    pip install gmsh

URUCHOMIENIE:
    python mesh_kadlub.py

WYNIK:
    Kadlub_druk.msh   - siatka Gmsh (format v2, ASCII) - do edycji w Gmsh GUI
    Kadlub_druk.inp   - format Abaqus/CalculiX
    Kadlub_druk.bdf   - format Nastran/OptiStruct

Autor: wygenerowany automatycznie
"""

import gmsh
import os
import sys

# ─── KONFIGURACJA ───────────────────────────────────────────────────────────

STEP_FILE   = "Kadlub_druk.stp"          # ścieżka do pliku STEP
OUTPUT_BASE = "Kadlub_druk"              # baza nazwy plików wyjściowych

# Parametry siatki – dostosuj do swoich potrzeb
MESH_SIZE_MIN  = 50.0    # [mm] minimalny rozmiar elementu
MESH_SIZE_MAX  = 500.0   # [mm] maksymalny rozmiar elementu
MESH_ALGORITHM = 6       # 1=MeshAdapt, 2=Auto, 5=Delaunay, 6=Frontal-Delaunay (zalecany dla kadłubów)
MESH_OPTIMIZE  = True    # optymalizacja jakości siatki (Netgen)
OPEN_GUI       = True    # otwórz Gmsh GUI po wygenerowaniu, aby podejrzeć siatkę

# ─── GENEROWANIE SIATKI ─────────────────────────────────────────────────────

def main():
    if not os.path.isfile(STEP_FILE):
        print(f"[BŁĄD] Plik '{STEP_FILE}' nie znaleziony.")
        print(f"       Uruchom skrypt z katalogu zawierającego plik STEP,")
        print(f"       lub zmień zmienną STEP_FILE na pełną ścieżkę.")
        sys.exit(1)

    print(f"[1/5] Inicjalizacja Gmsh...")
    gmsh.initialize()
    gmsh.model.add("kadlub")
    gmsh.option.setNumber("General.Terminal", 1)
    gmsh.option.setNumber("General.Verbosity", 3)

    print(f"[2/5] Importowanie pliku STEP: {STEP_FILE}")
    gmsh.merge(STEP_FILE)

    # Synchronizacja geometrii
    gmsh.model.occ.synchronize()

    # Pobierz wszystkie powierzchnie
    surfaces = gmsh.model.getEntities(dim=2)
    print(f"      Znaleziono {len(surfaces)} powierzchni w geometrii.")

    if not surfaces:
        print("[BŁĄD] Brak powierzchni w pliku STEP. Sprawdź geometrię.")
        gmsh.finalize()
        sys.exit(1)

    # Przypisz jedną grupę fizyczną dla całej powłoki kadłuba
    surf_tags = [s[1] for s in surfaces]
    gmsh.model.addPhysicalGroup(2, surf_tags, tag=1, name="Kadlub_powloka")

    print(f"[3/5] Konfiguracja parametrów siatki...")
    gmsh.option.setNumber("Mesh.Algorithm",    MESH_ALGORITHM)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMin", MESH_SIZE_MIN)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMax", MESH_SIZE_MAX)

    # Jakość siatki – ważne dla FEM
    gmsh.option.setNumber("Mesh.Smoothing",              10)
    gmsh.option.setNumber("Mesh.SmoothNormals",           1)
    gmsh.option.setNumber("Mesh.RecombineAll",            0)  # 0=trójkąty, 1=czworokąty
    gmsh.option.setNumber("Mesh.ElementOrder",            1)  # 1=liniowe, 2=kwadratowe

    # Tolerancja CAD – pomaga przy "brudnej" geometrii
    gmsh.option.setNumber("Geometry.Tolerance",        1e-3)
    gmsh.option.setNumber("Geometry.OCCFixDegenerated",   1)
    gmsh.option.setNumber("Geometry.OCCFixSmallEdges",    1)
    gmsh.option.setNumber("Geometry.OCCFixSmallFaces",    1)

    print(f"[4/5] Generowanie siatki 2D (powierzchniowej)...")
    gmsh.model.mesh.generate(2)

    if MESH_OPTIMIZE:
        print(f"      Optymalizacja siatki (Netgen)...")
        gmsh.model.mesh.optimize("Netgen")

    # Statystyki
    node_count = len(gmsh.model.mesh.getNodes()[0])
    elem_types, elem_tags, _ = gmsh.model.mesh.getElements(dim=2)
    elem_count = sum(len(t) for t in elem_tags)
    print(f"      Węzły:    {node_count}")
    print(f"      Elementy: {elem_count}")

    print(f"[5/5] Eksport plików...")

    # Format Gmsh .msh (v2 ASCII – kompatybilny z większością programów)
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
    msh_file = OUTPUT_BASE + ".msh"
    gmsh.write(msh_file)
    print(f"      Zapisano: {msh_file}")

    # Format Abaqus/CalculiX .inp
    inp_file = OUTPUT_BASE + ".inp"
    gmsh.write(inp_file)
    print(f"      Zapisano: {inp_file}")

    # Format Nastran/OptiStruct .bdf
    bdf_file = OUTPUT_BASE + ".bdf"
    gmsh.write(bdf_file)
    print(f"      Zapisano: {bdf_file}")

    # Format STL (do podglądu/druku 3D)
    stl_file = OUTPUT_BASE + "_mesh.stl"
    gmsh.write(stl_file)
    print(f"      Zapisano: {stl_file}")

    print(f"\n[OK] Siatka wygenerowana pomyślnie!")
    print(f"     Rozmiar elementów: {MESH_SIZE_MIN}–{MESH_SIZE_MAX} mm")
    print(f"     Węzły:    {node_count}")
    print(f"     Elementy: {elem_count}")

    if OPEN_GUI:
        print(f"\n     Otwieranie Gmsh GUI do podglądu...")
        gmsh.fltk.run()

    gmsh.finalize()


if __name__ == "__main__":
    main()
