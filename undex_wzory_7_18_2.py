"""
UNDEX - Porównanie wzorów empirycznych (7)-(18) z artykułu Durdov & Varevac (2024)
====================================================================================
Wzory posegregowane według numeracji z artykułu, z oznaczeniami stref R/R0.
Dwie wartości W: 50 g i masa odpowiadająca głębokości 3 m jako R.

Wymagania:  pip install matplotlib numpy
Uruchomienie: python undex_wzory_7_18.py
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.gridspec import GridSpec

# ==============================================================================
#  PARAMETRY
# ==============================================================================
W_g    = 50.0    # masa TNT [g]
depth  = 3.0     # głębokość centrum wybuchu [m]  — używana jako R_ref
rho_TNT = 1630.0

W_kg = W_g / 1000.0
R0   = (3.0 * W_kg / (4.0 * np.pi * rho_TNT)) ** (1.0/3.0)

print(f"W = {W_g} g TNT  |  R0 = {R0*100:.4f} cm  |  głębokość = {depth} m")

R     = np.linspace(0.02, 4.0, 10000)
RR0   = R / R0
scale = W_kg**(1.0/3.0) / R


# ==============================================================================
#  WZORY (7)–(18)  [MPa]
#  Zgodnie z numeracją z artykułu Durdov & Varevac (2024)
# ==============================================================================

# --- Zamyshlyayev & Yakovlev (1973) ---
# (7)  6 < R/R0 < 12
P7 = np.full_like(R, np.nan)
m7 = (RR0 > 6) & (RR0 < 12)
P7[m7] = 45.6 * scale[m7]**1.00

# --- Vranješ (1973) ---
# (8)  1 < R/R0 < 5   (bliskie pole, alpha=1.92)
P8 = np.full_like(R, np.nan)
m8 = (RR0 > 1) & (RR0 < 5)
P8[m8] = 53.3 * scale[m8]**1.92

# --- Zamyshlyayev & Yakovlev (1973) ---
# (9)  12 < R/R0 < 240
P9 = np.full_like(R, np.nan)
m9 = (RR0 > 12) & (RR0 < 240)
P9[m9] = 53.3 * scale[m9]**1.13

# --- Vranješ (1973) ---
# (10)  7 < R/R0 < 1000
P10 = np.full_like(R, np.nan)
m10 = (RR0 > 7) & (RR0 < 1000)
P10[m10] = 53.3 * scale[m10]**1.13

# --- Cole (1948) ogólny ---
# (11)  ogólny wzór — bez ograniczenia zakresu
P11 = 52.39 * scale**1.13

# --- Cole (1948) korekta bąbla ---
# (12)  R0 < R < 6*R0
P12 = np.full_like(R, np.nan)
m12 = (R > R0) & (R < 6*R0)
P12[m12] = 38.29 * (W_kg**(1/3)/R[m12]) * np.exp(0.1086 * W_kg**(1/3)/R[m12])

# (12) ekstrapolacja POZA zakresem — cały zakres R bez ograniczenia
P12_extrap = 38.29 * (W_kg**(1/3)/R) * np.exp(0.1086 * W_kg**(1/3)/R)
# tylko część poza zakresem (R >= 6*R0), żeby nie dublować ważnej części
P12_extrap_only = np.full_like(R, np.nan)
P12_extrap_only[R >= 6*R0] = P12_extrap[R >= 6*R0]

# --- Cole (1948) — TNT, dalekie pole ---
# (13)  k=52.39, alpha=1.13
P13 = 52.39 * scale**1.13   # identyczny z P11

# --- Mousem / Reid (1996) ---
# (14)  k=52.12, alpha=1.18
P14 = 52.12 * scale**1.18

# --- Moradi / Rajendran & Narasimhan (2006) ---
# (15)  k=52.16, alpha=1.13
P15 = 52.16 * scale**1.13

# --- Ozarmut et al. (2019) ---
# (16)  k=52.40, alpha=1.13
P16 = 52.40 * scale**1.13

# --- Grzadziela (2011) ---
# (17)  k=52.30, alpha=1.13
P17 = 52.30 * scale**1.13

# --- Cole (1948) powtórnie jako referencja ---
# (18)  k=52.39, alpha=1.13  — ta sama wartość co (13)
P18 = 52.39 * scale**1.13


# ==============================================================================
#  DEFINICJA KRZYWYCH DO RYSOWANIA
#  format: (numer_wzoru, tablica_P, kolor, lw, styl, opis w legendzie)
# ==============================================================================
curves = [
    # --- wzory ze strefami bliskości ---
    ( 7,  P7,  '#E76F51', 1.8, '-.',          'Zamyshlyayev & Yakovlev (1973)   $6<R/R_0<12$',        'strefa pośrednia'),
    ( 8,  P8,  '#2D6A4F', 1.8, ':',           'Vranješ (1973)   $1<R/R_0<5$',                         'bliskie pole'),
    ( 9,  P9,  '#F4A261', 1.6, (0,(4,2)),     'Zamyshlyayev & Yakovlev (1973)   $12<R/R_0<240$',       'pole dalekie'),
    (10,  P10, '#52B788', 1.6, (0,(3,1,3,1)), 'Vranješ (1973)   $7<R/R_0<1000$',                      'pole dalekie'),
    (12,  P12, '#0077B6', 1.5, '--',          'Cole (1948) — korekta bąbla   $R_0<R<6R_0$',            'strefa bliska'),
    # (12) ekstrapolacja poza zakresem
    ('12e', P12_extrap_only, '#0077B6', 1.0, (0,(2,3)),  'Cole (1948) — wzór (12) ekstrapolacja poza zakres', 'ekstrapolacja'),
    # --- wzory ogólne / dalekie pole ---
    (11,  P11, '#1A3A6B', 2.4, '-',           'Cole (1948) — ogólny',                                  'dalekie pole'),
    (13,  P13, '#1A3A6B', 1.0, (0,(1,1)),     'Cole (1948)   $k=52.39,\\ \\alpha=1.13$',               'dalekie pole'),
    (14,  P14, '#9B2226', 2.0, (0,(6,2)),     'Mousem / Reid (1996)   $k=52.12,\\ \\alpha=1.18$',      'dalekie pole'),
    (15,  P15, '#6A4C93', 1.5, (0,(3,1,1,1)),'Moradi (2006)   $k=52.16,\\ \\alpha=1.13$',             'dalekie pole'),
    (16,  P16, '#B5838D', 1.5, (0,(1,2)),     'Ozarmut et al. (2019)   $k=52.40,\\ \\alpha=1.13$',     'dalekie pole'),
    (17,  P17, '#457B9D', 1.5, (0,(4,1,1,2)),'Grzadziela (2011)   $k=52.30,\\ \\alpha=1.13$',         'dalekie pole'),
    (18,  P18, '#264653', 1.0, (0,(2,2)),     'Cole (1948) ref.   $k=52.39,\\ \\alpha=1.13$',          'dalekie pole'),
]


# ==============================================================================
#  STREFY UNDEX
# ==============================================================================
zones = [
    ("Kontakt\n$R/R_0\\leq1$",         0,        R0*1,   "#E8D5D5", '#8B1A1A'),
    ("Bardzo bliskie\n$1<R/R_0<3$",    R0*1,     R0*3,   "#F5E6D0", '#A0522D'),
    ("Bliskie\n$3<R/R_0<6$",           R0*3,     R0*6,   "#FFF3CD", '#7B6B00'),
    ("Pośrednie\n$6<R/R_0<12$",        R0*6,     R0*12,  "#E8F4E8", '#2D5A1B'),
    ("Dalekie\n$R/R_0>12$",            R0*12,    4.0,    "#E8F0FB", '#1A3A6B'),
]

def draw_zones(ax, xlim, ylim_top, log=False):
    for label, x0, x1, color, tcol in zones:
        x0c, x1c = max(x0, xlim[0]), min(x1, xlim[1])
        if x1c > x0c:
            ax.axvspan(x0c, x1c, color=color, alpha=0.50, zorder=0)
    if log:
        y_lbl = 10**(np.log10(ylim_top)*0.90)
    else:
        y_lbl = ylim_top * 0.97
    for label, x0, x1, color, tcol in zones:
        xc = (max(x0, xlim[0]) + min(x1, xlim[1])) / 2
        if xlim[0] < xc < xlim[1]:
            ax.text(xc, y_lbl, label, ha='center', va='top', fontsize=7,
                    color=tcol, fontweight='bold',
                    bbox=dict(boxstyle='round,pad=0.15', fc='white',
                              alpha=0.65, ec='none'))


# ==============================================================================
#  RYSUNEK — 3 panele
# ==============================================================================
fig = plt.figure(figsize=(18, 13), facecolor='#FAFAFA')
gs  = GridSpec(2, 2, figure=fig, hspace=0.40, wspace=0.30,
               left=0.06, right=0.97, top=0.88, bottom=0.07)

ax_main = fig.add_subplot(gs[0, :])   # górny — pełny zakres log
ax_far  = fig.add_subplot(gs[1, 0])   # dolny lewy — pole dalekie liniowo
ax_pct  = fig.add_subplot(gs[1, 1])   # dolny prawy — odchylenie %

fig.suptitle(
    f'Wzory empiryczne UNDEX (7)–(18) wg Durdov & Varevac (2024)\n'
    f'$W = {W_g:.0f}$ g TNT  |  głębokość centrum wybuchu: {depth} m  |  '
    f'$R_0 = {R0*100:.4f}$ cm',
    fontsize=13, fontweight='bold'
)


# ─── Panel górny: pełny zakres, skala log ────────────────────────────────────
xlim_main = (0.02, 4.0)

for nr, P, col, lw, ls, lbl, _ in curves:
    ax_main.semilogy(R, P, color=col, lw=lw, ls=ls,
                     label=f'({nr})  {lbl}', zorder=5)

# linia pionowa R=3m (głębokość)
ax_main.axvline(depth, color='#333', lw=1.0, ls=':', alpha=0.8, zorder=6)
ax_main.text(depth+0.04, 1.2, f'$R = {depth}$ m\n(głębokość)', fontsize=8,
             color='#333', va='bottom')

# linia pionowa — granica zakresu wzoru (12): R = 6*R0
ax_main.axvline(6*R0, color='#0077B6', lw=0.8, ls=':', alpha=0.6, zorder=6)
ax_main.text(6*R0 + 0.02, 200, f'$6R_0={6*R0*100:.2f}$ cm\n(koniec zakresu\nwzoru (12))',
             fontsize=7, color='#0077B6', va='top')

# linia pozioma — ciśnienie Cole'a przy R=3m (skala log)
idx_depth = np.argmin(np.abs(R - depth))
P_cole_at_depth = P11[idx_depth]
P12_extrap_at_depth = P12_extrap[idx_depth]
ax_main.axhline(P_cole_at_depth, color='#1A3A6B', lw=0.9, ls=':', alpha=0.7, zorder=6)
ax_main.text(0.025, P_cole_at_depth * 1.12,
             f'$P_m(R={depth}\\,m) = {P_cole_at_depth:.3f}$ MPa',
             fontsize=7.5, color='#1A3A6B', va='bottom')

# adnotacja: wartość wzoru (12) ekstrapolowanego przy R=3m
ax_main.annotate(
    f'(12) ekstrapolacja\n$P_m = {P12_extrap_at_depth:.3f}$ MPa\n'
    f'(blad: {(P12_extrap_at_depth-P_cole_at_depth)/P_cole_at_depth*100:+.2f}% vs Cole)',
    xy=(depth, P12_extrap_at_depth),
    xytext=(depth + 0.35, P12_extrap_at_depth * 3.5),
    fontsize=7.5, color='#0077B6',
    arrowprops=dict(arrowstyle='->', color='#0077B6', lw=0.8),
    bbox=dict(boxstyle='round,pad=0.3', fc='white', alpha=0.85, ec='#0077B6', lw=0.6)
)

ax_main.set_xlim(*xlim_main)
ax_main.set_ylim(bottom=0.1)

ylim_main_top = ax_main.get_ylim()[1]
draw_zones(ax_main, xlim_main, ylim_main_top, log=True)

ax_main.set_xlabel('Odległość od centrum wybuchu  $R$ [m]', fontsize=11)
ax_main.set_ylabel('Ciśnienie szczytowe  $P_m$ [MPa]', fontsize=11)
ax_main.set_title('Wszystkie wzory (7)–(18) — skala logarytmiczna', fontsize=11)
ax_main.grid(True, which='both', lw=0.4, alpha=0.35)

# legenda z numerami
ax_main.legend(loc='upper right', fontsize=7.8, framealpha=0.92,
               edgecolor='#CCC', ncol=2,
               title='Nr wzoru  |  Autor / zakres', title_fontsize=8)


# ─── Panel dolny lewy: pole dalekie (R > 0.2 m), skala liniowa ───────────────
xlim_far = (0.2, 4.0)
R_far  = R[R >= 0.2]

for nr, P, col, lw, ls, lbl, strefa in curves:
    P_f = P[R >= 0.2]
    ax_far.plot(R_far, P_f, color=col, lw=lw, ls=ls,
                label=f'({nr})', zorder=5)

ax_far.axvline(depth, color='#333', lw=1.0, ls=':', alpha=0.8, zorder=6)
ax_far.text(depth+0.06, 2, f'$R={depth}$ m', fontsize=8, color='#333',
            rotation=90, va='bottom')

# granica zakresu wzoru (12)
ax_far.axvline(6*R0, color='#0077B6', lw=0.8, ls=':', alpha=0.6, zorder=6)

# linia pozioma — ciśnienie Cole'a przy R=3m
ax_far.axhline(P_cole_at_depth, color='#1A3A6B', lw=0.9, ls=':', alpha=0.7, zorder=6)
ax_far.text(0.22, P_cole_at_depth + 0.3,
            f'$P_m = {P_cole_at_depth:.3f}$ MPa',
            fontsize=7.5, color='#1A3A6B', va='bottom')

# adnotacja wzoru (12) ekstrapolacja przy R=3m
ax_far.annotate(
    f'(12) ekstrapolacja\n$P_m = {P12_extrap_at_depth:.3f}$ MPa',
    xy=(depth, P12_extrap_at_depth),
    xytext=(depth + 0.25, P12_extrap_at_depth + 8),
    fontsize=7.5, color='#0077B6',
    arrowprops=dict(arrowstyle='->', color='#0077B6', lw=0.8),
    bbox=dict(boxstyle='round,pad=0.3', fc='white', alpha=0.85, ec='#0077B6', lw=0.6)
)

ax_far.set_xlim(*xlim_far)
ax_far.set_ylim(bottom=0)

ylim_far_top = ax_far.get_ylim()[1]
draw_zones(ax_far, xlim_far, ylim_far_top, log=False)

ax_far.set_xlabel('$R$ [m]', fontsize=11)
ax_far.set_ylabel('$P_m$ [MPa]', fontsize=11)
ax_far.set_title('Zbliżenie: $R > 0.2$ m — skala liniowa\n'
                 '(widoczne rozejście krzywych w polu dalekim)', fontsize=10)
ax_far.xaxis.set_minor_locator(ticker.AutoMinorLocator())
ax_far.yaxis.set_minor_locator(ticker.AutoMinorLocator())
ax_far.grid(True, which='major', lw=0.5, alpha=0.4)
ax_far.grid(True, which='minor', lw=0.25, alpha=0.2)
ax_far.legend(fontsize=8, framealpha=0.9, edgecolor='#CCC',
              ncol=3, title='Nr wzoru', title_fontsize=8)


# ─── Panel dolny prawy: odchylenie % od wzoru (13) = Cole referencyjny ───────
# Referencja: wzór (13) = P11 = Cole ogólny
P_ref = P13

for nr, P, col, lw, ls, lbl, _ in curves:
    if nr == 13:  # referencja
        ax_pct.axhline(0, color=col, lw=2.4, ls='-',
                       label=f'({nr}) Cole (1948) = 0 %  [referencja]', zorder=6)
        continue
    with np.errstate(invalid='ignore', divide='ignore'):
        dP = np.where(np.isfinite(P) & (P_ref > 0),
                      (P - P_ref) / P_ref * 100.0,
                      np.nan)
    ax_pct.plot(R, dP, color=col, lw=lw, ls=ls,
                label=f'({nr})  {lbl.split("   ")[0]}', zorder=5)

# pasmo ±5%
ax_pct.axhspan(-5, 5, color='gray', alpha=0.07, label='Pasmo ±5%')
ax_pct.axhline( 5, color='gray', lw=0.6, ls='--', alpha=0.5)
ax_pct.axhline(-5, color='gray', lw=0.6, ls='--', alpha=0.5)

# linia R=3m
ax_pct.axvline(depth, color='#333', lw=1.0, ls=':', alpha=0.8)
ax_pct.text(depth+0.04, 48, f'R={depth}m', fontsize=8, color='#333')

# linia pozioma y=0 przy R=3m — zaznaczenie przecięcia
ax_pct.axhline(0, color='#888', lw=0.5, ls='-', alpha=0.3, zorder=1)
# marker punktu przecięcia (R=3m, dP=0) — referencja Cole'a
ax_pct.plot(depth, 0, marker='o', ms=7, color='#1A3A6B',
            zorder=8, clip_on=False,
            label=f'Punkt ref. Cole (R={depth} m, Delta=0%)')

ax_pct.set_xlim(0.02, 4.0)
ax_pct.set_ylim(-60, 60)

ylim_pct_top = 60
draw_zones(ax_pct, (0.02, 4.0), ylim_pct_top, log=False)

ax_pct.set_xlabel('$R$ [m]', fontsize=11)
ax_pct.set_ylabel('Odchylenie od wzoru (13) Cole\'a [%]', fontsize=11)
ax_pct.set_title('Odchylenie procentowe względem wzoru (13)\n'
                 '(+) wyższe ciśnienie niż Cole,  (−) niższe', fontsize=10)
ax_pct.xaxis.set_minor_locator(ticker.AutoMinorLocator())
ax_pct.grid(True, which='major', lw=0.5, alpha=0.4)
ax_pct.grid(True, which='minor', lw=0.25, alpha=0.2)
ax_pct.legend(fontsize=7.5, framealpha=0.90, edgecolor='#CCC',
              loc='lower right', ncol=1)


# ==============================================================================
#  TABELA W KONSOLI — wartości przy R = 3 m (głębokość)
# ==============================================================================
print(f"\nCiśnienie szczytowe przy R = {depth} m (głębokość centrum wybuchu):")
print(f"{'Nr':>4}  {'Autor':<40}  {'Pm [MPa]':>10}  {'Δ od (13) [%]':>14}")
print("-" * 75)
idx3 = np.argmin(np.abs(R - depth))
P13_at3 = P13[idx3]
for nr, P, col, lw, ls, lbl, strefa in curves:
    v = P[idx3]
    if np.isnan(v):
        print(f"({nr:>2})  {lbl.split('   ')[0]:<40}  {'— (poza zakresem)':>10}")
    else:
        delta = (v - P13_at3) / P13_at3 * 100.0
        print(f"({nr:>2})  {lbl.split('   ')[0]:<40}  {v:10.4f}  {delta:+14.2f}%")


# ==============================================================================
#  ZAPIS
# ==============================================================================
output = 'undex_wzory_7_18.png'
plt.savefig(output, dpi=160, bbox_inches='tight', facecolor='#FAFAFA')
print(f"\nWykres zapisany: {output}")
plt.show()
