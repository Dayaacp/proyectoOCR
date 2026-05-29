# Importamos librerías
import re
from thefuzz import process, fuzz

# 🔹 Diccionario de correcciones OCR
reemplazos = {
    'Jniversidad': 'Universidad',
    'Mencién': 'Mención',
    'encion': 'Mención',
    'afio': 'año',
    'apla': 'apta'
}

def limpiar_texto(texto):
    for error, correccion in reemplazos.items():
        texto = texto.replace(error, correccion)
    return texto

def limpiar_texto_avanzado(texto):
    # Correcciones de números/letras invertidas
    texto = texto.replace("O", "0").replace("o", "0")
    texto = texto.replace("I", "1").replace("l", "1")
    texto = re.sub(r'\s+', ' ', texto)
    return texto

def formatear_hora(hora_str):
    if not hora_str: return None
    try:
        h = int(hora_str.split(":")[0])
        periodo = "pm" if h >= 12 else "am"
        return f"{hora_str} {periodo}"
    except:
        return hora_str

def convertir_fecha_a_numeros(texto_fecha):
    if not texto_fecha: return None
    numeros_palabras = {
        "dos mil diesiocho": "2018", "dos mil diesinueve": "2019",
        "dos mil veinte": "2020", "dos mil ventiuno": "2021",
        "dos mil ventidos": "2022", "dos mil ventitres": "2023",
        "dos mil veinticuatro": "2024", "dos mil veinticinco": "2025",
        "dos mil veintiseis": "2026", "dos mil veintisiete": "2027"
    }
    fecha_limpia = texto_fecha.lower()
    for palabra, numero in numeros_palabras.items():
        fecha_limpia = fecha_limpia.replace(palabra, numero)
    return fecha_limpia.strip()

def extraer_horas(texto):
    texto_n = limpiar_texto_avanzado(texto)
    horas = re.findall(r'(\d{1,2}[:.]\d{2})', texto_n)
    horas = [h.replace(".", ":") for h in horas]
    if len(horas) >= 2:
        return formatear_hora(horas[0]), formatear_hora(horas[-1])
    elif len(horas) == 1:
        return formatear_hora(horas[0]), None
    return None, None

def extraer_nota(texto):
    texto_n = limpiar_texto_avanzado(texto)
    match = re.search(r'\b(1\d|20|[0-9])\b', texto_n)
    if match:
        nota = int(match.group(1))
        if 0 <= nota <= 20: return nota
    return None

def limpiar_nombre(texto):

    if texto is None: return None
    texto = texto.replace("0", "O").replace("1", "I")
    texto = re.sub(r'[^A-ZÁÉÍÓÚÑ ]', '', texto)

    return re.sub(r'\s+', ' ', texto).strip() 

def buscar_ancla_difusa(texto, palabra_objetivo, umbral=80):
    palabras_del_texto = texto.split()
    if not palabras_del_texto:
        return palabra_objetivo
    
    resultado = process.extractOne(palabra_objetivo, palabras_del_texto, scorer=fuzz.partial_ratio)
    if resultado is None:
        return palabra_objetivo
    
    mejor_coincidencia, puntaje = resultado
    return mejor_coincidencia if puntaje >= umbral else palabra_objetivo

def extraer_datos(texto):
    # 1. Limpieza inicial
    texto = limpiar_texto(texto)
    datos = {}

    # 2. Hora inicio y fin
    hora_inicio, hora_fin = extraer_horas(texto)
    datos["hora_inicio"] = hora_inicio
    datos["hora_fin"] = hora_fin

    # 3. Fecha homogenizada (Corregido: usamos 'texto')
    match_fecha = re.search(r'(\d{1,2}\s+de\s+\w+\s+de\s+[\w\s\d]+)', texto, re.IGNORECASE)
    if match_fecha:
        datos["fecha"] = convertir_fecha_a_numeros(match_fecha.group(1))
    else:
        datos["fecha"] = None

    # 4. Lugar mejorado con Fuzzy y Escape
    ancla_inicio = buscar_ancla_difusa(texto, "reunidos")
    ancla_fin = buscar_ancla_difusa(texto, "Jurado")
    patron_lugar = fr'{re.escape(ancla_inicio)}.*?en el\s+(.*?)\s+el {re.escape(ancla_fin)}'
    lugar = re.search(patron_lugar, texto, re.IGNORECASE | re.DOTALL)
    datos["lugar"] = lugar.group(1).strip() if lugar else None

    # 5. Jurados y asesor
    patron_grados = r'(?:Dr\.|Dra\.|Mg\.|M.Cs\.|Lic\.|Ing\.|DR\.|DRA\.|MG\.|MCS\.|LIC\.|ING\.|Mgtr\.|Mtro\.|Mtra\.)'
    jurados = re.findall(fr'{patron_grados}\s+([A-ZÁÉÍÓÚÑ ]+)', texto)

    # --- Ahora (Más seguro) ---
    if len(jurados) >= 4:
        # Verificamos que jurados[3] tenga al menos 2 elementos si es una lista de listas
        if isinstance(jurados[3], (list, tuple)) and len(jurados[3]) > 1:
            datos["asesor"] = limpiar_nombre(jurados[3][1])
        else:
            datos["asesor"] = "No detectado (formato inesperado)"
    else:
        datos["asesor"] = "No detectado (insuficientes jurados)"
        print(f"⚠️ Advertencia: Solo se encontraron {len(jurados)} jurados.")

    # 6. Título tesis y Estudiante
    titulo = re.search(r'titulada:\s*(.*?)\s*presentada por', texto, re.IGNORECASE)
    datos["titulo_tesis"] = titulo.group(1).strip() if titulo else None

    ancla_nombre = buscar_ancla_difusa(texto, "presentada por")
    nombre_est = re.search(fr'{re.escape(ancla_nombre)}\s+.*?,\s*([A-ZÁÉÍÓÚÑ ]+)', texto)
    datos["nombre_estudiante"] = limpiar_nombre(nombre_est.group(1)) if nombre_est else None

    # 7. Datos académicos
    datos["grado"] = (re.search(r'acredita como\s+(.*?)\,', texto) or [None, None])[1]
    datos["facultad"] = (re.search(r'Facultad de\s+(.*?),', texto) or [None, None])[1]
    datos["mencion"] = (re.search(r'Mención\s+(.*?)\.', texto) or [None, None])[1]
    datos["nota"] = extraer_nota(texto)

    # 8. Resultado estricto (Corregido: usamos 'texto')
    busqueda = re.search(r'(APROBADO|DESAPROBADO|APROBADA|DESAPROBADA)', texto, re.IGNORECASE)
    if busqueda:
        encontrado = busqueda.group(1).upper()
        if "APROBA" in encontrado and "DES" not in encontrado:
            datos["resultado"] = "APROBADO"
        elif "DESAPROBA" in encontrado:
            datos["resultado"] = "DESAPROBADO"
        else:
            datos["resultado"] = None
    else:
        datos["resultado"] = None

    return datos

