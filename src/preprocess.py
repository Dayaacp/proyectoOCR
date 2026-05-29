import os
import cv2
import random
import numpy as np
from pdf2image import convert_from_path
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from PIL import Image
import tempfile

# Rutas
INPUT_DIR = "data/raw"
OUTPUT_DIR = "data/processed"

os.makedirs(INPUT_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

contador = 1


def generar_nombre_base():
    global contador
    nombre = f"doc_{contador:04d}"
    contador += 1
    return nombre


def guardar_resultado(img_procesada, nombre_base):
    """
    Guarda la imagen procesada como JPG (70%) o PDF (30%) aleatoriamente.
    """
    es_pdf = random.random() < 0.30

    if es_pdf:
        nombre = f"{nombre_base}.pdf"
        salida_path = os.path.join(OUTPUT_DIR, nombre)

        img_pil = Image.fromarray(img_procesada)

        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
            tmp_path = tmp.name
            img_pil.save(tmp_path, format="JPEG", quality=95)

        h_px, w_px = img_procesada.shape[:2]
        w_pt = w_px * 72 / 200
        h_pt = h_px * 72 / 200

        c = canvas.Canvas(salida_path, pagesize=(w_pt, h_pt))
        c.drawImage(tmp_path, 0, 0, width=w_pt, height=h_pt)
        c.save()

        os.remove(tmp_path)
        tipo = "PDF"
    else:
        nombre = f"{nombre_base}.jpg"
        salida_path = os.path.join(OUTPUT_DIR, nombre)
        cv2.imwrite(salida_path, img_procesada)
        tipo = "JPG"

    print(f"✅ Guardado como {tipo}: {nombre}")


def corregir_inclinacion(img):
    """
    Detecta el ángulo del texto y endereza la imagen.
    """
    coords = np.column_stack(np.where(img == 0))
    if len(coords) == 0:
        return img

    angle = cv2.minAreaRect(coords)[-1]

    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle

    (h, w) = img.shape[:2]
    centro = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D(centro, angle, 1.0)
    img_rotada = cv2.warpAffine(
        img, M, (w, h),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=255
    )
    return img_rotada


def aplicar_filtros_avanzados(img_gray):
    """
    Versión ALTA PRECISIÓN: Elimina grises, blanquea fondo y engrosa texto.
    """
    # 1. REDIMENSIONAMIENTO (2x)
    img = cv2.resize(img_gray, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)

    # 2. NORMALIZACIÓN DE ILUMINACIÓN
    img = cv2.normalize(img, None, 0, 255, cv2.NORM_MINMAX)

    # 3. CLAHE (Contraste Adaptativo)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    img = clahe.apply(img)

    # 4. BINARIZACIÓN DE OTSU
    _, th = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # 5. DESKEW (después de binarizar)
    th = corregir_inclinacion(th)

    # 6. EROSIÓN (Efecto "Negrita")
    kernel = np.ones((2, 2), np.uint8)
    th = cv2.erode(th, kernel, iterations=1)

    # 7. FILTRO DE MEDIANA (Limpieza final)
    th = cv2.medianBlur(th, 3)

    return th


def procesar_imagen(ruta_imagen):
    img = cv2.imread(ruta_imagen, cv2.IMREAD_GRAYSCALE)
    if img is None:
        print(f"⚠️ Error leyendo: {ruta_imagen}")
        return

    th = aplicar_filtros_avanzados(img)
    nombre_base = generar_nombre_base()
    guardar_resultado(th, nombre_base)


def procesar_pdf(ruta_pdf):
    paginas = convert_from_path(ruta_pdf, dpi=200)

    for i, pagina in enumerate(paginas):
        img_gray = cv2.cvtColor(np.array(pagina), cv2.COLOR_RGB2GRAY)
        th = aplicar_filtros_avanzados(img_gray)
        nombre_base = generar_nombre_base()
        guardar_resultado(th, nombre_base)


def recorrer_archivos():
    for root, _, files in os.walk(INPUT_DIR):
        for file in sorted(files):  # sorted para procesar en orden alfabético
            ruta = os.path.join(root, file)
            if file.lower().endswith((".jpg", ".jpeg", ".png")):
                procesar_imagen(ruta)
            elif file.lower().endswith(".pdf"):
                procesar_pdf(ruta)


if __name__ == "__main__":
    recorrer_archivos()