# Simulación sistema masa–resorte–amortiguador

Simulación interactiva del sistema masa–resorte–amortiguador aplicada al diseño
de un transductor electromagnético uni-axial.

## Modelo matemático
El sistema se modela mediante la ecuación diferencial:

m x¨ + c x˙ + k x = 0

donde:
- m: masa del imán
- c: coeficiente de amortiguamiento
- k: constante elástica del resorte

## Características
- Simulación interactiva con Pygame
- Arrastre manual de la masa
- Visualización de desplazamiento, velocidad y aceleración
- Gráfica tipo osciloscopio en tiempo real

## Requisitos
- Python 3.9+
- pygame
- matplotlib

## Ejecución
```bash
pip install -r requirements.txt
python simulacion_masa_resorte.py
