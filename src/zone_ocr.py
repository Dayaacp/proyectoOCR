import cv2
import pytesseract
import os
from pdf2image import convert_from_path

def extraer_texto_por_zonas(ruta_archivo):
    """
    Analiza la imagen o PDF. Si es PDF, lo convierte temporalmente a JPG.
    """
    ruta_a_procesar = ruta_archivo
    es_pdf = ruta_archivo.lower().endswith(".pdf")
    temp_image = None

    # --- LÓGICA PARA PDF ---
    if es_pdf:
        try:
            # Convertimos la primera página a una imagen de alta calidad (300 DPI es ideal para OCR)
            paginas = convert_from_path(ruta_archivo, dpi=300, first_page=1, last_page=1)
            if paginas:
                temp_image = ruta_archivo.replace(".pdf", "_temp.jpg")
                paginas[0].save(temp_image, "JPEG")
                ruta_a_procesar = temp_image
        except Exception as e:
            print(f"❌ Error al convertir PDF: {e}")
            return {"superior": "", "media": "", "inferior": ""}

    # --- PROCESO ORIGINAL DE OPENCV ---
    imagen = cv2.imread(ruta_a_procesar, cv2.IMREAD_GRAYSCALE)

    if imagen is None:
        print(f"❌ Error: No se pudo leer la imagen en {ruta_a_procesar}")
        return {"superior": "", "media": "", "inferior": ""}

    config = r'--oem 3 --psm 3'
    texto_completo = pytesseract.image_to_string(imagen, lang='spa', config=config)

    # --- LIMPIEZA ---
    if es_pdf and temp_image and os.path.exists(temp_image):
        os.remove(temp_image)  # Borramos la imagen temporal

    return {
        "superior": texto_completo, 
        "media": "", 
        "inferior": ""
    }