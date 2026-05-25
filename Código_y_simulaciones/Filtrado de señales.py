import serial
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks, savgol_filter
import time

# CONFIGURACIÓN
PORT = "COM4"     
BAUD = 115200

WINDOW_SECONDS = 10
MAX_SAMPLES = 10000

N_PICOS = 30 #maximo # de picos

# SERIAL
ser = serial.Serial(PORT, BAUD, timeout=0.05)

time.sleep(2)

# VECTORES
t_data = []
v_data = []

# MODO INTERACTIVO
plt.ion() #Actualiza la grafica en tiempo real

fig, axs = plt.subplots(3, 1, figsize=(12, 10))

ax1, ax2, ax3 = axs

# FUNCIÓN DE ANÁLISIS

def analizar_senal(t, v):

    if len(t) < 100: #factor de seguridad no menos de 100 datoss
        return None

    t = np.array(t)
    v = np.array(v)


    # FILTRO DE RUIDO

    # Savitzky-Golay
    if len(v) > 31:
        v_filt = savgol_filter(v, 31, 3)
    else:
        v_filt = v.copy()

    # QUITAR OFFSET DC

    v_dc = np.mean(v_filt)

    v_proc = v_filt - v_dc

    dt = np.mean(np.diff(t)) #Tiempo promedio enttre muesstras

    if dt <= 0: #factor de sseguridad
        return None


    # DETECCIÓN PRELIMINAR
    amp_max = np.max(np.abs(v_proc))

    if amp_max <= 0: #factor de sseguridad
        return None

    peaks_temp, _ = find_peaks(
        np.abs(v_proc),
        distance=max(1, int(0.002 / dt))
    )

    if len(peaks_temp) < 3: #factor de sseguridad
        return None

    #calculo promedio
    diffs = np.diff(t[peaks_temp])

    T_aprox = np.median(diffs)

    distance_samples = max(1, int(0.5 * T_aprox / dt))


    # PICOS REALES
 
    peaks, props = find_peaks(
        v_proc,
        distance=distance_samples,
        prominence=amp_max * 0.10,
        height=amp_max * 0.05
    )

    if len(peaks) < 3: #factor de sseguridad
        return None

    t_peaks = t[peaks]

    V_peaks = np.abs(v_proc[peaks])

    # Limitar número
    if len(V_peaks) > N_PICOS:

        t_peaks = t_peaks[:N_PICOS]
        V_peaks = V_peaks[:N_PICOS]
        peaks = peaks[:N_PICOS]

    # DECREMENTO LOGARÍTMICO
    n = np.arange(len(V_peaks))

    lnV = np.log(V_peaks)

    coef = np.polyfit(n, lnV, 1)

    pendiente = coef[0]

    intercepto = coef[1]

    delta = -pendiente

    # FACTOR DE AMORTIGUAMIENTO
    zeta = delta / np.sqrt(4*np.pi**2 + delta**2)

    # FRECUENCIAS
    Td = np.mean(np.diff(t_peaks)) #periodo promedio

    omega_d = 2*np.pi / Td #frecuencia angular amortiguado

    omega_n = omega_d / np.sqrt(1 - zeta**2) #frecuenccia angular natural


    # ENVOLVENTE EXPONENCIAL

    t_rel = t_peaks - t_peaks[0]

    t_smooth = np.linspace(0, t_rel[-1], 300) # malla suavizada

    trend = np.exp(intercepto - (delta / Td) * t_smooth) #la urva exponencial

    return {
        "t": t,
        "v": v,
        "v_filt": v_filt,
        "peaks": peaks,
        "t_peaks": t_peaks,
        "V_peaks": V_peaks,
        "lnV": lnV,
        "coef": coef,
        "delta": delta,
        "zeta": zeta,
        "Td": Td,
        "omega_d": omega_d,
        "omega_n": omega_n,
        "t_smooth": t_smooth,
        "trend": trend
    }

# LOOP PRINCIPAL

try:

    while True:

        # LEER SERIAL

        while ser.in_waiting:

            line = ser.readline().decode(errors="ignore").strip() #factor de sseguridad

            if not line: #factor de sseguridad
                continue

            parts = line.split(",")

            if len(parts) != 2: #factor de sseguridad, tiempo voltaje
                continue

            try:

                t_val = float(parts[0])

                v_val = float(parts[1])

                t_data.append(t_val) #guardar el valor float

                v_data.append(v_val)

            except:
                continue

        # LIMITAR BUFFER

        if len(t_data) > MAX_SAMPLES:

            t_data = t_data[-MAX_SAMPLES:]

            v_data = v_data[-MAX_SAMPLES:]

        if len(t_data) < 100:
            continue

        t_arr = np.array(t_data)

        v_arr = np.array(v_data)

  
        # VENTANA RECIENTE

        t_now = t_arr[-1]
        mask = t_arr >= (t_now - WINDOW_SECONDS) #puntoss en ultimos 10 segundo
        t_win = t_arr[mask]
        v_win = v_arr[mask]

        # ANALIZAR
        res = analizar_senal(t_win, v_win)

        if res is None:
            continue

        # GRÁFICA 1
        ax1.clear()
        ax1.plot(res["t"], res["v"], alpha=0.4, label="Original")
        ax1.plot(res["t"], res["v_filt"], label="Filtrada")
        # puntos maximos en rojo
        ax1.plot(
            res["t"][res["peaks"]],
            res["v_filt"][res["peaks"]],
            "ro",
            label="Picos"
        )

        ax1.set_title("Señal en tiempo real")
        ax1.set_xlabel("Tiempo [s]")
        ax1.set_ylabel("Voltaje [V]")
        ax1.grid(True)
        ax1.legend()

        # GRÁFICA 2

        ax2.clear()

        n = np.arange(len(res["V_peaks"]))

        ax2.plot(n, res["lnV"], "o", label="ln(Vn)")

        fit = np.polyval(res["coef"], n) #graficca la recta ajustada calculada

        ax2.plot(n, fit, label="Ajuste")

        ax2.set_title("ln(Vn)")

        ax2.grid(True)

        ax2.legend()

        
        # GRÁFICA 3
        ax3.clear()

        t_rel = res["t_peaks"] - res["t_peaks"][0]

        ax3.plot(t_rel, res["V_peaks"], "o", label="Picos")

        #grafico de envolvente teorica
        ax3.plot(
            res["t_smooth"],
            res["trend"],
            label="Exponencial"
        )

        ax3.set_title("Envolvente exponencial")

        ax3.grid(True)

        ax3.legend()

        # TEXTO
        texto = (
            f"δ = {res['delta']:.6f}\n"
            f"ζ = {res['zeta']:.6f}\n"
            f"Td = {res['Td']:.6f} s\n"
            f"ωd = {res['omega_d']:.3f} rad/s\n"
            f"ωn = {res['omega_n']:.3f} rad/s\n"
        )

        fig.suptitle(texto, fontsize=11)
        plt.tight_layout()
        plt.pause(0.01)

except KeyboardInterrupt: #si se presiona Ctrl+C se sale del programa

    print("Programa detenido.")

finally:

    ser.close()

    plt.ioff()

    plt.show()