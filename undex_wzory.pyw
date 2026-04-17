"""
UNDEX - Porównanie empirycznych wzorów na ciśnienie szczytowe
=============================================================
Autorzy wzorów: Cole (1948), Zamyshlyayev & Yakovlev (1973),
                Vranješ (1973), Mousem/Reid (1996),
                Moradi (2006), Ozarmut et al. (2019), Grzadziela (2011)
Źródło: Durdov & Varevac (2024), Technical Journal 18(1), 81-86

Wymagania:
    pip install matplotlib numpy

Uruchomienie:
    python undex_pressure_plot.py
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import warnings
warnings.filterwarnings('ignore')

# ==============================================================================
#  PARAMETRY — możesz tu zmieniać wartości
# ==============================================================================
W_g    = 50.0    # masa ładunku TNT [g]
depth  = 3.0     # głębokość centrum wybuchu [m]
R_min  = 0.05    # minimalna odległość wykresu [m]
R_max  = 2.5     # maksymalna odległość wykresu [m]

# Stałe materiałowe TNT
rho_TNT = 1630.0  # gęstość TNT [kg/m³]  (1.63 g/cm³)
# ==============================================================================

# Przeliczenia
W_kg = W_g / 1000.0
V_charge = W_kg / rho_TNT
R0 = (3.0 * V_charge / (4.0 * np.pi)) ** (1.0 / 3.0)   # promień kuli [m]

print("=" * 55)
print(f"  Masa ładunku    : W  = {W_g:.1f} g TNT")
print(f"  Promień kuli    : R0 = {R0*100:.4f} cm  ({R0:.6f} m)")
print(f"  Głębokość       : h  = {depth} m")
print(f"  Zakres wykresu  : {R_min} – {R_max} m")
print("=" * 55)

# Siatka odległości
R   = np.linspace(R_min, R_max, 5000)
RR0 = R / R0                          # bezwymiarowa odległość R/R0

# Skala Cole'a: (W^1/3 / R),  W w kg
scale = W_kg ** (1.0 / 3.0) / R


# ==============================================================================
#  WZORY EMPIRYCZNE  [wynik w MPa]
# ==============================================================================

# 1. Cole (1948) — wzór ogólny, dalekie pole
P_cole = 52.39 * scale ** 1.13

# 2. Cole (1948) — korekta bąbla gazowego, R0 < R < 6*R0
P_cole_bubble = np.full_like(R, np.nan)
mask_bubble = (R > R0) & (R < 6 * R0)
P_cole_bubble[mask_bubble] = (
    38.29
    * (W_kg ** (1.0 / 3.0) / R[mask_bubble])
    * np.exp(0.1086 * W_kg ** (1.0 / 3.0) / R[mask_bubble])
)

# 3. Zamyshlyayev & Yakovlev (1973)
#      6  < R/R0 < 12   →  alpha = 1.00
#      12 < R/R0 < 240  →  alpha = 1.13
P_zam = np.full_like(R, np.nan)
P_zam[(RR0 > 6)  & (RR0 < 12)]  = 45.6 * scale[(RR0 > 6)  & (RR0 < 12)]  ** 1.00
P_zam[(RR0 > 12) & (RR0 < 240)] = 53.3 * scale[(RR0 > 12) & (RR0 < 240)] ** 1.13

# 4. Vranješ (1973)
#      1 < R/R0 < 5     →  alpha = 1.92  (pole bardzo bliskie)
#      7 < R/R0 < 1000  →  alpha = 1.13  (pole dalekie)
P_vran = np.full_like(R, np.nan)
P_vran[(RR0 > 1) & (RR0 < 5)]    = 53.3 * scale[(RR0 > 1) & (RR0 < 5)]    ** 1.92
P_vran[(RR0 > 7) & (RR0 < 1000)] = 53.3 * scale[(RR0 > 7) & (RR0 < 1000)] ** 1.13

# 5. Mousem / Reid (1996) — odmienny wykładnik alpha = 1.18
P_mousem = 52.12 * scale ** 1.18

# 6. Moradi / Rajendran & Narasimhan (2006)
P_moradi = 52.16 * scale ** 1.13

# 7. Ozarmut et al. (2019)
P_ozarmut = 52.40 * scale ** 1.13

# 8. Grzadziela (2011)
P_grzad = 52.30 * scale ** 1.13


# ==============================================================================
#  STREFY UNDEX  (granice w metrach)
# ==============================================================================
zones = [
    ("Kontakt\n$R/R_0 \\leq 1$",      0,        R0 * 1,   "#E8D5D5"),
    ("Bardzo bliskie\n$1 < R/R_0 < 3$", R0 * 1,  R0 * 3,  "#F5E6D0"),
    ("Bliskie\n$3 < R/R_0 < 6$",       R0 * 3,  R0 * 6,   "#FFF3CD"),
    ("Pośrednie\n$6 < R/R_0 < 12$",    R0 * 6,  R0 * 12,  "#E8F4E8"),
    ("Dalekie\n$R/R_0 > 12$",          R0 * 12, R_max,    "#E8F0FB"),
]
zone_text_colors = ['#8B1A1A', '#A0522D', '#7B6B00', '#2D5A1B', '#1A3A6B']


# ==============================================================================
#  STYLE LINII
# ==============================================================================
plots = [
    (P_cole,        '#1A3A6B', 2.2, '-',            'Cole (1948) — ogólny'),
    (P_cole_bubble, '#0077B6', 1.6, '--',           'Cole (1948) — korekta bąbla'),
    (P_zam,         '#E76F51', 1.6, '-.',           'Zamyshlyayev & Yakovlev (1973)'),
    (P_vran,        '#2D6A4F', 1.6, ':',            'Vranješ (1973)'),
    (P_mousem,      '#9B2226', 1.4, (0, (5, 2)),    'Mousem / Reid (1996)'),
    (P_moradi,      '#6A4C93', 1.4, (0,(3,1,1,1)), 'Moradi (2006)'),
    (P_ozarmut,     '#B5838D', 1.2, (0, (1, 1)),    'Ozarmut et al. (2019)'),
    (P_grzad,       '#457B9D', 1.2, (0,(4,2,1,2)), 'Grzadziela (2011)'),
]


# ==============================================================================
#  RYSOWANIE
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7),
                                gridspec_kw={'width_ratios': [1.6, 1]})
fig.patch.set_facecolor('#FAFAFA')
fig.suptitle(
    f'Porównanie empirycznych wyrażeń na ciśnienie szczytowe UNDEX\n'
    f'$W = {W_g:.0f}$ g TNT  |  głębokość centrum wybuchu: {depth} m  |  '
    f'$R_0 = {R0*100:.4f}$ cm',
    fontsize=12, fontweight='bold', y=1.01
)


def draw_zones_and_labels(ax, log=False):
    """Rysuje tła stref i etykiety na górze."""
    ax.set_facecolor('#FAFAFA')
    for label, x0, x1, color in zones:
        x0c = max(x0, R_min)
        x1c = min(x1, R_max)
        if x1c > x0c:
            ax.axvspan(x0c, x1c, color=color, alpha=0.55, zorder=0)

    # pionowa linia R0
    ax.axvline(R0, color='#444', lw=0.9, ls='--', alpha=0.7, zorder=1)

    # etykiety stref
    ylim = ax.get_ylim()
    if log:
        y_lbl = 10 ** (np.log10(ylim[1]) * 0.93)
    else:
        y_lbl = ylim[1] * 0.96

    for i, (label, x0, x1, _) in enumerate(zones):
        xc = (max(x0, R_min) + min(x1, R_max)) / 2
        if R_min < xc < R_max:
            ax.text(xc, y_lbl, label,
                    ha='center', va='top', fontsize=7.5,
                    color=zone_text_colors[i], fontweight='bold',
                    bbox=dict(boxstyle='round,pad=0.18', fc='white',
                              alpha=0.65, ec='none'))


# ── lewy: skala liniowa ──────────────────────────────────────────────────────
for P, col, lw, ls, lbl in plots:
    ax1.plot(R, P, color=col, lw=lw, ls=ls, label=lbl, zorder=5)

ax1.set_xlim(R_min, R_max)
ax1.set_ylim(bottom=0)
ax1.set_xlabel('Odległość od centrum wybuchu  $R$ [m]', fontsize=11)
ax1.set_ylabel('Ciśnienie szczytowe  $P_m$ [MPa]', fontsize=11)
ax1.set_title('Skala liniowa', fontsize=11)
ax1.xaxis.set_minor_locator(ticker.AutoMinorLocator())
ax1.yaxis.set_minor_locator(ticker.AutoMinorLocator())
ax1.grid(True, which='major', lw=0.5, alpha=0.4)
ax1.grid(True, which='minor', lw=0.25, alpha=0.2)
ax1.legend(loc='upper right', fontsize=8.5, framealpha=0.88,
           edgecolor='#CCC', ncol=1)
draw_zones_and_labels(ax1, log=False)

# adnotacja R0
ax1.text(R0 + R_max * 0.008, ax1.get_ylim()[1] * 0.55,
         f'$R_0 = {R0*100:.4f}$ cm',
         fontsize=8, color='#444', rotation=90, va='center')

# ── prawy: skala logarytmiczna ───────────────────────────────────────────────
for P, col, lw, ls, lbl in plots:
    ax2.semilogy(R, P, color=col, lw=lw, ls=ls, zorder=5)

ax2.set_xlim(R_min, R_max)
ax2.set_xlabel('Odległość  $R$ [m]', fontsize=11)
ax2.set_ylabel('$P_m$ [MPa]  —  skala logarytmiczna', fontsize=11)
ax2.set_title('Skala logarytmiczna\n(widoczne różnice w polu dalekim)',
              fontsize=11)
ax2.grid(True, which='major', lw=0.5, alpha=0.4)
ax2.grid(True, which='minor', lw=0.25, alpha=0.2)
draw_zones_and_labels(ax2, log=True)

ax2.text(R0 + R_max * 0.008, np.nanmin(P_cole[P_cole > 0]) * 3,
         f'$R_0 = {R0*100:.4f}$ cm',
         fontsize=8, color='#444', rotation=90, va='center')

plt.tight_layout()

# ==============================================================================
#  ZAPIS  (i wyświetlenie)
# ==============================================================================
output_file = 'undex_pressure_50g_3m.png'
plt.savefig(output_file, dpi=180, bbox_inches='tight', facecolor='#FAFAFA')
print(f"\nWykres zapisany jako: {output_file}")
plt.show()