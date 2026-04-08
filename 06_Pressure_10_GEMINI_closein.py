import numpy as np
import matplotlib.pyplot as plt

# --- Parametry wejściowe (BEZ ZMIAN) ---
W_kg = 0.05           # Masa TNT w kilogramach
R_min_m = 0.5         # Minimalna odległość R w metrach
R_max_m = 10.0        # Maksymalna odległość R w metrach

# Docelowe punkty do zaznaczenia (R = 1.0, 2.0, 3.0 m)
R_targets = [1.0, 2.0, 3.0]

# --- Definicje wzorów (BEZ ZMIAN) ---

def p_zamyshlyayev_close_in(m, R):
    W13 = m ** (1/3)
    R_array = np.array(R)
    return 38.29 * (W13 / R_array) * np.exp(+0.1086 * (W13 / R_array))
    #                                          ↑ PLUS        ↑ W13/R

def p_zamyshlyayev_standard(m, R):
    """Model Zamyshlyayev (Standard Power Law)"""
    W13 = m ** (1/3)
    R_array = np.array(R)
    return 53.4 * (W13 / R_array) ** 1.13

def p_cole_standard(m, R):
    """Model Cole (Standard Power Law)"""
    W13 = m ** (1/3)
    R_array = np.array(R)
    return 52.4 * (W13 / R_array) ** 1.13

# --- Generowanie danych ciągłych ---
R_values = np.linspace(R_min_m, R_max_m, 500)
Pm_close_in = p_zamyshlyayev_close_in(W_kg, R_values)
Pm_zam_std = p_zamyshlyayev_standard(W_kg, R_values)
Pm_cole_std = p_cole_standard(W_kg, R_values)

# --- Obliczenia dla punktów ---
Pm_targets_close = p_zamyshlyayev_close_in(W_kg, R_targets)
Pm_targets_zam   = p_zamyshlyayev_standard(W_kg, R_targets)
Pm_targets_cole  = p_cole_standard(W_kg, R_targets)

# --- TWORZENIE WYKRESU (STYL 06_Plot Stress.pyw) ---

# Ustawienie rozmiaru figury na (8, 5) jak w pliku wzorcowym
fig, ax = plt.subplots(figsize=(8, 5))

# 1. Krzywa Zamyshlyayev Close-in (Niebieska)
ax.plot(R_values, Pm_close_in, 
        label='Zamyshlyayev (Close-in)', 
        color='blue', linestyle='-', linewidth=2.0)

# 2. Krzywa Zamyshlyayev Standard (Zielona)
ax.plot(R_values, Pm_zam_std, 
        label='Zamyshlyayev (Std)', 
        color='green', linestyle='-', linewidth=2.0)

# 3. Krzywa Cole Standard (Czerwona)
ax.plot(R_values, Pm_cole_std, 
        label='Cole (Std)', 
        color='red', linestyle='-', linewidth=2.0)

# --- Dodawanie punktów i etykiet ---
# Używam pętli, ale ze stylem czcionki dopasowanym do mniejszego okna
for i, r_val in enumerate(R_targets):
    # Punkt Niebieski
    val_close = Pm_targets_close[i]
    ax.plot(r_val, val_close, 'o', color='blue', markersize=6)
    # Etykieta (lekko przesunięta, format .2f)
    ax.annotate(f'{val_close:.2f}', xy=(r_val, val_close), 
                xytext=(0, 8), textcoords='offset points',
                fontsize=8, color='blue', ha='center', fontweight='bold')

    # Punkt Zielony
    val_zam = Pm_targets_zam[i]
    ax.plot(r_val, val_zam, 'o', color='green', markersize=5)
    ax.annotate(f'{val_zam:.2f}', xy=(r_val, val_zam), 
                xytext=(0, -12), textcoords='offset points',
                fontsize=8, color='darkgreen', ha='center', fontweight='bold')

    # Punkt Czerwony
    val_cole = Pm_targets_cole[i]
    ax.plot(r_val, val_cole, 'o', color='red', markersize=5)
    # Dla R=1 punkty są blisko, przesuwamy etykietę niżej
    offset_y = -22 if i == 0 else -20
    ax.annotate(f'{val_cole:.2f}', xy=(r_val, val_cole), 
                xytext=(0, offset_y), textcoords='offset points',
                fontsize=8, color='red', ha='center', fontweight='bold')

# --- Stylizacja osi i siatki (wg 06_Plot Stress.pyw) ---

ax.set_xlim(0, 10)
ax.set_ylim(-2, 35)

# Siatka: przerywana, cienka
ax.grid(True, linestyle='--', linewidth=0.5)

# Usunięcie górnej i prawej ramki (spines)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

# Tytuły osi i wykresu
ax.set_title(f'Comparison of Peak Pressure Models ($W = {W_kg}$ kg TNT)', fontsize=10)
ax.set_xlabel('Distance $R$ [m]', fontsize=9)
ax.set_ylabel('Peak Pressure $P_m$ [MPa]', fontsize=9)

# Legenda wewnątrz wykresu (prawy górny róg), bez ramki lub z prostą ramką
ax.legend(loc='upper right', frameon=True, fontsize=8)

# Dopasowanie układu
plt.tight_layout()

# Zapis i wyświetlenie
plt.savefig('06_Pressure_10_GEMINI_closein_styled.png', dpi=300, bbox_inches='tight')



# Wypisanie wartości w konsoli (dla kontroli)
print(f"\n--- WYNIKI DLA R=1, 2, 3 m (W={W_kg} kg) ---")
print(f"{'R [m]':<10} {'Close-in':<15} {'Zam-Std':<15} {'Cole-Std':<15}")
for i, r in enumerate(R_targets):
    print(f"{r:<10.1f} {Pm_targets_close[i]:<15.4f} {Pm_targets_zam[i]:<15.4f} {Pm_targets_cole[i]:<15.4f}")



# ESC zamyka okno
def on_key(event):
    if event.key == 'escape':
        plt.close(fig)

fig.canvas.mpl_connect('key_press_event', on_key)

plt.show()
