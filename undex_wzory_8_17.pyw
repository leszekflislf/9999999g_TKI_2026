"""
Comparison of Empirical Peak Pressure Expressions for Free Underwater Explosion
================================================================================
Formulas (8)–(17) according to:
    Flis, L. & Tsutsui, K. (2025). Numerical Simulation of a Close-Proximity
    Underwater Explosion with Experimental Verification.
    Bulletin of the Polish Academy of Sciences – Technical Sciences.
    DOI: 10.24425/bpasts.2025.xxxxxx

Notation convention:
    m   — explosive charge mass [kg]  (TNT)
    ∛m  — cube root of charge mass    (cbrt(m) in code)
    R   — standoff distance [m]
    R0  — charge sphere radius [m]    ← formula (7) in article
    p_max  — peak pressure [MPa]
    Kp  — pressure coefficient
    Ap  — scaling exponent

All empirical formulas use the scaled distance parameter:
    scale = ∛m / R  =  cbrt(m) / R

Zone classification (R/R0 ratio):
    Contact zone          R/R0 <= 1
    Very close proximity  1  < R/R0 < 3
    Close proximity       3  < R/R0 < 6
    Intermediate field    6  < R/R0 < 12
    Far field             R/R0 > 12

Requirements:  pip install matplotlib numpy
Run:           python undex_wzory_8_17.py
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.gridspec import GridSpec

# ==============================================================================
#  INPUT PARAMETERS  — edit here
# ==============================================================================
m_g    = 75.0    # charge mass [g]
R_ref  = 3.0     # standoff distance used as reference point [m]
                 # (assumes measurement point is directly above the charge at this distance)
R_plot_max = 4.0 # maximum plot range [m]

# TNT material constants
rho_TNT = 1630.0  # TNT density [kg/m³]  (1.63 g/cm³)
# ==============================================================================

# Derived quantities
m_kg = m_g / 1000.0                                          # mass [kg]
cbrt_m = m_kg ** (1.0 / 3.0)                                 # ∛m  [kg^(1/3)]
R0 = (3.0 * m_kg / (4.0 * np.pi * rho_TNT)) ** (1.0 / 3.0) # charge radius [m]

print("=" * 60)
print(f"  Charge mass   : m  = {m_g:.1f} g TNT")
print(f"  Cube root     : ∛m = {cbrt_m:.6f} kg^(1/3)")
print(f"  Charge radius : R0 = {R0*100:.4f} cm  ({R0:.6f} m)")
print(f"  Reference R   : {R_ref} m  →  R/R0 = {R_ref/R0:.1f}")
print("=" * 60)

# Distance array and scaled distance parameter
R     = np.linspace(0.02, R_plot_max, 10000)
RR0   = R / R0
scale = cbrt_m / R    # scaled distance parameter:  ∛m / R


# ==============================================================================
#  EMPIRICAL FORMULAS (8)–(17)   [result in MPa]
#  Ordered by formula number from Flis & Tsutsui (2025)
#  Formula (7) in article = R0 definition (above)
# ==============================================================================

# (8)  Vranješ (1973) — very close proximity
#      p_max = 53.3 * (∛m/R)^1.92    valid:  1 < R/R0 < 5
P8 = np.full_like(R, np.nan)
mask8 = (RR0 > 1) & (RR0 < 5)
P8[mask8] = 53.3 * scale[mask8] ** 1.92

# (9)  Cole (1948) — close proximity, bubble-correction exponential term
#      p_max = 38.29 * (∛m/R) * exp(+0.1086 * ∛m/R)
#      valid:  R0 < R < 6*R0
#      Note: cited after Durdov & Varevac [27]; not identified directly in Cole [2]
P9 = np.full_like(R, np.nan)
mask9 = (R > R0) & (R < 6 * R0)
P9[mask9] = 38.29 * (cbrt_m / R[mask9]) * np.exp(0.1086 * cbrt_m / R[mask9])

# (9e) Formula (9) extrapolated BEYOND its valid range — for illustration only
#      Shows convergence towards Cole as R >> R0
P9_extrap_full = 38.29 * (cbrt_m / R) * np.exp(0.1086 * cbrt_m / R)
P9_extrap_only = np.full_like(R, np.nan)
P9_extrap_only[R >= 6 * R0] = P9_extrap_full[R >= 6 * R0]

# (10) Zamyshlyayev & Yakovlev (1973) — intermediate field
#      p_max = 45 * (∛m/R)^1.5    valid:  6 < R/R0 < 12
#      Original: Zamyshlyaev & Yakovlev (1973), eq. (5.48): 450 kG/cm^2 * (∛G/r)^1.5.
#      (Was 45.6 * (∛m/R)^1.00, copied without the exponent via Durdov 2024.)
P10 = np.full_like(R, np.nan)
mask10 = (RR0 > 6) & (RR0 < 12)
P10[mask10] = 45.0 * scale[mask10] ** 1.5

# (11) Zamyshlyayev & Yakovlev (1973) — far field
#      p_max = 53.3 * (∛m/R)^1.13    valid:  12 < R/R0 < 240
P11 = np.full_like(R, np.nan)
mask11 = (RR0 > 12) & (RR0 < 240)
P11[mask11] = 53.3 * scale[mask11] ** 1.13

# (12) Vranješ (1973) — far field (extended range)
#      p_max = 53.3 * (∛m/R)^1.13    valid:  7 < R/R0 < 1000
P12 = np.full_like(R, np.nan)
mask12 = (RR0 > 7) & (RR0 < 1000)
P12[mask12] = 53.3 * scale[mask12] ** 1.13

# (13) Cole (1948) — TNT specific  [REFERENCE]
#      p_max = 52.39 * (∛m/R)^1.13      Kp = 52.39, Ap = 1.13
P13 = 52.39 * scale ** 1.13

# (14) Reid (1996)
#      p_max = 52.12 * (∛m/R)^1.18      Kp = 52.12, Ap = 1.18  ← unique exponent
P14 = 52.12 * scale ** 1.18

# (15) Moradi / Rajendran & Narasimhan (2006)
#      p_max = 52.16 * (∛m/R)^1.13      Kp = 52.16, Ap = 1.13
P15 = 52.16 * scale ** 1.13

# (16) Grządziela (2011)
#      p_max = 52.30 * (∛m/R)^1.13      Kp = 52.30, Ap = 1.13
P16 = 52.30 * scale ** 1.13

# (17) Ozarmut et al. (2019)
#      p_max = 52.40 * (∛m/R)^1.13      Kp = 52.40, Ap = 1.13
P17 = 52.40 * scale ** 1.13


# ==============================================================================
#  CURVE DEFINITIONS
#  format: (formula_number, P_array, color, linewidth, linestyle, legend_label)
# ==============================================================================
curves = [
    # --- zone-dependent formulas ---
    ('8',   P8,             '#2D6A4F', 1.8, ':',            'Vranješ (1973)   $1 < R/R_0 < 5$'),
    ('9',   P9,             '#0077B6', 1.5, '--',           'Cole (1948) — exponential term   $R_0 < R < 6R_0$'),
    ('9e',  P9_extrap_only, '#0077B6', 1.0, (0,(2,3)),      'Cole (1948) — Eq.(9) extrapolated beyond range'),
    ('10',  P10,            '#E76F51', 1.8, '-.',           'Zamyshlyayev & Yakovlev (1973)   $6 < R/R_0 < 12$'),
    ('11',  P11,            '#F4A261', 1.6, (0,(4,2)),      'Zamyshlyayev & Yakovlev (1973)   $12 < R/R_0 < 240$'),
    ('12',  P12,            '#52B788', 1.6, (0,(3,1,3,1)),  'Vranješ (1973)   $7 < R/R_0 < 1000$'),
    # --- general / far-field formulas ---
    ('13',  P13,            '#1A3A6B', 2.4, '-',            r'Cole (1948)   $K_{\mathrm{p}}=52.39,\ A_{\mathrm{p}}=1.13$   [reference]'),
    ('14',  P14,            '#9B2226', 2.0, (0,(6,2)),      r'Reid (1996)   $K_{\mathrm{p}}=52.12,\ A_{\mathrm{p}}=1.18$'),
    ('15',  P15,            '#6A4C93', 1.5, (0,(3,1,1,1)),  r'Moradi (2018)   $K_{\mathrm{p}}=52.16,\ A_{\mathrm{p}}=1.13$'),
    ('16',  P16,            '#457B9D', 1.5, (0,(4,1,1,2)),  r'Grządziela (2011)   $K_{\mathrm{p}}=52.30,\ A_{\mathrm{p}}=1.13$'),
    ('17',  P17,            '#B5838D', 1.5, (0,(1,2)),      r'Ozarmut et al. (2019)   $K_{\mathrm{p}}=52.40,\ A_{\mathrm{p}}=1.13$'),
]

# Brak duplikatów w nowej numeracji
REDUNDANT_WITH_REF = set()


# ==============================================================================
#  UNDEX ZONE BANDS
# ==============================================================================
zones = [
    ("Contact\n$R/R_0 \\leq 1$",          0,       R0*1,    "#E8D5D5", '#8B1A1A'),
    ("Very close\n$1 < R/R_0 < 3$",       R0*1,    R0*3,    "#F5E6D0", '#A0522D'),
    ("Close\n$3 < R/R_0 < 6$",            R0*3,    R0*6,    "#FFF3CD", '#7B6B00'),
    ("Intermediate\n$6 < R/R_0 < 12$",    R0*6,    R0*12,   "#E8F4E8", '#2D5A1B'),
    ("Far field\n$R/R_0 > 12$",           R0*12,   R_plot_max, "#E8F0FB", '#1A3A6B'),
]

# def draw_zones(ax, xlim, ylim_top, zones, log=False):
def draw_zones(ax, xlim, ylim_top, zones, log=False,  x_offset=0.075,  x_scale=1.1,
               contact_y=None, contact_x_offset=None,
               intermediate_y=None, intermediate_x_offset=None,
               far_field_y=None, far_field_x_offset=None):
    """Draw UNDEX zone background bands and staggered labels (near bottom)."""
    # Stagger labels vertically — placed near BOTTOM to avoid legend overlap
    # 4 alternating levels going upward from the bottom
    if log:
        log_bot = np.log10(max(ax.get_ylim()[0], 1e-3))
        log_top = np.log10(ylim_top)
        span    = log_top - log_bot
        y_levels = [
            10 ** (log_bot + span * 0.10),
            10 ** (log_bot + span * 0.20),
            10 ** (log_bot + span * 0.30),
            10 ** (log_bot + span * 0.40),
        ]
    else:
        y_levels = [
            ylim_top * 0.20,
            ylim_top * 0.40,
            ylim_top * 0.60,
            ylim_top * 0.70,
        ]

    level_idx = 0
    for label, x0, x1, color, tcol in zones:
        x0c = max(x0, xlim[0])
        x1c = min(x1, xlim[1])
        if x1c > x0c:
            ax.axvspan(x0c, x1c, color=color, alpha=0.50, zorder=0)
        xc = (x0c + x1c) / 2
        # xc = xlim[0] + (((x0c + x1c) / 2) - xlim[0]) * x_scale + x_offset            
        if xlim[0] < xc < xlim[1]:
            x_pos = xc + x_offset
            y_pos = y_levels[level_idx % len(y_levels)]

            if label.startswith("Contact"):
                if contact_y is not None:
                    y_pos = contact_y
                if contact_x_offset is not None:
                    x_pos = xc + contact_x_offset
            if label.startswith("Intermediate"):
                if intermediate_y is not None:
                    y_pos = intermediate_y
                if intermediate_x_offset is not None:
                    x_pos = xc + intermediate_x_offset
            if label.startswith("Far field"):
                if far_field_y is not None:
                    y_pos = far_field_y
                if far_field_x_offset is not None:
                    x_pos = xc + far_field_x_offset
            # ax.text(xc, y_pos, label,
            ax.text(x_pos, y_pos, label,
                    ha='center', va='bottom', fontsize=7,
                    color=tcol, fontweight='bold',
                    bbox=dict(boxstyle='round,pad=0.18', fc='white',
                              alpha=0.82, ec=tcol, lw=0.5),
                    zorder=4)
            level_idx += 1


# ==============================================================================
#  FIGURE LAYOUT  — 3 panels
# ==============================================================================
# fig = plt.figure(figsize=(18, 13), facecolor='#FAFAFA')
fig = plt.figure(figsize=(18, 13), facecolor='white')
gs  = GridSpec(2, 2, figure=fig, hspace=0.25, wspace=0.30,
               left=0.06, right=0.97, top=0.98, bottom=0.07)  # 2026-12-05: bylo top=0.88 (miejsce na usuniety tytul)

ax_main = fig.add_subplot(gs[0, :])   # top:          full range, log scale
ax_far  = fig.add_subplot(gs[1, 0])   # bottom-left:  far field, linear scale
ax_pct  = fig.add_subplot(gs[1, 1])   # bottom-right: deviation from Cole (13)

# 2026-12-05: tytul usuniety - dubluje podpis rysunku w pracy (mniej miejsca)
# fig.suptitle(
#     f'Empirical Peak Pressure Expressions for Free UNDEX — Formulas (8)–(17)\n'
#     f'$m = {m_g:.0f}$ g TNT   |   '
#     rf'Reference distance: $R_{{\mathrm{{ref}}}} = {R_ref}$ m   |   '
#     f'$R_0 = {R0*100:.4f}$ cm  [formula (7)]',
#     fontsize=12
# )

# Reference values at R = R_ref
idx_R_ref       = np.argmin(np.abs(R - R_ref))
P_cole_at_R_ref = P13[idx_R_ref]           # Cole (13) at R = R_ref
P9_at_R_ref     = P9_extrap_full[idx_R_ref]   # Eq.(9) extrapolated at R = R_ref

# ─── TOP PANEL: full range, logarithmic scale ─────────────────────────────────
# ─── TOP PANEL: full range, logarithmic scale ─────────────────────────────────
# ─── TOP PANEL: full range, logarithmic scale ─────────────────────────────────
xlim_main = (0.02, R_plot_max)

for nr, P, col, lw, ls, lbl in curves:
    ax_main.semilogy(R, P, color=col, lw=lw, ls=ls,
                     label=f'({nr})  {lbl}', zorder=5)

# Vertical line: R = R_ref (reference standoff distance)
ax_main.axvline(R_ref, color='#333', lw=1.0, ls=':', alpha=0.8, zorder=6)
ax_main.text(R_ref + 0.04, 0.15,
             f'$R_{{\\mathrm{{ref}}}} = {R_ref}$ m',
             fontsize=8, color='#333', va='bottom')

# Vertical line: R = 6*R0 (validity boundary of formula 12)
ax_main.axvline(6 * R0, color='#0077B6', lw=0.8, ls=':', alpha=0.6, zorder=6)
ax_main.text(6 * R0 + 0.12, 250,
             f'$6R_0 = {6*R0*100:.2f}$ cm\n(Eq.(9) validity limit)',
             fontsize=7, color='#0077B6', va='top')

# Horizontal line: Cole pressure at R = R_ref
ax_main.axhline(P_cole_at_R_ref, color='#1A3A6B', lw=0.9, ls=':', alpha=0.7, zorder=6)
ax_main.text(0.425, P_cole_at_R_ref * 1.12,
             f'$p_{{\\max}}(R={R_ref}\\,\\mathrm{{m}}) = {P_cole_at_R_ref:.3f}$ MPa  [Cole ref.]',
             fontsize=7.5, color='#1A3A6B', va='bottom')

# Annotation: Eq.(9) extrapolated value at R = R_ref
ax_main.annotate(
    f'Eq.(9) extrapolation\n'
    f'$p_{{\\max}} = {P9_at_R_ref:.3f}$ MPa\n'
    f'(error: {(P9_at_R_ref - P_cole_at_R_ref)/P_cole_at_R_ref*100:+.2f}% vs Cole)',
    xy=(R_ref, P9_at_R_ref),
    xytext=(xlim_main[1] * 0.80, P9_at_R_ref * 3.5),
    fontsize=7.5, color='#0077B6',
    arrowprops=dict(arrowstyle='->', color='#0077B6', lw=0.8),
    bbox=dict(boxstyle='round,pad=0.3', fc='white', alpha=0.85, ec='#0077B6', lw=0.6)
)

ax_main.set_xlim(*xlim_main)
ax_main.set_ylim(bottom=0.1)
ylim_main_top = ax_main.get_ylim()[1]
draw_zones(ax_main, xlim_main, ylim_main_top, zones, log=True,
           x_offset=0.075,  x_scale=1.1,
           contact_y=1.6, contact_x_offset=0.075,
           intermediate_y=15.0, intermediate_x_offset=0.05,
           far_field_y=1.0, far_field_x_offset=-0.7)

ax_main.set_xlabel(r'$R$, m', fontsize=11)
ax_main.set_ylabel(r'$p_{max}$, MPa', fontsize=11)
# 2026-12-05: tytul panelu usuniety (opis w podpisie i tekscie pracy)
# ax_main.set_title('All formulas (8)–(17) — logarithmic scale', fontsize=11)
ax_main.grid(True, which='both', lw=0.4, alpha=0.35)
ax_main.legend(loc='upper right', fontsize=7.8, framealpha=0.0,
               edgecolor='none', ncol=2,
               title='Formula No.  |  Author / valid range', title_fontsize=8)


# ─── BOTTOM-LEFT PANEL: wider range to show zone transitions ──────────────────
# ─── BOTTOM-LEFT PANEL: wider range to show zone transitions ──────────────────
# ─── BOTTOM-LEFT PANEL: wider range to show zone transitions ──────────────────
# Start from R_min_far to include zone colour transitions
R_min_far = R0 * 1    # start from contact/very-close boundary to show all zone transitions
xlim_far  = (R_min_far, R_plot_max)
R_far     = R[R >= R_min_far]

for nr, P, col, lw, ls, lbl in curves:
    ax_far.plot(R_far, P[R >= R_min_far], color=col, lw=lw, ls=ls,
                label=f'({nr})  {lbl.split("   ")[0]}', zorder=5)

ax_far.set_xlim(*xlim_far)
ax_far.set_ylim(bottom=0)
ylim_far_top = ax_far.get_ylim()[1]

# Draw zones FIRST (before other elements, low zorder)
draw_zones(ax_far, xlim_far, ylim_far_top, zones, log=False,
           x_offset=0.2,  x_scale=0.01,
           contact_y=ylim_far_top * 0.20, contact_x_offset=0.2,
           intermediate_y=ylim_far_top * 0.55, intermediate_x_offset=0.25,
           far_field_y=ylim_far_top * 0.08, far_field_x_offset=0.2)


# Vertical lines
ax_far.axvline(R_ref, color='#333', lw=1.0, ls=':', alpha=0.8, zorder=6)
ax_far.text(R_ref + 0.04, ylim_far_top * 0.55, f'$R_{{\\mathrm{{ref}}}}={R_ref}$ m',
            fontsize=8, color='#333', rotation=90, va='center')
ax_far.axvline(6 * R0, color='#0077B6', lw=0.8, ls=':', alpha=0.6, zorder=6)

# Horizontal line: Cole pressure at R = R_ref
ax_far.axhline(P_cole_at_R_ref, color='#1A3A6B', lw=0.9, ls=':', alpha=0.7, zorder=6)
ax_far.text(R_min_far + 0.3, P_cole_at_R_ref + 80,
            f'$p_{{\\max}} = {P_cole_at_R_ref:.3f}$ MPa',
            fontsize=7.5, color='#1A3A6B', va='bottom')


# Annotation: Eq.(9) extrapolated at R = R_ref
ax_far.annotate(
    f'Eq.(9) extrap.\n$p_{{\\max}} = {P9_at_R_ref:.3f}$ MPa',
    xy=(R_ref, P9_at_R_ref),
    xytext=(R_ref + 0.25, P9_at_R_ref + 800),
    fontsize=7.5, color='#0077B6',
    arrowprops=dict(arrowstyle='->', color='#0077B6', lw=0.8),
    bbox=dict(boxstyle='round,pad=0.3', fc='white', alpha=0.85, ec='#0077B6', lw=0.6)
)

# Secondary X axis showing R/R0
ax_far2 = ax_far.twiny()
ax_far2.set_xlim(xlim_far[0] / R0, xlim_far[1] / R0)
ax_far2.set_xlabel('$R/R_0$', fontsize=9, color='#555')
ax_far2.tick_params(axis='x', labelsize=8, colors='#555')
# show a few round R/R0 ticks within the actual axis range
rr0_lo = xlim_far[0] / R0
rr0_hi = xlim_far[1] / R0
rr0_candidates = [1, 2, 3, 5, 10, 20, 50, 100, 200, 500, 1000]
rr0_ticks = [t for t in rr0_candidates if rr0_lo < t < rr0_hi]
ax_far2.set_xticks(rr0_ticks)

ax_far.set_xlabel(r'$R$, m', fontsize=11)
ax_far.set_ylabel(r'$p_{max}$, MPa', fontsize=11)
# ax_far.set_title('Detail: zone transitions — linear scale\n'
#                  '(divergence of curves in far field)', fontsize=10)
ax_far.xaxis.set_minor_locator(ticker.AutoMinorLocator())
ax_far.yaxis.set_minor_locator(ticker.AutoMinorLocator())
ax_far.grid(True, which='major', lw=0.5, alpha=0.4)
ax_far.grid(True, which='minor', lw=0.25, alpha=0.2)
ax_far.legend(fontsize=7.8, framealpha=0.0, edgecolor='none',
              ncol=2, title='Formula No.  |  Author / valid range', title_fontsize=8)


# ─── BOTTOM-RIGHT PANEL: percentage deviation from Cole (13) ──────────────────
# ─── BOTTOM-RIGHT PANEL: percentage deviation from Cole (13) ──────────────────
# ─── BOTTOM-RIGHT PANEL: percentage deviation from Cole (13) ──────────────────
# Formulas (11) and (18) are identical to reference (13) → excluded (deviation = 0%)
P_ref = P13   # reference: formula (13) = Cole (1948), Kp=52.39, Ap=1.13

for nr, P, col, lw, ls, lbl in curves:
    short_lbl = lbl.split('   ')[0]

    # Reference line: formula (13)
    if nr == '13':
        ax_pct.axhline(0, color=col, lw=2.4, ls='-',
                       label=f'({nr}) Cole (1948) = 0 %  [reference]', zorder=6)
        continue

    # Skip (11) and (18) — mathematically identical to (13), deviation always 0%
    if nr in REDUNDANT_WITH_REF:
        continue

    with np.errstate(invalid='ignore', divide='ignore'):
        dP = np.where(np.isfinite(P) & (P_ref > 0),
                      (P - P_ref) / P_ref * 100.0,
                      np.nan)
    ax_pct.plot(R, dP, color=col, lw=lw, ls=ls,
                label=f'({nr})  {short_lbl}', zorder=5)

# ±5% band
ax_pct.axhspan(-5, 5, color='gray', alpha=0.07, label='±5% band')
ax_pct.axhline( 5, color='gray', lw=0.6, ls='--', alpha=0.5)
ax_pct.axhline(-5, color='gray', lw=0.6, ls='--', alpha=0.5)

# Vertical line R = R_ref
ax_pct.axvline(R_ref, color='#333', lw=1.0, ls=':', alpha=0.8)
ax_pct.text(R_ref + 0.04, 48, f'$R_{{\\mathrm{{ref}}}} = {R_ref}$ m', fontsize=8, color='#333')

# Horizontal line y = 0 and reference marker
ax_pct.axhline(0, color='#888', lw=0.5, ls='-', alpha=0.3, zorder=1)
ax_pct.plot(R_ref, 0, marker='o', ms=7, color='#1A3A6B', zorder=8,
            clip_on=False,
            label=f'Cole ref. point  ($R_{{\\mathrm{{ref}}}} = {R_ref}$ m,  delta = 0%)')

ax_pct.set_xlim(0.02, R_plot_max)
ax_pct.set_ylim(-60, 60)
ylim_pct_top = 60
draw_zones(ax_pct, (0.02, R_plot_max), ylim_pct_top, zones, log=False,
           x_offset=0.25,  x_scale=0.1,
           contact_y=12, contact_x_offset=0.18,
           intermediate_y=48, intermediate_x_offset=0.25,
           far_field_y=-50, far_field_x_offset=-0.50)


ax_pct.set_xlabel(r'$R$, m', fontsize=11)
ax_pct.set_ylabel('Deviation from Cole (13), %', fontsize=11)
# ax_pct.set_title('Percentage deviation relative to formula (13)\n'
#                  '(+) higher pressure than Cole,  (−) lower pressure', fontsize=10)
ax_pct.xaxis.set_minor_locator(ticker.AutoMinorLocator())
ax_pct.grid(True, which='major', lw=0.5, alpha=0.4)
ax_pct.grid(True, which='minor', lw=0.25, alpha=0.2)
ax_pct.legend(fontsize=7.5, framealpha=0.0, edgecolor='none',
              loc='lower right', ncol=1)


# ==============================================================================
#  CONSOLE TABLE — values at R = R_ref
# ==============================================================================
print(f"\nPeak pressure (p_max) at R_ref = {R_ref} m (reference standoff distance):")
print(f"{'No.':<6}  {'Author / formula':<45}  {'p_max [MPa]':>10}  {'dev. from (13) [%]':>18}")
print("-" * 85)
P13_at_R_ref = P13[idx_R_ref]
for nr, P, col, lw, ls, lbl in curves:
    v = P[idx_R_ref]
    short = lbl.split('   ')[0]
    if np.isnan(v):
        print(f"({nr!s:<3})  {short:<45}  {'— (outside range)':>10}")
    else:
        dev = (v - P13_at_R_ref) / P13_at_R_ref * 100.0
        print(f"({nr!s:<3})  {short:<45}  {v:10.4f}  {dev:+18.2f}%")


# ==============================================================================
#  SAVE
# ==============================================================================
output_file = 'undex_empirical_formulas.pdf'
plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
print(f"\nFigure saved: {output_file}")



# ESC zamyka okno
def on_key(event):
    if event.key == 'escape':
        plt.close(fig)

fig.canvas.mpl_connect('key_press_event', on_key)

try:
    plt.show()
except KeyboardInterrupt:
    plt.close(fig)
