import numpy as np
import sympy as sp
import matplotlib.pyplot as plt
from scipy.integrate import cumulative_trapezoid
from scipy.fft import fft, fftfreq

# =============================================================================
# 1. PARÁMETROS DEL SISTEMA
# =============================================================================

m = 0.003     # masa (kg)
k = 96.020    # constante del resorte (N/m)
c = 0.37     # coeficiente de amortiguamiento experimental (Kg/s)

# --- DINÁMICA DE LA MESA DE VIBRACIONES ---
frecuencia_Hz = 28.47             # frecuencia de la vibración (Hz)
omega = 2 * np.pi * frecuencia_Hz     # frecuencia de la fuerza externa (rad/s)

aceleracion_max_mesa = 9.81           # Límite del motor (1 G = 9.81 m/s^2)
limite_desplazamiento = 0.009         # Tope físico del riel (9 mm)


# --- MODELO DE MESA ---
# La mayoría de mesas pierden fuerza a bajas frecuencias
aceleracion_max_mesa = 9.81 * (frecuencia_Hz / 30.0) # El motor es más débil debajo de 30Hz
aceleracion_max_mesa = min(aceleracion_max_mesa, 9.81) # Pero no supera 1G

Amplitud = aceleracion_max_mesa / (omega**2)
Amplitud = min(Amplitud, 0.009) # Tope físico 9mm
F0_inercial = m * Amplitud * (omega**2)                 # Fuerza inercial real

# --- PARÁMETROS ELECTROMAGNÉTICOS ---
N = 3500                    # número de vueltas de la bobina
B = 0.25                    # campo magnético radial promedio (T)

# Inclusión del gap real de 2.4 mm y el grosor del embobinado
D_interior = 0.0128         # diámetro interior real donde empieza el cobre (m)
grosor = 0.0032             # grosor de la pared de alambre (m)
D_promedio = D_interior + grosor  # Diámetro medio efectivo (0.016 m)  
L_promedio = np.pi * D_promedio   # longitud de espira promedio (m)
Ke_real = N * B * L_promedio      # Constante eléctrica lineal real

mu_0 = 4 * np.pi * 1e-7          
eta_dipolo = 0.416               # Momento magnético del imán N42 8x8mm cilíndrico               

# Corrección: Definición del radio promedio para el área transversal
R_bobina_promedio = D_promedio / 2
A_bobina = np.pi * (R_bobina_promedio**2) 

# --- CALIBRACIÓN MATEMÁTICA DEL MODELO DIPOLAR ---
constante_dipolo = (3 * N * A_bobina * mu_0 * eta_dipolo) / (2 * np.pi)

# SOLUCIÓN FÍSICA: Distancia magnética efectiva
d_efectiva = (constante_dipolo / Ke_real)**(0.25)
x0 = d_efectiva     # Se iguala x0 a esta distancia para la reconstrucción

# =============================================================================
# 2. CÁLCULOS AUTOMATIZADOS Y DINÁMICA DEL SISTEMA
# =============================================================================

omega_n = np.sqrt(k/m)          
c_critico = 2 * np.sqrt(m * k)  
zeta = c / c_critico            
gamma_val = c / (2 * m)
frecuencia_natural_Hz = omega_n / (2 * np.pi)

tol = 1e-4 
if abs(zeta - 1) < tol:
    regimen = "crítico"
elif zeta > 1:
    regimen = "sobreamortiguado"
else:
    regimen = "subamortiguado"

t = sp.symbols('t', real=True)
x = sp.Function('x')

eq = sp.Eq(
    x(t).diff(t, 2) + 2*gamma_val*x(t).diff(t) + omega_n**2*x(t),
    (F0_inercial/m)*sp.sin(omega*t)
)

ics = {x(0): 0, sp.diff(x(t), t).subs(t, 0): 0}
sol_sym = sp.dsolve(eq, ics=ics) 
x_sym = sol_sym.rhs

x_dot = sp.diff(x_sym, t)      
x_ddot = sp.diff(x_dot, t)     

x_func = sp.lambdify(t, x_sym, modules='numpy')
v_func = sp.lambdify(t, x_dot, modules='numpy')
a_func = sp.lambdify(t, x_ddot, modules='numpy')

if zeta < 1:
    x_simplificada = sp.nsimplify(x_sym, [sp.exp(-gamma_val*t), sp.sin(omega*t), sp.cos(omega*t)], tolerance=1e-4)
elif abs(zeta - 1) < tol:
    x_simplificada = sp.nsimplify(x_sym, [sp.exp(-gamma_val*t), t*sp.exp(-gamma_val*t)], tolerance=1e-4)
else:
    x_simplificada = sp.simplify(x_sym)

# =============================================================================
# 3. SIMULACIÓN TEMPORAL Y CÁLCULO DE LA FEM TEÓRICA
# =============================================================================

# Tiempo dinámico: Asegura mostrar al menos 20 ciclos sin importar la frecuencia
tiempo_final = max(0.5, 20.0 / frecuencia_Hz)
t_values = np.linspace(0, tiempo_final, 3000) 

