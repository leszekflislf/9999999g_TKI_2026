import numpy as np
import matplotlib.pyplot as plt

# ============================================================
# SPOSÓB 1: fig, ax = plt.subplots()
# Okno i wykres tworzone razem — masz oba uchwyty od razu
# ============================================================

x = np.linspace(0, 10, 200)
y = np.sin(x)

fig, ax = plt.subplots(figsize=(8, 5))   # fig = okno,  ax = wykres

ax.plot(x, y, color='blue', linewidth=2, label='sin(x)')
ax.set_title('Sposób 1: fig, ax = plt.subplots()', fontsize=13)
ax.set_xlabel('x')
ax.set_ylabel('y')
ax.legend()
ax.grid(True, linestyle='--', alpha=0.5)

# Mamy fig od razu — ESC zamyka okno
def on_key(event):
    if event.key == 'escape':
        plt.close(fig)

fig.canvas.mpl_connect('key_press_event', on_key)
plt.tight_layout()
plt.show()
