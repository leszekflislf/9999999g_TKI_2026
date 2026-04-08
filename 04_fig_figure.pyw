import numpy as np
import matplotlib.pyplot as plt

# ============================================================
# 6 wykresów w 1 oknie — siatka 2 wiersze x 3 kolumny
#
#  ┌──────┬──────┬──────┐
#  │  1   │  2   │  3   │
#  ├──────┼──────┼──────┤
#  │  4   │  5   │  6   │
#  └──────┴──────┴──────┘
#
# T = toggle ukryj/pokaż dany wykres (1-6)
# ESC = zamknij okno
# ============================================================

x = np.linspace(0, 10, 300)

fig = plt.figure(figsize=(13, 7))

# --- Tworzymy 6 wykresów ---
a1 = fig.add_subplot(231)   # wiersz 1, kolumna 1
a2 = fig.add_subplot(232)   # wiersz 1, kolumna 2
a3 = fig.add_subplot(233)   # wiersz 1, kolumna 3
a4 = fig.add_subplot(234)   # wiersz 2, kolumna 1
a5 = fig.add_subplot(235)   # wiersz 2, kolumna 2
a6 = fig.add_subplot(236)   # wiersz 2, kolumna 3

# --- Rysujemy różne funkcje ---
a1.plot(x, np.sin(x),           color='blue',   linewidth=2)
a1.set_title('sin(x)')
a1.grid(True, linestyle='--', alpha=0.5)

a2.plot(x, np.cos(x),           color='green',  linewidth=2)
a2.set_title('cos(x)')
a2.grid(True, linestyle='--', alpha=0.5)

a3.plot(x, np.tan(x * 0.3),     color='red',    linewidth=2)
a3.set_title('tan(0.3x)')
a3.set_ylim(-5, 5)
a3.grid(True, linestyle='--', alpha=0.5)

a4.plot(x, np.exp(-x * 0.3),    color='purple', linewidth=2)
a4.set_title('exp(-0.3x)')
a4.grid(True, linestyle='--', alpha=0.5)

a5.plot(x, np.sqrt(x),          color='orange', linewidth=2)
a5.set_title('sqrt(x)')
a5.grid(True, linestyle='--', alpha=0.5)

a6.plot(x, x ** 2 * 0.05,       color='brown',  linewidth=2)
a6.set_title('0.05 * x²')
a6.grid(True, linestyle='--', alpha=0.5)

# --- Zbieramy wszystkie ax do listy — łatwiej zarządzać ---
axes = [a1, a2, a3, a4, a5, a6]
visible = [True] * 6   # stan widoczności każdego wykresu

fig.suptitle('6 wykresów w 1 oknie  |  klawisze 1-6 = toggle  |  ESC = zamknij',
             fontsize=10, color='gray')

# --- Obsługa klawiatury ---
def on_key(event):
    # ESC zamyka okno
    if event.key == 'escape':
        plt.close(fig)

    # Klawisze 1-6 toggleją widoczność odpowiedniego wykresu
    elif event.key in ['1', '2', '3', '4', '5', '6']:
        i = int(event.key) - 1          # klawisz "1" → indeks 0
        visible[i] = not visible[i]
        axes[i].set_visible(visible[i])
        fig.canvas.draw()

fig.canvas.mpl_connect('key_press_event', on_key)
plt.tight_layout()
plt.show()
