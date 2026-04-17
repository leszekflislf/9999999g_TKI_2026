import numpy as np
import matplotlib.pyplot as plt

# ============================================================
# SPOSÓB 2: plt.figure()  +  fig = plt.gcf()
# Okno tworzone anonimowo przez plt, potem pobieramy uchwyt
# gcf = Get Current Figure
# ============================================================

x = np.linspace(0, 10, 200)
y = np.cos(x)

plt.figure(figsize=(8, 5))           # tworzy okno anonimowo

plt.plot(x, y, color='green', linewidth=2, label='cos(x)')
plt.title('Sposób 2: plt.figure()  +  fig = plt.gcf()', fontsize=13)
plt.xlabel('x')
plt.ylabel('y')
plt.legend()
plt.grid(True, linestyle='--', alpha=0.5)

fig = plt.gcf()   # pobieramy uchwyt do aktywnego okna — dopiero teraz mamy fig

# Teraz możemy podłączyć klawiaturę — mamy fig
def on_key(event):
    if event.key == 'escape':
        plt.close(fig)

fig.canvas.mpl_connect('key_press_event', on_key)
plt.tight_layout()
plt.show()
