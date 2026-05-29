import os
import json
from pdf2image import convert_from_path
from PIL import Image

# Fix 1: Desactiva el límite de tamaño de imagen
Image.MAX_IMAGE_PIXELS = None

from preprocess import OUTPUT_DIR as INPUT_DIR
from pipeline import procesar_texto
from zone_ocr import extraer_texto_por_zonas

def procesar_imagenes():
    """
    Modo Interactivo para guardar todo en resultadosActas.json y evitar duplicados
    Acepta tanto .jpg como .pdf
    """
    NOMBRE_JSON_FINAL = "resultadosActas.json"
    print("\n🚀 Iniciando modo interactivo de análisis...")
    print(f"Directorio de búsqueda: {INPUT_DIR}")

    while True:
        print("\n" + "="*70)
        entrada = input("👉 Ingresa el nombre del archivo (ej: doc_0001) o 'salir': ").strip()

        if entrada.lower() in ['salir', 'exit', 'q']:
            print("👋 Saliendo del analizador.")
            break

        nombre_archivo = entrada
        if not (entrada.lower().endswith(".jpg") or entrada.lower().endswith(".pdf")):
            if os.path.exists(os.path.join(INPUT_DIR, f"{entrada}.pdf")):
                nombre_archivo = f"{entrada}.pdf"
            elif os.path.exists(os.path.join(INPUT_DIR, f"{entrada}.jpg")):
                nombre_archivo = f"{entrada}.jpg"
            else:
                nombre_archivo = f"{entrada}.jpg"
        
        ruta = os.path.join(INPUT_DIR, nombre_archivo)

        if not os.path.exists(ruta):
            print(f"❌ ERROR: El archivo '{nombre_archivo}' no se encuentra en {INPUT_DIR}")
            print("Tip: Verifica que el nombre sea correcto.")
            continue

        resultados_actuales = []
        if os.path.exists(NOMBRE_JSON_FINAL):
            try:
                with open(NOMBRE_JSON_FINAL, "r", encoding="utf-8") as f:
                    contenido = f.read()
                    if contenido:
                        resultados_actuales = json.loads(contenido)
            except (json.JSONDecodeError, IOError):
                print("⚠️ Nota: resultadosActas.json está vacío o corrupto. Iniciando lista nueva.")
                resultados_actuales = []

        if any(item['archivo'] == nombre_archivo for item in resultados_actuales):
            print(f"⚠️ AVISO: El archivo '{nombre_archivo}' ya ha sido analizado previamente.")
            print("Saltando análisis para evitar duplicados en la base de datos.")
            continue

        print(f"\n📄 Analizando nuevo documento: {nombre_archivo}")
        print("-" * 30)

        try:
            if nombre_archivo.lower().endswith(".pdf"):
                print("🔄 Convirtiendo PDF a imagen para OCR...")
                # Fix 2: DPI reducido a 150 para evitar imágenes demasiado grandes
                imagenes_pdf = convert_from_path(ruta, first_page=1, last_page=1, dpi=150)
                zonas = extraer_texto_por_zonas(ruta)
            else:
                zonas = extraer_texto_por_zonas(ruta)
            
            texto_completo = zonas["superior"].strip()
        except Exception as e:
            print(f"❌ Error al procesar el archivo con OCR: {e}")
            continue

        print("=============================================================================================")
        print(f"========================== TEXTO OCR EXTRAÍDO DE {nombre_archivo} ==========================")
        print("=============================================================================================")
        print(texto_completo)

        datos_extraidos = procesar_texto(texto_completo)

        nuevo_registro = {
            "archivo": nombre_archivo,
            "datos": datos_extraidos
        }

        resultados_actuales.append(nuevo_registro)
        
        try:
            with open(NOMBRE_JSON_FINAL, "w", encoding="utf-8") as f:
                json.dump(resultados_actuales, f, indent=4, ensure_ascii=False)
            print(f"\n✅ Guardado exitosamente en {NOMBRE_JSON_FINAL}")
        except IOError as e:
            print(f"❌ Error crítico al escribir el archivo: {e}")

if __name__ == "__main__":
    procesar_imagenes()