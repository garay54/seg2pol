# seg2pol.py - Conversor de Segmentación a Polígonos YOLO

Este script convierte máscaras de segmentación semántica (formato PNG) a anotaciones en formato YOLO (polígonos) y filtra el dataset para mantener solo las imágenes que contienen grietas (cracks).

## 📋 Descripción

El script procesa un dataset de imágenes con sus máscaras de segmentación correspondientes y:
- **Filtra** las imágenes que contienen grietas (omite las que no tienen)
- **Convierte** las máscaras de píxeles a polígonos usando detección de contornos
- **Genera** archivos de etiquetas en formato YOLO (polígonos normalizados)
- **Copia** las imágenes correspondientes a una nueva carpeta organizada

## 🔧 Requisitos

Antes de ejecutar el script, asegúrate de tener instaladas las siguientes dependencias:

```bash
pip install opencv-python numpy tqdm
```

O instálalas todas a la vez:

```bash
pip install opencv-python numpy tqdm
```

## 📁 Estructura de Entrada

El script espera que el directorio de entrada tenga la siguiente estructura:

```
dataset/
└── valid/  (o train/, test/, etc.)
    ├── imagen1.jpg
    ├── imagen1_mask.png
    ├── imagen2.jpg
    ├── imagen2_mask.png
    └── ...
```

**Importante:**
- Las imágenes deben tener extensión `.jpg`
- Las máscaras deben tener el mismo nombre base seguido de `_mask.png`
- Las máscaras deben ser imágenes de segmentación semántica donde:
  - Píxel valor `1` = Grieta (Crack)
  - Píxel valor `2` = Bache (Pothole)
  - Píxel valor `0` = Fondo

## ⚙️ Configuración

Antes de ejecutar el script, edita las siguientes variables en `seg2pol.py`:

```python
# Línea 10: Directorio de entrada
DATASET_DIR = "dataset/valid"      # Cambia según tu carpeta

# Línea 11: Directorio de salida
OUTPUT_DIR = "dataset_valid"       # Nombre de la carpeta de salida
```

### Parámetros de Clases

El script está configurado para procesar solo grietas. Los parámetros actuales son:

```python
PIXEL_CRACK = 1          # Valor del píxel que representa grietas en la máscara
PIXEL_POTHOLE = 2        # Valor del píxel que representa baches (no se procesa)
CLASS_ID_CRACK = 0       # ID de clase en formato YOLO (crack = clase 0)
```

## 🚀 Uso

1. **Configura el script**: Edita las variables `DATASET_DIR` y `OUTPUT_DIR` según tus necesidades.

2. **Ejecuta el script**:
   ```bash
   python seg2pol.py
   ```

3. **Espera a que termine**: El script mostrará una barra de progreso mientras procesa las imágenes.

## 📤 Estructura de Salida

El script crea una nueva carpeta con la siguiente estructura:

```
dataset_valid/  (o el nombre que hayas configurado)
├── images/
│   ├── imagen1.jpg
│   ├── imagen2.jpg
│   └── ...
└── labels/
    ├── imagen1.txt
    ├── imagen2.txt
    └── ...
```

### Formato de las Etiquetas YOLO

Cada archivo `.txt` contiene una línea por cada polígono detectado:

```
0 x1 y1 x2 y2 x3 y3 ... xn yn
```

Donde:
- `0` = ID de la clase (grieta)
- `x1 y1 x2 y2 ...` = Coordenadas normalizadas del polígono (valores entre 0 y 1)

**Ejemplo:**
```
0 0.123456 0.234567 0.345678 0.456789 0.567890 0.678901
0 0.789012 0.890123 0.901234 0.012345 0.123456 0.234567
```

## 🔍 Cómo Funciona

1. **Búsqueda de imágenes**: El script busca todos los archivos `.jpg` en el directorio de entrada.

2. **Verificación de máscaras**: Para cada imagen, busca su máscara correspondiente (`nombre_mask.png`).

3. **Filtrado**: Verifica si la máscara contiene píxeles con valor `1` (grietas). Si no hay grietas, omite la imagen.

4. **Extracción de contornos**: Usa `cv2.findContours()` para detectar los bordes de las regiones de grietas.

5. **Normalización**: Convierte las coordenadas de píxeles absolutos a coordenadas normalizadas (0-1) requeridas por YOLO.

6. **Guardado**: Crea el archivo de etiqueta `.txt` y copia la imagen a la carpeta de salida.

## 📊 Ejemplo de Procesamiento

**Entrada:**
- `imagen.jpg` (imagen original)
- `imagen_mask.png` (máscara con grietas marcadas con valor 1)

**Procesamiento:**
- Detecta contornos de las grietas
- Convierte a polígonos normalizados

**Salida:**
- `images/imagen.jpg` (copia de la imagen)
- `labels/imagen.txt` (polígonos en formato YOLO)

## ⚠️ Notas Importantes

- El script **solo procesa grietas** (píxeles con valor 1). Los baches (valor 2) se ignoran.
- Solo se guardan imágenes que **contienen al menos una grieta**.
- Si una imagen no tiene su máscara correspondiente, se omite.
- Los contornos con menos de 3 puntos se descartan (no son polígonos válidos).

## 🛠️ Personalización

### Procesar Baches en lugar de Grietas

Si quieres procesar baches en lugar de grietas, cambia:

```python
PIXEL_CRACK = 2          # Cambiar a 2 para baches
CLASS_ID_CRACK = 1       # Cambiar el ID de clase si es necesario
```

### Procesar Ambas Clases

Para procesar tanto grietas como baches, necesitarías modificar el código para iterar sobre ambas clases.

## 📝 Ejemplo de Salida del Script

```
Filtrando dataset: 100%|████████████| 50/50 [00:05<00:00,  9.23it/s]

✅ Dataset filtrado completado.
Imágenes con grietas guardadas en: dataset_valid/images
Etiquetas YOLO guardadas en: dataset_valid/labels
```

## 🤝 Solución de Problemas

**Error: "No module named 'cv2'"**
- Instala OpenCV: `pip install opencv-python`

**Error: "No module named 'tqdm'"**
- Instala tqdm: `pip install tqdm`

**No se generan archivos de salida**
- Verifica que las máscaras tengan el formato correcto (`_mask.png`)
- Asegúrate de que las máscaras contengan píxeles con valor 1 (grietas)
- Verifica que la ruta `DATASET_DIR` sea correcta

**Las coordenadas están fuera de rango**
- Esto no debería pasar, pero si ocurre, verifica que las máscaras tengan el mismo tamaño que las imágenes originales

