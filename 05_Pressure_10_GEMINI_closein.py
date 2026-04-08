import numpy as np
import matplotlib.pyplot as plt

# --- Parametry wejściowe ---
W_kg = 7.1           # Masa TNT w kilogramach
W_kg = 0.05           # Masa TNT w kilogramach
R_min_m = 0.5        # Minimalna odległość R w metrach
R_max_m = 10.0       # Maksymalna odległość R w metrach
R_cel_m = 2.0        # Odległość docelowa dla pojedynczego obliczenia

# --- Wzór zweryfikowany "Close-in" ---
def pmax_close_in_MPa_verified(m_kg, R_m):
    """
    Oblicza maksymalne ciśnienie (Pm) w MPa, używając wzoru Close-in 
    (zgodnego z wykresem).
    """
    W13 = m_kg ** (1/3) # Pierwiastek sześcienny z masy w kg
    
    # Wzór: Pm = (38.29 * W^(1/3) / R) * exp(-0.1086 * R/W^(1/3))
    R_m_array = np.array(R_m)
    
    Pm_MPa = 38.29 * (W13 / R_m_array) * np.exp(-0.1086 * (R_m_array / W13))
    return Pm_MPa

# --- Obliczenie dla R = 1 m ---
Pm_1m_MPa = pmax_close_in_MPa_verified(W_kg, R_cel_m)

print(f"Masa TNT (W): {W_kg} kg")

print(f"\n**Wynik dla W = {W_kg} kg i R = {R_cel_m} m:**")
print(f"Maksymalne ciśnienie P_m: {Pm_1m_MPa:.4f} MPa (Oczekiwano 69.6 MPa)")


# --- Generowanie danych do wykresu ---
R_values = np.linspace(R_min_m, R_max_m, 200)
Pm_values_MPa = pmax_close_in_MPa_verified(W_kg, R_values)

# --- Generowanie wykresu ---
plt.figure(figsize=(10, 6))

# Wykres P_m vs R (Close-in / Exp correction)
plt.plot(R_values, Pm_values_MPa, 
         label=f'Close-in (exp correction) dla $W = {W_kg}$ kg TNT', 
         color='blue', linestyle=':', linewidth=2.5)

# Oznaczenie punktu R=1 m
plt.plot(R_cel_m, Pm_1m_MPa, 'ro', 
         label=f'$P_m$ przy $R = {R_cel_m}$ m: {Pm_1m_MPa:.2f} MPa', 
         markersize=8)

# Linie pomocnicze
plt.axvline(x=R_cel_m, color='gray', linestyle='--', linewidth=0.8)
plt.axhline(y=Pm_1m_MPa, color='gray', linestyle='--', linewidth=0.8)

# Ustawienia wykresu
plt.title(f'Maksymalne ciśnienie fali uderzeniowej $P_m$ vs Odległość $R$ (W={W_kg} kg TNT)')
plt.xlabel('Odległość od środka ładunku $R$ [m]')
plt.ylabel(f'Maksymalne ciśnienie $P_m$ [MPa]')
plt.ylim(0, 100) # Ograniczenie osi Y dla lepszej wizualizacji

equation_text = (r'Użyty Wzór: $P_m [\text{MPa}] = \frac{38.29 \cdot W^{1/3}}{R} \exp \left(-0.1086 \cdot \frac{R}{W^{1/3}}\right)$' 
                 + r' (gdzie $W$ w $\text{kg}$)')
plt.text(0.95, 0.95, equation_text, transform=plt.gca().transAxes,
         fontsize=10, verticalalignment='top', horizontalalignment='right',
         bbox=dict(boxstyle="round,pad=0.5", fc="white", alpha=0.8))
             
plt.grid(True, linestyle=':', alpha=0.7)
# plt.legend(loc='upper right')
plt.legend(loc='upper center', bbox_to_anchor=(0.72, 0.85), ncol=1)




# ESC zamyka okno
def on_key(event):
    if event.key == 'escape':
        plt.close(fig)

fig.canvas.mpl_connect('key_press_event', on_key)



plt.show()

