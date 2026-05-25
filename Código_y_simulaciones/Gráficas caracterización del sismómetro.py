import matplotlib.pyplot as plt 
import numpy as np
from scipy.optimize import curve_fit

f_g1N = np.array([-0.001, 0.003, 0.006, 0.015, 0.020, 0.022, 0.036, 0.043, 0.056, 0.084,
                   0.091, 0.104, 0.145, 0.175, 0.209, 0.262, 0.376, 0.303, 0.433, 0.663,
                   0.558, 0.772, 1.066, 1.129, 1.601, 2.082, 2.483, 3.465, 4.531, 6.232,
                   8.729])

d_g1mm = np.array([0.000, 0.935, 1.868, 2.802, 3.735, 4.669, 5.602, 6.535, 7.469, 8.402,
                           9.335, 10.269, 11.202, 12.135, 13.068, 14.002, 14.935, 15.869, 16.802, 17.735,
                           18.669, 19.602, 20.535, 21.468, 22.402, 23.335, 24.269, 25.202, 26.135, 27.068,
                           28.002])

# Gráfica 2
f_g2N = np.array([-0.001, -0.001, 0.009, 0.016, 0.018, 0.021, 0.038, 0.045, 0.054, 0.083,
                   0.091, 0.100, 0.148, 0.169, 0.203, 0.266, 0.350, 0.296, 0.455, 0.614,
                   0.561, 0.797, 1.025, 1.141, 1.547, 2.044, 2.479, 3.437, 4.527, 6.256,
                   8.658])

d_g2mm = np.array([0.000, 0.935, 1.868, 2.802, 3.735, 4.669, 5.602, 6.535, 7.469, 8.402,
                           9.335, 10.269, 11.202, 12.135, 13.068, 14.002, 14.935, 15.869, 16.802, 17.735,
                           18.669, 19.602, 20.535, 21.468, 22.402, 23.335, 24.269, 25.202, 26.135, 27.068,
                           28.002])

# Gráfica 3
f_g3N = np.array([0.000, 0.004, 0.007, 0.013, 0.017, 0.023, 0.038, 0.045, 0.052, 0.083,
                   0.084, 0.102, 0.143, 0.171, 0.205, 0.262, 0.361, 0.292, 0.446, 0.649,
                   0.560, 0.809, 1.046, 1.144, 1.568, 2.121, 2.467, 3.459, 4.553, 6.240,
                   8.710])

d_g3mm = np.array([0.000, 0.935, 1.869, 2.802, 3.735, 4.669, 5.602, 6.535, 7.469, 8.402,
                           9.335, 10.269, 11.202, 12.135, 13.068, 14.002, 14.935, 15.869, 16.802, 17.735,
                           18.669, 19.602, 20.535, 21.468, 22.402, 23.335, 24.269, 25.202, 26.135, 27.068,
                           28.002])

#Confirmando vectores de desplazamiento en milímetros por el factor conversor a metros
d_g1m = d_g1mm * 0.001
d_g2m = d_g2mm * 0.001
d_g3m = d_g3mm * 0.001

#definiendo la función exponencial para el ajuste de la curva, con parámetros a y b a determinar por el ajuste en cada gráfica
def exp(x, a, b):
    y = a * np.exp(b * x)
    return y

#definiendo la derivada de la función exponencial para calcular la sensibilidad del sismómetro a partir de los parámetros ajustados
def exp_derivative(x, a, b):
    return a * b * np.exp(b * x)

#definiendo la función lineal para la gráfica linealizada, con parámetros m y c a determinar por el ajuste
def linear(x, m, c):
    return m * x + c

#concatenamos todos los datos para parametrizar a y b en una sola curva ajustada que mejor describe el comportamiento global de las 3 gráficas
d_total = np.concatenate((d_g1m, d_g2m, d_g3m))
f_total = np.concatenate((f_g1N, f_g2N, f_g3N))

mask_ln = f_total > 0
d_total = d_total[mask_ln]
f_total = f_total[mask_ln]
ln_f_total = np.log(f_total)

