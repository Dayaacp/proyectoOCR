import requests
import json
import re

URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:3b"

def limpiar_texto_para_ia(texto):
    """
    Limpieza SEGURA: solo normaliza espacios y quita ruido visual.
    NO reemplaza letras por números — eso es tarea de la IA, no del preprocesador.
    """
    # Solo normalizamos espacios y caracteres de control
    texto = re.sub(r'\s+', ' ', texto)
    # Quitamos caracteres que no aportan nada (pero NO tocamos O, o, I, l)
    texto = re.sub(r'[^\w\sÁÉÍÓÚÑáéíóúñ:(),.\-]', '', texto)
    return texto.strip()

def completar_con_ia(texto):
    texto_limpio = limpiar_texto_para_ia(texto)

    prompt = f"""
Eres un transcriptor experto de actas académicas peruanas. Tu tarea es extraer información del texto OCR y devolverla en el formato indicado.

REGLAS:
- Si no encuentras un dato, no lo dejes en none, escribe exactamente: NO ENCONTRADO
- No inventes nombres ni fechas.
- Para la NOTA: busca el número entre paréntesis o escrito en letras en el último párrafo (ej. QUINCE → 15, DIECISIETE → 17).
- Para HORAS: la de inicio aparece al principio ("Siendo las...") y la de fin al final del acta.
- Los nombres de personas deben ir con mayúscula inicial en cada palabra (ej. Juan Carlos Pérez López).

ALERTAS OCR — aplica corrección lógica según contexto:
- La letra 'O' puede aparecer como '0' en números (ej. '2O' → '20', '1O' → '10').
- La 'I' mayúscula o 'l' minúscula puede aparecer como '1' en números (ej. 'IS' como nota → '15').
- Estos errores solo aplican a números, NO a nombres ni palabras.

TEXTO DEL ACTA:
{texto_limpio}

FORMATO DE SALIDA OBLIGATORIO (una clave por línea, sin viñetas ni guiones al inicio):
Estudiante: [Nombre Completo]
Titulo_tesis: [Título completo]
Hora_inicio: [HH:MM]
Hora_fin: [HH:MM]
Fecha: [DD de Mes de YYYY]
Lugar: [Lugar]
Jurado1: [Nombre]
Jurado2: [Nombre]
Jurado3: [Nombre]
Asesor: [Nombre]
Grado: [Nombre del grado]
Facultad: [Nombre de la facultad]
Mencion: [Nombre de la mención]
Nota: [Número del 01 al 20]
Resultado: [APROBADO o DESAPROBADO]
"""

    response = requests.post(
        URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1,
                "num_ctx": 4096
            }
        }
    )
    data = response.json()
    return data["response"]