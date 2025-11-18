import os
import cv2
import numpy as np
from tqdm import tqdm
import shutil

# ======================================================
# CONFIGURACIÓN
# ======================================================
DATASET_DIR = "dataset/valid"      # Carpeta con .jpg y .png (_mask)
OUTPUT_DIR = "dataset_valid" # Nueva carpeta filtrada
LABEL_DIR = os.path.join(OUTPUT_DIR, "labels")
IMAGE_DIR = os.path.join(OUTPUT_DIR, "images")

os.makedirs(LABEL_DIR, exist_ok=True)
os.makedirs(IMAGE_DIR, exist_ok=True)

# ======================================================
# PARÁMETROS DE CLASES
# ======================================================
PIXEL_CRACK = 1
PIXEL_POTHOLE = 2
CLASS_ID_CRACK = 0   # En las etiquetas YOLO, crack = clase 0

# ======================================================
# PROCESAMIENTO
# ======================================================
jpg_files = [f for f in os.listdir(DATASET_DIR) if f.lower().endswith(".jpg")]

for img_name in tqdm(jpg_files, desc="Filtrando dataset"):
    base_name = os.path.splitext(img_name)[0]
    mask_name = f"{base_name}_mask.png"
    mask_path = os.path.join(DATASET_DIR, mask_name)
    img_path = os.path.join(DATASET_DIR, img_name)

    if not os.path.exists(mask_path):
        continue

    mask = cv2.imread(mask_path, cv2.IMREAD_UNCHANGED)
    if mask is None:
        continue

    # Convertir a monocanal si tiene 3 canales
    if len(mask.shape) == 3:
        mask = mask[:, :, 0]

    # Verificar si hay grietas (píxeles con valor 1)
    has_crack = np.any(mask == PIXEL_CRACK)
    if not has_crack:
        continue  # omitir si no hay grietas

    h, w = mask.shape
    label_lines = []

    # Procesar solo la clase de grieta
    crack_mask = (mask == PIXEL_CRACK).astype(np.uint8)
    if cv2.countNonZero(crack_mask) > 0:
        contours, _ = cv2.findContours(crack_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for contour in contours:
            if len(contour) < 3:
                continue
            contour = contour.squeeze()
            if len(contour.shape) != 2:
                continue

            # Normalizar coordenadas
            polygon = []
            for x, y in contour:
                polygon.extend([x / w, y / h])

            line = f"{CLASS_ID_CRACK} " + " ".join([f"{v:.6f}" for v in polygon])
            label_lines.append(line)

    # Guardar nueva etiqueta y copiar imagen
    if label_lines:
        label_path = os.path.join(LABEL_DIR, f"{base_name}.txt")
        with open(label_path, "w") as f:
            f.write("\n".join(label_lines))

        shutil.copy(img_path, os.path.join(IMAGE_DIR, img_name))

print("\n✅ Dataset filtrado completado.")
print(f"Imágenes con grietas guardadas en: {IMAGE_DIR}")
print(f"Etiquetas YOLO guardadas en: {LABEL_DIR}")
