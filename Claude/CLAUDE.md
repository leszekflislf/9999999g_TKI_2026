# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python scientific computing workspace focused on **UNDEX (Underwater Explosion) pressure modeling**. Scripts compute and visualize peak pressure predictions from empirical formulas for free underwater explosions (TNT charges), based on Durdov & Varevac (2024), Technical Journal 18(1).

There is also a set of matplotlib tutorial scripts (`.pyw` files) demonstrating different ways to create figures and subplots.

## Running Scripts

```bash
# Run a Python script
python undex_wzory_7_18_8.py

# Run a .pyw script (Windows — no console window)
pythonw 01_fig_subplots.pyw
# or open directly from Explorer
```

**Dependencies:** `numpy`, `matplotlib`  
Install: `pip install numpy matplotlib`

## Architecture and Key Patterns

### UNDEX pressure scripts (`undex_wzory_7_18_8.py`, `05_*`, `06_*`)

**Input parameters** are defined at the top of each file in a clearly marked `INPUT PARAMETERS` block — edit `m_g` (charge mass in grams), `R_ref` (standoff distance in meters), `R_plot_max` for the plot range.

**Key physical variables:**
- `m_kg` — charge mass in kg; `cbrt_m = m_kg^(1/3)` — cube root used in all formulas
- `R0` — charge sphere radius derived from TNT density (`rho_TNT = 1630 kg/m³`)
- `scale = cbrt_m / R` — the scaled distance parameter used in all empirical formulas
- `RR0 = R / R0` — dimensionless distance ratio that determines validity zones

**Zone classification** (by `R/R0` ratio):
- Contact: ≤ 1, Very close: 1–3, Close: 3–6, Intermediate: 6–12, Far field: > 12

**Formula arrays** (`P7`–`P18`) are computed over a full distance array `R` with NaN outside each formula's valid range (using boolean masks). All results in MPa.

**`curves` list** drives all plotting: each entry is `(formula_number, P_array, color, linewidth, linestyle, legend_label)`. Formulas (11), (13), (18) are mathematically identical — this is intentional and noted in comments.

**`REDUNDANT_WITH_REF`** set excludes duplicate curves from the % deviation panel.

### Matplotlib tutorial scripts (`01_`–`04_` `.pyw`)

Each demonstrates a different approach to figure/axes creation:
- `01`: `fig, ax = plt.subplots()` — standard approach
- `02`: `plt.figure()` + `fig = plt.gcf()` — anonymous window then retrieve handle
- `03`: `fig = plt.figure()` + `fig.add_subplot()` — explicit subplot addition
- `04`: multi-panel layout (2×3 grid) with keyboard interaction (ESC to close, T to toggle panels)

All `.pyw` files attach ESC key handlers via `fig.canvas.mpl_connect('key_press_event', on_key)`.

### Close-in pressure model (`05_*`, `06_*`)

These implement the Zamyshlyayev close-in formula:
```
Pm = 38.29 * (W^(1/3) / R) * exp(±0.1086 * R/W^(1/3))
```
Note the sign convention differs between `05_` (minus) and `06_` (plus in exponent — matches the validated curve). The `06_` file compares multiple models (Zamyshlyayev, Cole, Zamyshlyayev Standard) on one plot.

## File Naming Convention

Files are numbered sequentially (`01_`, `02_`, …). The `_org` suffix (e.g., `undex_wzory_7_18_8_org.py`) marks the original unmodified version before edits.