#parametrizando los valores a y b para cada gráfica exponencial y para la curva global, así como los parámetros m y c para la gráfica linealizada
parametros_1, _ = curve_fit(exp, d_g1m, f_g1N)
parametros_2, _ = curve_fit(exp, d_g2m, f_g2N)
parametros_3, _ = curve_fit(exp, d_g3m, f_g3N)
parametros_globales, _ = curve_fit(exp, d_total, f_total)

parametros_linealizados, _ = curve_fit(linear, d_total, np.log(f_total))

#parametros ajustados
a1, b1 = parametros_1
print(f"Parámetros ajustados de la gráfica 1: a = {a1}, b = {b1}")
a2, b2 = parametros_2
print(f"Parámetros ajustados de la gráfica 2: a = {a2}, b = {b2}")
a3, b3 = parametros_3
print(f"Parámetros ajustados de la gráfica 3: a = {a3}, b = {b3}")
a_global, b_global = parametros_globales
print(f"Parámetros ajustados para la curva global: a = {a_global}, b = {b_global}")

m_linealizado, c_linealizado = parametros_linealizados
print(f"Parámetros ajustados para la gráfica linealizada: m = {m_linealizado}, c = {c_linealizado}")

#crear ejes con rango suavizados para la curva ajustada en cada gráfica
x_fitted_1 = np.linspace(min(d_g1m), max(d_g1m), 300)
y_fitted_1 = exp(x_fitted_1, a1, b1)
x_fitted_2 = np.linspace(min(d_g2m), max(d_g2m), 300)
y_fitted_2 = exp(x_fitted_2, a2, b2)
x_fitted_3 = np.linspace(min(d_g3m), max(d_g3m), 300)
y_fitted_3 = exp(x_fitted_3, a3, b3)
x_fitted_global = np.linspace(min(d_total), max(d_total), 300)
y_fitted_global = exp(x_fitted_global, a_global, b_global)

y_fitted_linealizado = linear(x_fitted_global, m_linealizado, c_linealizado)

#-------------------GRÁFICA 1------------------

#plt.figure(figsize=(10, 6))
#g1 = plt.scatter(d_g1m, f_g1N, color = "blue", marker='o', label='Gráfica 1') #datos experimentales
#l_t1 = plt.plot(x_fitted_1, y_fitted_1, linestyle='--', color='green', linewidth=2, 
#                label = fr"Ajuste exponencial: $f(x)= {a1:.3f} e^{{ {b1:.3f} x }}$") #línea de tendencia

#plt.xlabel("Desplazamiento (m)", fontsize=12)
#plt.ylabel("Fuerza (N)", fontsize=12)
#plt.title("Fuerza vs Desplazamiento - Gráfica 1", fontsize=14, fontweight= 'bold')
#plt.legend(fontsize= 11)
#plt.grid(True, linestyle='--', alpha=0.7)


#-------------------GRÁFICA 2------------------

#plt.figure(figsize=(10, 6))
#g2 = plt.scatter(d_g2m, f_g2N, color = "red", marker='o', label='Gráfica 2') #datos experimentales
#l_t2 = plt.plot(x_fitted_2, y_fitted_2, linestyle='--', color='orange', linewidth=2, 
#                label = fr"Ajuste exponencial: $f(x)= {a2:.3f} e^{{ {b2:.3f} x }}$") #línea de tendencia

#plt.xlabel("Desplazamiento (m)", fontsize=12)
#plt.ylabel("Fuerza (N)", fontsize=12)
#plt.title("Fuerza vs Desplazamiento - Gráfica 2", fontsize=14, fontweight= 'bold')
#plt.legend(fontsize= 11)
#plt.grid(True, linestyle='--', alpha=0.7)

#-------------------GRÁFICA 3------------------

#plt.figure(figsize=(10, 6))
#g3 = plt.scatter(d_g3m, f_g3N, color = "magenta", marker='o', label='Gráfica 3') #datos experimentales
#l_t3 = plt.plot(x_fitted_3, y_fitted_3, linestyle='--', color='indigo', linewidth=2, 
#                label = fr"Ajuste exponencial: $f(x)= {a3:.3f} e^{{ {b3:.3f} x }}$") #línea de tendencia