x_values = x_func(t_values) 
v_values = v_func(t_values) 
a_values = a_func(t_values) 

# FEM Teórica usando el modelo dipolar con distancia efectiva calibrada
denominador_realista = (x_values**2 + d_efectiva**2)**2
FEM = ((3 * N * A_bobina * mu_0 * eta_dipolo) / (2 * np.pi)) * (v_values / denominador_realista)

# =============================================================================
# 4. RECONSTRUCCIÓN EXPERIMENTAL (Validación del Reporte)
# =============================================================================

t_experimental = t_values
fem_experimental = FEM

integral_fem = cumulative_trapezoid(fem_experimental, t_experimental, initial=0)

# Aplicación estricta de la Ecuación 76 del reporte
bloque_interno = (1.0 / x0**3) - ((2 * np.pi) / (N * A_bobina * mu_0 * eta_dipolo)) * integral_fem
x_absoluto = (bloque_interno) ** (-1.0 / 3.0)
x_reconstruido = x_absoluto - x0

# Extraemos la amplitud solo del último 50% de la señal (para evitar el transitorio)
mitad_tiempo = t_experimental > (t_experimental[-1] * 0.5) 
amplitud_reconstruida = (np.max(x_reconstruido[mitad_tiempo]) - np.min(x_reconstruido[mitad_tiempo])) / 2

N_samples = len(x_reconstruido)
dt = np.mean(np.diff(t_experimental))
yf = fft(x_reconstruido)
xf = fftfreq(N_samples, dt)

idx_positivo = xf > 0
espectro_potencia = np.abs(yf[idx_positivo])
frecuencias_posibles = xf[idx_positivo]
frecuencia_reconstruida_Hz = frecuencias_posibles[np.argmax(espectro_potencia)]

# =============================================================================
# 5. IMPRESIÓN DE RESULTADOS
# =============================================================================

print("\n--- CARACTERÍSTICAS DINÁMICAS ---")
print(f"Régimen: {regimen}")
print(f"Frecuencia natural teórica (omega_n): {omega_n:.2f} rad/s")
print(f"Frecuencia natural (fn): {frecuencia_natural_Hz:.2f} Hz")
if zeta < 1:
    wd_phys = np.sqrt(k/m - gamma_val**2)
    print(f"Frecuencia amortiguada (omega_d): {wd_phys:.2f} rad/s")
print(f"Amortiguamiento crítico (c_critico): {c_critico:.4f} kg/s")
print(f"Factor de amortiguamiento ζ: {zeta:.4f}")

print("\n--- RECONSTRUCCIÓN EXPERIMENTAL ---")
print(f"Amplitud dinámica real mesa: {Amplitud * 1000:.4f} mm")
print(f"Amplitud reconstruida      : {amplitud_reconstruida * 1000:.4f} mm")
print(f"Frecuencia original mesa: {frecuencia_Hz:.2f} Hz")
print(f"Frecuencia reconstruida : {frecuencia_reconstruida_Hz:.2f} Hz")

# =============================================================================
# 6. GRÁFICAS Y VISUALIZACIÓN
# =============================================================================

fig, axs = plt.subplots(3, 1, figsize=(10, 10))

axs[0].plot(t_values, x_values * 1000, label='Desplazamiento Original $x(t)$', color='blue', alpha=0.6, lw=3)
axs[0].plot(t_experimental, x_reconstruido * 1000, label='Desplazamiento Reconstruido', color='red', linestyle='--')
axs[0].set_ylabel('Posición (mm)')
axs[0].set_title('Validación de Reconstrucción de Posición', fontweight='bold')
axs[0].grid(True, linestyle='--', alpha=0.7)
axs[0].legend()

axs[1].plot(t_values, v_values, label='Velocidad $v(t)$', color='orange')
axs[1].set_ylabel('Velocidad (m/s)')
axs[1].set_title('Velocidad del Sistema', fontweight='bold')
axs[1].grid(True, linestyle='--', alpha=0.7)
axs[1].legend()

axs[2].plot(t_values, FEM, label='FEM Teórica (Modelo Dipolar)', color='purple')
axs[2].set_xlabel('Tiempo (s)')
axs[2].set_ylabel('FEM (V)')
axs[2].set_title('Fuerza Electromotriz Generada', fontweight='bold')
axs[2].grid(True, linestyle='--', alpha=0.7)
axs[2].legend()

plt.tight_layout()

def mostrar_latex_doble(expr1, titulo1, expr2, titulo2):
    fig_latex, axes = plt.subplots(2, 1, figsize=(12, 4))
    axes[0].text(0.5, 0.5, f"${sp.latex(expr1)}$", fontsize=16, ha='center', va='center')
    axes[0].set_title(titulo1, fontsize=14)
    axes[0].axis('off')
    axes[1].text(0.5, 0.5, f"${sp.latex(expr2)}$", fontsize=16, ha='center', va='center')
    axes[1].set_title(titulo2, fontsize=14)
    axes[1].axis('off')
    plt.tight_layout()

mostrar_latex_doble(x_simplificada, "Solución forzada $x(t)$", eq, "Ecuación diferencial forzada")
plt.show()