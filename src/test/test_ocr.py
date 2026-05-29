import cv2
import pytesseract

print("Inicio del script")

ruta_imagen = "data/raw/20250925130852_001.jpg"

print("Cargando imagen...")
imagen = cv2.imread(ruta_imagen)

if imagen is None:
    print("ERROR: No se pudo cargar la imagen")
    exit()

print("Imagen cargada")

imagen_gris = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)

print("Ejecutando OCR...")
texto = pytesseract.image_to_string(imagen_gris, lang="spa")

print("Texto detectado:\n")
print(texto)

print("Fin del script")