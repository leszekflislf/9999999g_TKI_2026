import numpy as np
import matplotlib.pyplot as plt

# ============================================================
# SPOSÓB 3: fig = plt.figure()
# Okno tworzone z uchwytem od razu, ale BEZ ax
# ax dodajemy ręcznie przez add_subplot()
# ============================================================

x = np.linspace(0, 10, 200)
y = np.tan(x * 0.3)

fig = plt.figure(figsize=(8, 5))         # fig mamy od razu

ax = fig.add_subplot(121)                # ręcznie dodajemy wykres do okna
ay = fig.add_subplot(122)                # ręcznie dodajemy wykres do okna
#                    ^^^
#                    111 = 1 wiersz, 1 kolumna, wykres nr 1

ax.plot(x, y, color='red', linewidth=2, label='tan(0.3x)')
ay.plot(x, y, color='red', linewidth=2, label='tan(0.3x)')

ax.set_title('Sposób 3: fig = plt.figure()  +  add_subplot()', fontsize=13)
ax.set_xlabel('x')
ax.set_ylabel('y')
ax.set_ylim(-5, 5)
ay.set_xlim(-1, 11)
ay.set_ylim(-100, 400)
ax.legend()
ax.grid(True, linestyle='--', alpha=0.5)

# Stan widoczności prawego wykresu
ay_visible = True

def on_key(event):
    global ay_visible

    if event.key == 'escape':       # ESC  — zamknij okno
        plt.close(fig)

    elif event.key == 'delete':          # DELETE    — przełącz (toggle) ukryj/pokaż
        ay_visible = not ay_visible
        ay.set_visible(ay_visible)
        fig.canvas.draw()

fig.canvas.mpl_connect('key_press_event', on_key)
plt.tight_layout()
plt.show()
