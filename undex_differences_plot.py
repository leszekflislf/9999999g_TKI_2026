"""
UNDEX - Porównanie wzorów empirycznych z uwydatnieniem różnic
=============================================================
Panel 1: Ciśnienia absolutne (pole dalekie, skala log)
Panel 2: Odchylenie [%] od Cole'a (1948) jako referencji
Panel 3: Ranking autorów przy wybranych odległościach

Wymagania:  pip install matplotlib numpy
Uruchomienie: python undex_differences_plot.py
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.gridspec import GridSpec

# ==============================================================================
#  PARAMETRY
# ==============================================================================
W_g   = 50.0   # masa TNT [g]
depth = 3.0    # głębokość centrum wybuchu [m]

rho_TNT = 1630.0
W_kg = W_g / 1000.0
R0   = (3.0 * W_kg / (4.0 * np.pi * rho_TNT)) ** (1.0/3.0)

print(f"W = {W_g} g TNT  |  R0 = {R0*100:.4f} cm")

R     = np.linspace(0.03, 2.5, 8000)
RR0   = R / R0
scale = W_kg**(1.0/3.0) / R   # (W^1/3)/R

# ==============================================================================
#  WZORY EMPIRYCZNE  [MPa]
# ==============================================================================
P_cole   = 52.39 * scale**1.13                    # referencja

P_mousem = 52.12 * scale**1.18                    # jedyny z alpha=1.18
P_moradi = 52.16 * scale**1.13
P_ozarm  = 52.40 * scale**1.13
P_grzad  = 52.30 * scale**1.13

# Zamyshlyayev — dwa zakresy
P_zam = np.full_like(R, np.nan)
P_zam[(RR0>6)  & (RR0<12)]  = 45.6 * scale[(RR0>6)  & (RR0<12)]**1.00
P_zam[(RR0>12) & (RR0<240)] = 53.3 * scale[(RR0>12) & (RR0<240)]**1.13

# Vranješ — dwa zakresy
P_vran = np.full_like(R, np.nan)
P_vran[(RR0>1) & (RR0<5)]    = 53.3 * scale[(RR0>1) & (RR0<5)]**1.92
P_vran[(RR0>7) & (RR0<1000)] = 53.3 * scale[(RR0>7) & (RR0<1000)]**1.13

# Cole korekta bąbla
P_bubble = np.full_like(R, np.nan)
mb = (R > R0) & (R < 6*R0)
P_bubble[mb] = 38.29*(W_kg**(1/3)/R[mb])*np.exp(0.1086*W_kg**(1/3)/R[mb])

# ==============================================================================
#  ODCHYLENIE PROCENTOWE OD COLE'a
# ==============================================================================
def pct(P): return (P - P_cole) / P_cole * 100.0

dP_mousem = pct(P_mousem)
dP_moradi = pct(P_moradi)
dP_ozarm  = pct(P_ozarm)
dP_grzad  = pct(P_grzad)
dP_zam    = pct(P_zam)
dP_vran   = pct(P_vran)
dP_bubble = pct(P_bubble)

# ==============================================================================
#  RANKING przy konkretnych odległościach
# ==============================================================================
R_check = [0.1, 0.3, 0.5, 1.0, 2.0]   # [m]

def interp(P, r):
    idx = np.argmin(np.abs(R - r))
    return P[idx]

authors = [
    ('Cole (1948)',              P_cole,   '#1A3A6B'),
    ('Mousem/Reid (1996)',       P_mousem, '#9B2226'),
    ('Moradi (2006)',            P_moradi, '#6A4C93'),
    ('Ozarmut et al. (2019)',    P_ozarm,  '#B5838D'),
    ('Grzadziela (2011)',        P_grzad,  '#457B9D'),
    ('Zamyshlyayev (1973)',      P_zam,    '#E76F51'),
    ('Vranješ (1973)',           P_vran,   '#2D6A4F'),
]

# ==============================================================================
#  RYSUNEK  — 2x2 układ
# ==============================================================================
fig = plt.figure(figsize=(17, 11), facecolor='#FAFAFA')
gs  = GridSpec(2, 2, figure=fig, hspace=0.38, wspace=0.32,
               left=0.07, right=0.97, top=0.90, bottom=0.07)

ax1 = fig.add_subplot(gs[0, 0])   # ciśnienia absolutne – skala log
ax2 = fig.add_subplot(gs[0, 1])   # zbliżenie: pole dalekie liniowo
ax3 = fig.add_subplot(gs[1, 0])   # odchylenie % od Cole'a
ax4 = fig.add_subplot(gs[1, 1])   # ranking przy wybranych R

fig.suptitle(
    f'Porównanie empirycznych wyrażeń UNDEX — różnice między autorami\n'
    f'$W = {W_g:.0f}$ g TNT  |  głębokość: {depth} m  |  $R_0 = {R0*100:.4f}$ cm',
    fontsize=13, fontweight='bold'
)

styles = [
    ('#1A3A6B', 2.2, '-',              'Cole (1948) — referencja'),
    ('#9B2226', 1.6, (0,(5,2)),        'Mousem/Reid (1996)  ← jedyny α=1.18'),
    ('#6A4C93', 1.4, (0,(3,1,1,1)),   'Moradi (2006)'),
    ('#B5838D', 1.3, (0,(1,1)),        'Ozarmut et al. (2019)'),
    ('#457B9D', 1.3, (0,(4,2,1,2)),   'Grzadziela (2011)'),
    ('#E76F51', 1.5, '-.',             'Zamyshlyayev & Yakovlev (1973)'),
    ('#2D6A4F', 1.5, ':',             'Vranješ (1973)'),
    ('#0077B6', 1.3, '--',             'Cole (1948) — korekta bąbla'),
]
Ps = [P_cole, P_mousem, P_moradi, P_ozarm, P_grzad, P_zam, P_vran, P_bubble]

# ─── Panel 1: skala log, pełny zakres ────────────────────────────────────────
for (col, lw, ls, lbl), P in zip(styles, Ps):
    ax1.semilogy(R, P, color=col, lw=lw, ls=ls, label=lbl)

ax1.axvline(R0*12, color='gray', lw=0.8, ls=':', alpha=0.7)
ax1.text(R0*12+0.01, 5, '$R/R_0=12$\n(start pola\ndalekiego)',
         fontsize=7.5, color='gray', va='bottom')
ax1.set_xlim(0.03, 2.5)
ax1.set_xlabel('$R$ [m]', fontsize=11)
ax1.set_ylabel('$P_m$ [MPa]', fontsize=11)
ax1.set_title('Ciśnienia absolutne — skala logarytmiczna', fontsize=10)
ax1.grid(True, which='both', lw=0.4, alpha=0.4)
ax1.legend(fontsize=7.8, framealpha=0.9, edgecolor='#CCC', loc='upper right')

# ─── Panel 2: zbliżenie pole dalekie (R > 0.5 m), skala liniowa ──────────────
R_far  = R[R >= 0.5]
sc_far = scale[R >= 0.5]
RR0_far = RR0[R >= 0.5]

def P_far(k, a): return k * (W_kg**(1/3) / R_far)**a

lines_far = [
    (P_far(52.39,1.13), '#1A3A6B', 2.2, '-',           'Cole (1948)'),
    (P_far(52.12,1.18), '#9B2226', 1.6, (0,(5,2)),     'Mousem/Reid (1996) ← najniższe'),
    (P_far(52.16,1.13), '#6A4C93', 1.4, (0,(3,1,1,1)),'Moradi (2006)'),
    (P_far(52.40,1.13), '#B5838D', 1.3, (0,(1,1)),     'Ozarmut (2019) ← najwyższe'),
    (P_far(52.30,1.13), '#457B9D', 1.3, (0,(4,2,1,2)),'Grzadziela (2011)'),
]

for P_f, col, lw, ls, lbl in lines_far:
    ax2.plot(R_far, P_f, color=col, lw=lw, ls=ls, label=lbl)

# zaznacz min/max obszar
P_max_far = np.maximum(P_far(52.40,1.13), P_far(52.12,1.18))
P_min_far = np.minimum(P_far(52.40,1.13), P_far(52.12,1.18))
ax2.fill_between(R_far, P_min_far, P_max_far, alpha=0.12, color='red',
                 label='Zakres min–max')

ax2.set_xlim(0.5, 2.5)
ax2.set_xlabel('$R$ [m]', fontsize=11)
ax2.set_ylabel('$P_m$ [MPa]', fontsize=11)
ax2.set_title('Zbliżenie: pole dalekie ($R > 0.5$ m)\n— widoczna kolejność autorów',
              fontsize=10)
ax2.xaxis.set_minor_locator(ticker.AutoMinorLocator())
ax2.yaxis.set_minor_locator(ticker.AutoMinorLocator())
ax2.grid(True, which='major', lw=0.5, alpha=0.4)
ax2.grid(True, which='minor', lw=0.25, alpha=0.2)
ax2.legend(fontsize=8.5, framealpha=0.9, edgecolor='#CCC')

# adnotacje najwyższy/najniższy przy R=2.5
r_ann = 2.48
for P_f, col, lw, ls, lbl in lines_far:
    y = P_f[-1]
    ax2.annotate(lbl.split('←')[0].strip(),
                 xy=(R_far[-1], y), xytext=(2.52, y),
                 fontsize=6.5, color=col, va='center',
                 annotation_clip=False)

# ─── Panel 3: odchylenie % od Cole'a ─────────────────────────────────────────
dPs = [
    (dP_mousem, '#9B2226', 1.6, (0,(5,2)),      'Mousem/Reid (1996)  α=1.18'),
    (dP_moradi, '#6A4C93', 1.4, (0,(3,1,1,1)), 'Moradi (2006)'),
    (dP_ozarm,  '#B5838D', 1.3, (0,(1,1)),      'Ozarmut et al. (2019)'),
    (dP_grzad,  '#457B9D', 1.3, (0,(4,2,1,2)), 'Grzadziela (2011)'),
    (dP_zam,    '#E76F51', 1.5, '-.',           'Zamyshlyayev (1973)'),
    (dP_vran,   '#2D6A4F', 1.5, ':',           'Vranješ (1973) — bliskie pole'),
    (dP_bubble, '#0077B6', 1.3, '--',           'Cole korekta bąbla'),
]

ax3.axhline(0, color='#1A3A6B', lw=2.0, ls='-', label='Cole (1948) = 0 %')
ax3.axhline(0, color='#1A3A6B', lw=0.5, alpha=0.3)

for dP, col, lw, ls, lbl in dPs:
    ax3.plot(R, dP, color=col, lw=lw, ls=ls, label=lbl)

# pasmo ±5%
ax3.axhspan(-5, 5, color='#1A3A6B', alpha=0.06, label='Pasmo ±5%')
ax3.axhline( 5, color='#1A3A6B', lw=0.5, ls='--', alpha=0.4)
ax3.axhline(-5, color='#1A3A6B', lw=0.5, ls='--', alpha=0.4)

ax3.set_xlim(0.03, 2.5)
ax3.set_ylim(-60, 60)
ax3.set_xlabel('$R$ [m]', fontsize=11)
ax3.set_ylabel('Odchylenie od Cole\'a [%]', fontsize=11)
ax3.set_title('Odchylenie procentowe względem Cole\'a (1948)\n'
              '(+) = wyższe ciśnienie,  (–) = niższe ciśnienie', fontsize=10)
ax3.xaxis.set_minor_locator(ticker.AutoMinorLocator())
ax3.grid(True, which='major', lw=0.5, alpha=0.4)
ax3.grid(True, which='minor', lw=0.25, alpha=0.2)
ax3.legend(fontsize=8, framealpha=0.9, edgecolor='#CCC', loc='upper right')

# ─── Panel 4: ranking (wykres słupkowy) przy wybranych R ─────────────────────
R_sel  = [0.1, 0.25, 0.5, 1.0, 2.0,3.0]
labels = [f'{r} m\n$R/R_0$={r/R0:.0f}' for r in R_sel]
n_auth = len(authors)
x      = np.arange(len(R_sel))
w      = 0.11
offsets = np.linspace(-(n_auth-1)/2, (n_auth-1)/2, n_auth) * w

ax4.axhline(0, color='#333', lw=0.8, alpha=0.5)

for i, (name, P, col) in enumerate(authors):
    vals = []
    for r in R_sel:
        v = interp(P, r)
        if np.isnan(v):
            # dla zakresu poza ważnością wzoru → 0
            vals.append(0.0)
        else:
            vals.append((v - interp(P_cole, r)) / interp(P_cole, r) * 100.0)
    bars = ax4.bar(x + offsets[i], vals, w*0.9, color=col,
                   alpha=0.82, label=name, zorder=3)

ax4.set_xticks(x)
ax4.set_xticklabels(labels, fontsize=8.5)
ax4.set_xlabel('Odległość od centrum wybuchu', fontsize=11)
ax4.set_ylabel('Odchylenie od Cole\'a [%]', fontsize=11)
ax4.set_title('Ranking autorów: odchylenie % przy wybranych odległościach\n'
              '(słupki = 0 gdy wzór nie obejmuje danej strefy)', fontsize=10)
ax4.grid(True, axis='y', lw=0.5, alpha=0.4, zorder=0)
ax4.legend(fontsize=7.5, framealpha=0.9, edgecolor='#CCC',
           loc='upper left', ncol=2)
ax4.axhspan(-5, 5, color='gray', alpha=0.07)
ax4.set_ylim(-65, 65)

# etykiety wartości na słupkach
for bar_group in ax4.containers:
    for bar in bar_group:
        h = bar.get_height()
        if abs(h) > 2:
            ax4.text(bar.get_x() + bar.get_width()/2,
                     h + (2 if h >= 0 else -4),
                     f'{h:.1f}%', ha='center', va='bottom' if h >= 0 else 'top',
                     fontsize=5.5, color='#333')

# ==============================================================================
#  ZAPIS I WYŚWIETLENIE
# ==============================================================================
output = 'undex_differences_plot.png'
plt.savefig(output, dpi=160, bbox_inches='tight', facecolor='#FAFAFA')
print(f"\nWykres zapisany: {output}")

# Drukuj tabelę wartości przy R_sel
print("\nCiśnienie szczytowe [MPa] przy wybranych odległościach:")
header = f"{'Autor':<28}" + "".join(f"  R={r}m" for r in R_sel)
print(header)
print("-" * len(header))
for name, P, _ in authors:
    row = f"{name:<28}"
    for r in R_sel:
        v = interp(P, r)
        row += f"  {v:6.2f}" if not np.isnan(v) else f"  {'—':>6}"
    print(row)

plt.show()