#plt.xlabel("Desplazamiento (m)", fontsize=12)
#plt.ylabel("Fuerza (N)", fontsize=12)
#plt.title("Fuerza vs Desplazamiento - Gráfica 3", fontsize=14, fontweight= 'bold')
#plt.legend(fontsize= 11)
#plt.grid(True, linestyle='--', alpha=0.7)

#-------------------Resumen de las 3 gráficas------------------

plt.figure(figsize=(10, 6))
g1 = plt.scatter(d_g1m, f_g1N, color = "blue", marker='o', label='Gráfica 1') #datos experimentales
g2 = plt.scatter(d_g2m, f_g2N, color = "red", marker='o', label='Gráfica 2') #datos experimentales
g3 = plt.scatter(d_g3m, f_g3N, color = "magenta", marker='o', label='Gráfica 3') #datos experimentales
l_tglobal = plt.plot(x_fitted_global, y_fitted_global, linestyle='--', color='black', linewidth=2, 
                label = fr"Ajuste exponencial global: $f(x)= {a_global:.3f} e^{{ {b_global:.3f} x }}$") #línea de tendencia global 

plt.xlabel("Desplazamiento (m)", fontsize=12)
plt.ylabel("Fuerza (N)", fontsize=12)
plt.title("Fuerza vs Desplazamiento - Resumen", fontsize=14, fontweight= 'bold')
plt.legend(fontsize= 11)
plt.grid(True, linestyle='--', alpha=0.7)


#graficando la derivada de la función exponencial ajustada global para visualizar la sensibilidad del sismómetro a lo largo del rango de desplazamientos
#x_axis = np.linspace(0, 0.028, 200)
#y_axis = exp_derivative(x_axis, a_global, b_global)

#plt.figure(figsize=(10, 6))
#plt.plot(x_axis, y_axis, color='skyblue', linewidth=2)

#plt.xlabel("Desplazamiento (m)", fontsize=12)
#plt.ylabel("Sensibilidad (N/m)", fontsize=12)
#plt.title("Sensibilidad vs Desplazamiento (derivada)", fontsize=14, fontweight='bold')
#plt.legend([fr"Sensibilidad: $f'(x) = {a_global * b_global:.3f} e^{{ {b_global:.3f} x }}$"], fontsize=11)
#plt.grid(True, linestyle='--', alpha=0.7)

#-----------GRÁFICA LINEALIZADA----------------

#Creando la gráfica linealizada de la función exponencial para verificar la linealidad del comportamiento del sismómetro en el rango de desplazamientos medidos
#plt.figure(figsize=(10, 6))
#plt.plot(x_fitted_global, y_fitted_linealizado, color='blue', linestyle='-', linewidth=2)

#plt.xlabel("Desplazamiento (m)", fontsize=12)
#plt.ylabel("ln(Fuerza)-(ln(N))", fontsize=12)
#plt.title("Fuerza vs Desplazamiento - Linealización", fontsize=14, fontweight='bold')
#plt.legend([fr"Ajuste lineal: $ln(f) = {m_linealizado:.3f} x {c_linealizado:.3f}$"], fontsize=11)
#plt.grid(True, linestyle='--', alpha=0.7)


# Crear máscara para desplazamientos menores a 8 mm (0.008 m)
#mask_10mm = d_total <= 0.010
#d_total_10mm = d_total[mask_10mm]
#f_total_10mm = f_total[mask_10mm]

# Ajuste exponencial con los datos filtrados
#parametros_10mm, _ = curve_fit(linear, d_total_10mm, f_total_10mm)
#m_10mm, c_10mm = parametros_10mm
#print(f"Parámetros ajustados para datos <= 10 mm: m = {m_10mm}, c = {c_10mm}")

# Crear linea recta ajustada a los valores
#x_fitted_10mm = np.linspace(min(d_total_10mm), max(d_total_10mm), 300)
#y_fitted_10mm = linear(x_fitted_10mm, m_10mm, c_10mm)

