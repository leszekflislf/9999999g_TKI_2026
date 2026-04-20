# UNDEX Pressure Modeling Scripts

Python scripts for empirical peak-pressure calculations and plots for free underwater explosions (UNDEX), based on formulas discussed in the article workspace.

## Main Files

- `undex_wzory_8_17.py` - comparison of empirical formulas (8)-(17)
- `undex_wzory_7_18_8.py` - earlier comparison script
- `05_Pressure_10_GEMINI_closein.py` - close-in pressure model
- `06_Pressure_10_GEMINI_closein.py` - close-in comparison plot
- `01_fig_subplots.pyw` to `04_fig_figure.pyw` - matplotlib figure examples

## Requirements

Install dependencies with:

```bash
pip install -r requirements.txt
```

Required packages:

- `numpy`
- `matplotlib`

## Run

Example:

```bash
python undex_wzory_8_17.py
```

On Windows, `.pyw` files can also be started with:

```bash
pythonw 01_fig_subplots.pyw
```

## Input Parameters

In the UNDEX scripts, the main editable parameters are defined near the top of each file:

- `m_g` - charge mass in grams
- `R_ref` - reference standoff distance in meters
- `R_plot_max` - maximum plot range in meters

## Output

The scripts generate pressure plots and, in selected cases, save figures such as:

- `undex_empirical_formulas.pdf`

## Code Availability

If this repository is cited in an article, it is recommended to reference the repository URL and preferably a specific tagged version or commit corresponding to the published results.
