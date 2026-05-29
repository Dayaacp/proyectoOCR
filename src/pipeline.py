#Aquí se controla todo el flujo, es el director del sistema.
#Carga imágen -> preprocesa imágen -> extrae texto -> muestra resultado
# Importamos módulos
# Aquí se controla todo el flujo (pipeline principal)

from regex_extractor import extraer_datos
from ai_extractor import completar_con_ia
import re

def validar_nota(valor):
    if valor is None: return None
    
    # Convertimos a string por si la IA mandó algo raro
    v_str = str(valor).strip().upper()

    # Aplicamos corrección manual antes de convertir a entero
    v_str = v_str.replace('O', '0').replace('I', '1').replace('L', '1')
    
    # Buscamos el primer número que aparezca
    match = re.search(r'\d{1,2}', v_str)
    if match:
        num = int(match.group())
        if 0 <= num <= 20:
            return num
    return None


def hay_datos_faltantes(datos):
    """
    Revisa si hay campos vacíos (None o "")
    """
    for valor in datos.values():
        if valor in [None, ""]:
            return True
    return False

def convertir_reporte_a_diccionario(reporte_texto):
    """
    Convierte el reporte visual de la IA en un diccionario limpio.
    """
    datos_ia = {}
    lineas = reporte_texto.split('\n')
    
    # Mapeo para normalizar los nombres de las claves al formato de tu proyecto
    mapeo = {
        "hora_de_inicio": "hora_inicio",
        "hora_de_fin": "hora_fin",
        "estudiante": "nombre_estudiante",
        "título_de_tesis": "titulo_tesis",
        "mención": "mencion"
    }

    for linea in lineas:
        if ":" in linea:
            partes = linea.split(":", 1)
            # Limpiamos la clave (quitamos guiones, espacios y tildes básicas)
            clave_sucia = partes[0].replace("-", "").strip().lower().replace(" ", "_")
            # Aplicamos el mapeo si existe, si no, usamos la clave limpia
            clave_final = mapeo.get(clave_sucia, clave_sucia)
            
            valor = partes[1].strip()
            
            # Solo guardamos si no es "null" o "no encontrado"
            if valor.lower() not in ["null", "no encontrado", ""]:
                datos_ia[clave_final] = valor
    return datos_ia


def procesar_texto(texto):
    """
    Pipeline de Auditoría Corregido:
    Extrae por Regex y, si falta algo, usa la IA para completar los campos en el JSON.
    """

    # 🔹 PASO 1: Ejecutar el Regex
    datos_regex = extraer_datos(texto)

    print("=============================================================================================")
    print("\n🧪 [SISTEMA] Resultados del motor Regex:")
    print("=============================================================================================")
    for k, v in datos_regex.items():
        print(f"   > {k}: {v}")

    # 🔹 PASO 2: Verificar si necesitamos a la IA
    if hay_datos_faltantes(datos_regex):
        print("\n                ⚠️ [AVISO] Faltan datos en el Regex. Consultando a la IA...")

        # Obtenemos el reporte en texto (el que sale bonito en terminal)
        reporte_ia_texto = completar_con_ia(texto)

        print("\n" + "="*50)
        print("=============================================================================================")
        print("🤖 REPORTE DE EXTRACCIÓN DE LA IA (Inspección Visual)")
        print("=============================================================================================")
        print(reporte_ia_texto)
        print("="*50 + "\n")

        # Esto es lo que recibirá ocr_engine.py para el JSON
        datos_para_guardar = convertir_reporte_a_diccionario(reporte_ia_texto)
        return datos_para_guardar

    else:
        print("\n✅ [LOG] El motor Regex fue suficiente para este documento.")
        return datos_regex