# Graficar datos experimentales y ajuste
#plt.figure(figsize=(10, 6))
#plt.scatter(d_total_10mm, f_total_10mm, color="darkcyan", marker="o", label="Datos experimentales (≤ 10 mm)")
#plt.plot(x_fitted_10mm, y_fitted_10mm, linestyle="--", color="black", linewidth=2,
#         label=fr"Ajuste lineal: $f(x)= {m_10mm:.3f} x {c_10mm:.3f}$")

#plt.xlabel("Desplazamiento (m)", fontsize=12)
#plt.ylabel("Fuerza (N)", fontsize=12)
#plt.title("Fuerza vs Desplazamiento (≤ 10 mm)", fontsize=14, fontweight="bold")
#plt.legend(fontsize=11)
#plt.grid(True, linestyle="--", alpha=0.7)

# Linealización en el rango ≤ 10 mm
#ln_f_total_10mm = np.log(f_total_10mm)

#parametros_linealizados_10mm, _ = curve_fit(linear, d_total_10mm, ln_f_total_10mm)
#m2_10mm, c2_10mm = parametros_linealizados_10mm

#print(f"Parámetros linealizados (≤ 10 mm): m = {m2_10mm}, c = {c2_10mm}")
#print(f"Valor de k (pendiente en este rango) ≈ {m2_10mm}")

#Graficamos la linealización en el rango ≤ 10 mm
#x_fitted_linealizado_10mm = np.linspace(min(d_total_10mm), max(d_total_10mm), 300)
#y_fitted_linealizado_10mm = linear(x_fitted_linealizado_10mm, m2_10mm, c2_10mm)
#plt.figure(figsize=(10, 6))
#plt.plot(x_fitted_linealizado_10mm, y_fitted_linealizado_10mm, color='purple', linestyle='-', linewidth=2)

#plt.xlabel("Desplazamiento (m)", fontsize=12)
#plt.ylabel("ln(Fuerza)", fontsize=12)
#plt.title("Linealización de Fuerza vs Desplazamiento (≤ 10 mm)", fontsize=14, fontweight='bold')
#plt.legend([fr"Ajuste lineal: $ln(f) = {m2_10mm:.3f} x {c2_10mm:.3f}$"], fontsize=11)
#plt.grid(True, linestyle='--', alpha=0.7)




#Crear máscara para desplazamientos mayores o iguales de 14.75 mm y menores que 23 mm (0.01475 m y 0.0203 m)
mask_14mm = (d_total >= 0.01475) & (d_total < 0.0203)
d_total_14mm = d_total[mask_14mm]
f_total_14mm = f_total[mask_14mm]

#Ajuste exponencial con los datos filtrados
parametros_14mm, _ = curve_fit(linear, d_total_14mm, f_total_14mm)
m_14mm, c_14mm = parametros_14mm

print(f"Parámetros ajustados para datos ≥ 14.75 mm: m = {m_14mm}, c = {c_14mm}")

#Crear linea recta ajustada a los valores
x_fitted_14mm = np.linspace(min(d_total_14mm), max(d_total_14mm), 300)
y_fitted_14mm = linear(x_fitted_14mm, m_14mm, c_14mm)

#Graficar datos experimentales y ajuste
plt.figure(figsize=(10, 6))
plt.scatter(d_total_14mm, f_total_14mm, color="darkgreen", marker="o", label="Datos experimentales (≥ 14.75 mm)")
plt.plot(x_fitted_14mm, y_fitted_14mm, linestyle="--", color="black", linewidth=2,
         label=fr"Ajuste lineal: $f(x)= {m_14mm:.3f} x {c_14mm:.3f}$")

plt.xlabel("Desplazamiento (m)", fontsize=12)
plt.ylabel("Fuerza (N)", fontsize=12)
plt.title("Fuerza vs Desplazamiento (≥ 14.75 mm y < 20.3 mm)", fontsize=14, fontweight="bold")
plt.legend([fr"Ajuste lineal: $f(x)= {m_14mm:.3f} x {c_14mm:.3f}$"], fontsize=11)
plt.grid(True, linestyle="--", alpha=0.7)

plt.show()