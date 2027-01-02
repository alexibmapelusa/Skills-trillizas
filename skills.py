import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import gspread
from fpdf import FPDF
from urllib.parse import quote
import re
from datetime import datetime, timedelta, timezone
from escalas_presentacion import crear_semaforo, tramo_de_nota, convertir_nota, sistema_de_ubicacion, escala_del_sistema, valor_en_sistema, inicio_del_eje


# ============================== CONFIGURACIÓN ==============================
# ⚠️ Los tres valores marcados con ⚠️ hay que ponerlos antes de subir el archivo.

sheet_id = "1d6wWm4k2nFK48OSa8P9-LZ_SnrE6TrzR4eYQtKqpiYo"   # libro de siempre, el antiuguo Skills (público por enlace)

# ⚠️ ID del libro Resultados_Competencias_College
SHEET_COLLEGE_MATH_12 = "1DMulgmqCyjeSZVA521atqPu91R-49d-l04UJiLeclP0"         
# ⚠️ ID del libro Resultados_Competencias_Algebra_Lineal
SHEET_UNIVERSITY_ALGEBRA_LINEAL = "1MjLbF2iv3w-jm4mV_Cw-OpKJkd2_qYfrfIfNRi2dUcc"

# Los códigos de acceso NO viven en este archivo: se leen de st.secrets (repositorio público).
# llaves_acceso: {código de acceso: nombre de la pestaña} del flujo antiguo.
llaves_acceso = dict(st.secrets["llaves_acceso"])

# ESTUDIANTES_COLLEGE: {código de acceso: nombre del estudiante en MAYÚSCULAS,
# igual que la columna Estudiante del archivo Resultados_Competencias_College}.
ESTUDIANTES_COLLEGE = dict(st.secrets["estudiantes_college"])

# ESTUDIANTES_UNIVERSITY_ALGEBRA_LINEAL: {código de acceso: nombre del estudiante en MAYÚSCULAS,
# igual que la columna Estudiante del archivo de resultados de Álgebra Lineal}.
ESTUDIANTES_UNIVERSITY_ALGEBRA_LINEAL = dict(st.secrets.get("estudiantes_algebra_lineal", {}))

#
# (título del botón, enlace PRELLENADO del Form con NOMBRE_AQUI en el campo del nombre)  
SENSORES_COLLEGE_MATH_12 = [
    
    ("📐 Sensor Diagnóstico 1 · Functions & Graphs", "https://docs.google.com/forms/d/e/1FAIpQLSdHkqBz2gI8IbcdqKL2h9eDHOmbgotVtCjsT8Hv3scRwvpRhw/viewform?usp=pp_url&entry.359099417=NOMBRE_AQUI"),   # ⚠️ enlace del Form
    ("📐 Sensor Diagnóstico 2 · Non Linear Functions & Graphs", "https://docs.google.com/forms/d/e/1FAIpQLSdGVx0FiCD40TIsOHnqj9Tj10RdzH6E8rGP5hDvSab_PpNWBA/viewform?usp=pp_url&entry.956039767=NOMBRE_AQUI"),   # ⚠️ enlace del Form
    ("📐 Sensor Diagnóstico 3 · Function Foundations & Logarithms", "https://docs.google.com/forms/d/e/1FAIpQLScWHtRpZtXAwPz4FyOJe4aUJGaKIIrTFrP0CJlUR7ElhMFDUg/viewform?usp=pp_url&entry.702670253=NOMBRE_AQUI"),   # ⚠️ enlace del Form
    ("🔍 Sensor Seguimiento 1 · Symmetry, Absolute Value & Graph Reading", "https://docs.google.com/forms/d/e/1FAIpQLSeiIJe45L7GoaIKkV5YVwy-H4_rdkeLHTz4Hpju5YMdl5qArA/viewform?usp=pp_url&entry.960804988=NOMBRE_AQUI"),   # ⚠️ enlace del Form
    ("🔍 Sensor Seguimiento 2 · Symmetry, Absolute Value & Graphs", "https://docs.google.com/forms/d/e/1FAIpQLSe0Q4Ayc9DuTJEigp5uBJLyiKbmRPiORPt4c4p1jeOXlN_5-g/viewform?usp=pp_url&entry.56569486=NOMBRE_AQUI"),   # ⚠️ enlace del Form
    ("🔍 Sensor Seguimiento 3 · Symmetry, Absolute Value, Graphs & Exponentials", "https://docs.google.com/forms/d/e/1FAIpQLScve5HtBUISoNrnatiyLXUhZKodXjyOp7uUtj2w27tnGJ9MIw/viewform?usp=pp_url&entry.439542111=NOMBRE_AQUI"),   # ⚠️ enlace del Form
    ("🔍 Sensor Seguimiento 4 · Quadratics, Cubics, Substitution & Transformations", "https://docs.google.com/forms/d/e/1FAIpQLSd8lXtdv61kGj_B8XNyLLigcyEe1YBCZ3dwAYgWvZUSmus0KQ/viewform?usp=pp_url&entry.396225349=NOMBRE_AQUI"),   # ⚠️ enlace del Form
    ("🔍 Sensor Seguimiento 5 · Symmetry, Absolute Value, Graphs & Exponentials", "https://docs.google.com/forms/d/e/1FAIpQLSdJIrLrYy045qTWXkvX8XOQ-TKAaOCu71HdY04qKgvWXNJwsg/viewform?usp=pp_url&entry.439542111=NOMBRE_AQUI"),   # ⚠️ enlace del Form
    ("🔍 Sensor Seguimiento 6 · Quadratics, Cubics, Substitution & Transformations", "https://docs.google.com/forms/d/e/1FAIpQLScy0xs5yQo385rKK16H69YYJm_d-LXRFlv_7ZnXR9jYf67_tw/viewform?usp=pp_url&entry.1411199273=NOMBRE_AQUI"),  # ⚠️ enlace del Form
    ("🔍 Sensor Seguimiento 7 · Functions, Logarithms & Algebra", "https://docs.google.com/forms/d/e/1FAIpQLScsPoOMxItHmmt_eO7bRfM-fzrdlIikznSIHNsOzKgp0XPaEA/viewform?usp=pp_url&entry.1358430619=NOMBRE_AQUI"),  # ⚠️ enlace del Form
    ("🔍 Sensor Seguimiento 8 · Functions, Logarithms & Algebra", "https://docs.google.com/forms/d/e/1FAIpQLSdk2n3q1wHdeVvroXLn_5GrlS1kuQebt12V2HNGe0LNqm18WA/viewform?usp=pp_url&entry.248558677=NOMBRE_AQUI"),   # ⚠️ enlace del Form
    ("📝 Sensor Evaluacion 1 · Functions, Graphs, Logarithms & Algebra", "https://docs.google.com/forms/d/e/1FAIpQLSfVcahiQHm747cOKghm8ByQZdwkIsTNlXP_YFBs1K4mHYe5kg/viewform?usp=pp_url&entry.2052445260=NOMBRE_AQUI"),   # ⚠️ enlace del Form
    ("📝 Sensor Evaluacion 2 · Functions, Graphs, Logarithms & Algebra", "https://docs.google.com/forms/d/e/1FAIpQLSdtFapaqtX7OTJs_edI_WPr4CZzB9x0q-JzzQ4FMy9IyVw3oA/viewform?usp=pp_url&entry.1563507997=NOMBRE_AQUI"),   # ⚠️ enlace del Form
]

# 
# Sensores de Álgebra Lineal, en el orden de la secuencia: diagnósticos, seguimientos, evaluaciones.
# (título del botón, enlace PRELLENADO del Form con NOMBRE_AQUI en el campo del nombre).
# El título debe llevar "Diagnóstico", "Seguimiento" o "Evaluación": de ahí salen los minutos.
SENSORES_UNIVERSITY_ALGEBRA_LINEAL = [
    ("📐 Sensor Diagnóstico 1 · Foundations & Prerequisites", "https://docs.google.com/forms/d/e/1FAIpQLSdCq1UVrcRCfjWZHY95lPnseu4LDhkkdRiVb-tRMWAoSlOCGQ/viewform?usp=pp_url&entry.990410487=NOMBRE_AQUI"),
    ("📐 Sensor Diagnóstico 2 · Euclidean Vector Space", "https://docs.google.com/forms/d/e/1FAIpQLSfhsgdQgeu9tYYrqmtxxBHNoRtsSEdOazABQ-asOeFTh2jY1Q/viewform?usp=pp_url&entry.1992191281=NOMBRE_AQUI"),
    ("📐 Sensor Diagnóstico 3 · Orthogonal Maps", "https://docs.google.com/forms/d/e/1FAIpQLSdJOl6cQUFdMj31jk4chM8dpERkVX3Q80B73Y1zqCrG9kC1bw/viewform?usp=pp_url&entry.826106659=NOMBRE_AQUI"),   
    ("🔍 Sensor Seguimiento 1 · Linear Maps & Exact Calculation", "https://docs.google.com/forms/d/e/1FAIpQLSfFO9bkq2AfSVVC6bmEj_YHIE9fCDpap_Mh19QeY_QyZTrNhw/viewform?usp=pp_url&entry.2069970590=NOMBRE_AQUI"),   # ⚠️ enlace del Form
    ("🔍 Sensor Seguimiento 2 · Least Squares & Orthogonal Diagonalization", "https://docs.google.com/forms/d/e/1FAIpQLSd9bpZDKyxuG9AY9qaH0O0Gri7x6dEdr_AJ0V3ZR0vJJvC-Fw/viewform?usp=pp_url&entry.1315473670=NOMBRE_AQUI"),   # ⚠️ enlace del Form
    
    # ⚠️ Cuando estén listos, agrega aquí en orden: Seguimiento 1 a 5 o 6 (🔍) y Evaluación 1 y 2 (📝).
]

# Sensores Botón de Perception (sale de la lista ordenada: tiene su propia regla). Mismo formato: (título, enlace).
PERCEPCION_1 = ("🧠 Percepcion 1·", "https://docs.google.com/forms/d/e/1FAIpQLSf3-PzmfdPdyp4ZT0wGUoy2VEjM7uszJmyDnTsItj2gczO7eA/viewform?usp=pp_url&entry.2022576095=NOMBRE_AQUI")

# Horas de espera entre un sensor y el siguiente (desde la Fecha_Respuesta del sensor anterior).
HORAS_ESPERA_MATH = 24
HORAS_ESPERA_LIN = 10
# Colombia no tiene horario de verano: UTC-5 fijo (hora de Bogotá aunque Streamlit Cloud tenga otra).
ZONA_BOGOTA = timezone(timedelta(hours=-5))

# Perfil de escalas_presentacion.py que usa este reporte.
PERFIL_COLLEGE = "college"
PERFIL_UNIVERSITY = "university"
# NOTA: "perfil" y "tipo_cliente" hoy dicen casi lo mismo (el tipo de usuario). Se dejan separados a propósito:
# "perfil" lo usa escalas_presentacion.py; "tipo_cliente" lo usan el Glosario_Competencias y el PDF.
# Más adelante se pueden unificar si siguen siendo equivalentes.
# PROGRAMAS: una entrada por asignatura. Agregar una asignatura = agregar una entrada aquí.
# "tipo_cliente" debe ser IGUAL al que pasas a publicar_resultados (columna Tipo_Cliente del glosario).
PROGRAMAS = {
    "college_math": {
        "estudiantes": ESTUDIANTES_COLLEGE,
        "perfil": PERFIL_COLLEGE,
        "tipo_cliente": "College",
        "libro": SHEET_COLLEGE_MATH_12,
        "sensores": SENSORES_COLLEGE_MATH_12,
        "percepcion": PERCEPCION_1,
        "horas_espera": HORAS_ESPERA_MATH,
        "titulo": "Matemáticas College",
    },
    "university_algebra_lineal": {
        "estudiantes": ESTUDIANTES_UNIVERSITY_ALGEBRA_LINEAL,
        "perfil": PERFIL_UNIVERSITY,
        "tipo_cliente": "University",  
        "libro": SHEET_UNIVERSITY_ALGEBRA_LINEAL,
        "sensores": SENSORES_UNIVERSITY_ALGEBRA_LINEAL,
        "percepcion": None,              # ⚠️ ponla en PERCEPCION cuando la lista de sensores esté completa
        "horas_espera": HORAS_ESPERA_LIN,
        "titulo": "Álgebra Lineal",
    },
}

# Cada código de acceso de un programa abre ese programa (su nombre queda como "pestaña autorizada").
for nombre_programa, programa in PROGRAMAS.items():
    llaves_acceso.update({codigo: nombre_programa for codigo in programa["estudiantes"]})

# Perception aparece cada vez que el estudiante completa este % de los minutos totales.
PORCENTAJE_PERCEPCION = 30
# Texto que identifica las pestañas de Perception en el archivo Resultados_Competencias_College.
PALABRA_PERCEPCION = "_PERCEPCION_"

# Minutos de cada tipo de sensor. La raíz se busca en el título del botón (en minúsculas).
MINUTOS_POR_TIPO = {"diagn": 30, "segui": 10, "follow": 10, "evalu": 60}

# Orden de los tipos de sensor dentro de la secuencia.
ORDEN_TIPOS = {"DIAGNOSTICO": 0, "SEGUIMIENTO": 1, "EVALUACION": 2}

# Columnas de una pestaña que NO son competencias.
COLUMNAS_META = ["Estudiante", "Fecha_Respuesta", "Ubicacion", "Test", "Promedio"]

st.set_page_config(page_title="Sistema de Mentoría - Alexander Barraza", layout="wide")


# ============================== UTILIDADES ==============================
def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def generar_reporte_maestro(nombre_estudiante, tipo_cliente, df_notas, df_glosario):
    pdf = FPDF()
    pdf.add_page()

    config_estetica = {
        "Colegio": {"bg": "#1a4d2e", "tit": "#d4af37", "tab": "#228b22", "font": "Arial"},
        "Entrenamiento": {"bg": "#2d1b4e", "tit": "#f1c40f", "tab": "#6c5ce7", "font": "Courier"},
        "Universidad": {"bg": "#0a192f", "tit": "#64ffda", "tab": "#172a45", "font": "Helvetica"},
        "University": {"bg": "#0a192f", "tit": "#64ffda", "tab": "#172a45", "font": "Helvetica"},
        "College": {"bg": "#0a192f", "tit": "#64ffda", "tab": "#172a45", "font": "Helvetica"},
    }
    estilo = config_estetica.get(tipo_cliente, config_estetica["Colegio"])
    rgb_bg, rgb_tit, rgb_tab = hex_to_rgb(estilo["bg"]), hex_to_rgb(estilo["tit"]), hex_to_rgb(estilo["tab"])

    meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto",
             "Septiembre", "Octubre", "Noviembre", "Diciembre"]
    mes_actual = meses[datetime.now().month - 1]
    año_actual = datetime.now().year

    pdf.set_fill_color(*rgb_bg)
    pdf.rect(0, 0, 210, 297, 'F')

    pdf.set_font(estilo["font"], 'B', 20)
    pdf.set_text_color(*rgb_tit)
    pdf.cell(0, 20, f'INFORME DE RENDIMIENTO - {mes_actual.upper()} {año_actual}', 0, 1, 'C')

    pdf.set_font(estilo["font"], 'B', 16)
    pdf.cell(0, 10, f'Estudiante: {nombre_estudiante.upper()}', 0, 1, 'C')
    pdf.ln(10)

    for index, row in df_notas.iterrows():
        materia = str(row['Categoria']).upper()
        nota_valor = int(row[nombre_estudiante])
        materia_search = str(row['Categoria']).strip().upper()

        filtro = df_glosario[
            (df_glosario['Categoria'].str.upper().str.contains(materia_search[:20], na=False, regex=False)) &
            (df_glosario['Tipo_Cliente'] == tipo_cliente) &
            (df_glosario['Nivel'].astype(str) == str(nota_valor))
        ]

        if not filtro.empty:
            estado = filtro['Estatus'].values[0]
            logro = filtro['Descripción_Logro'].values[0]
        else:
            print(f"DEBUG LOCAL -> No hallado: {materia_search[:20]} | Nivel: {nota_valor} | Cliente: {tipo_cliente}")
            estado = "N/A"
            logro = "Evaluación técnica en proceso."

        pdf.set_font(estilo["font"], 'B', 11)
        pdf.set_fill_color(*rgb_tab)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(0, 8, f" {materia} - NIVEL {nota_valor} [{estado}]", 1, 1, 'L', True)

        pdf.set_font(estilo["font"], '', 10)
        pdf.set_text_color(245, 245, 220)
        pdf.multi_cell(0, 5, logro, 0, 'L')
        pdf.ln(3)

    # Firma y contacto
    pdf.set_y(-40)
    pdf.set_draw_color(*rgb_tit)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)

    magos = {
        "Colegio": "https://raw.githubusercontent.com/alexibmapelusa/Skills-trillizas/main/images/MagusOne.png",
        "Universidad": "https://raw.githubusercontent.com/alexibmapelusa/Skills-trillizas/main/images/Magus_Howl.png",
        "University": "https://raw.githubusercontent.com/alexibmapelusa/Skills-trillizas/main/images/Magus_Howl.png",
        "College": "https://raw.githubusercontent.com/alexibmapelusa/Skills-trillizas/main/images/Magus_Howl.png",
    }
    url_mago = magos.get(tipo_cliente, magos["Colegio"])
    try:
        pdf.image(url_mago, x=10, y=pdf.get_y(), w=15)
    except Exception:
        pass

    pdf.set_x(30)
    pdf.set_font(estilo["font"], 'B', 10)
    pdf.set_text_color(*rgb_tit)
    pdf.cell(0, 5, "ALEXANDER BARRAZA", 0, 1, 'L')

    pdf.set_x(30)
    pdf.set_font(estilo["font"], '', 8)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 4, "Físico Profesional | Mentoría Internacional", 0, 1, 'L')

    pdf.set_x(30)
    pdf.set_text_color(173, 216, 230)
    pdf.cell(0, 4, "Contacto WhatsApp: +57 3164880199", 0, 1, 'L')

    try:
        output_pdf = pdf.output(dest='S')
        if isinstance(output_pdf, str):
            return output_pdf.encode('latin-1', errors='replace')
        return bytes(output_pdf)
    except Exception:
        return b"Error en la generacion de bytes del PDF"


# ============================== COLLEGE ==============================



@st.cache_data(ttl=60)
def leer_libro_college(id_libro):
    """Lee el libro privado de College con la cuenta de servicio guardada en st.secrets.
    Devuelve {nombre de pestaña de cada diagnóstico: tabla} y la tabla del glosario."""
    gc = gspread.service_account_from_dict(dict(st.secrets["gcp_service_account"]))
    libro = gc.open_by_key(id_libro)
    diagnosticos = {h.title: pd.DataFrame(h.get_all_records())
                    for h in libro.worksheets() if h.title.startswith("IND_SEN_")}
    df_gl = pd.DataFrame(libro.worksheet("Glosario_Competencias").get_all_records())
    return diagnosticos, df_gl

def pestañas_en_orden(diagnosticos):
    """Responsabilidad: devolver los nombres de pestaña de la secuencia (diagnóstico, seguimiento,
    evaluación), ordenados por tipo y por el número que lleva su nombre. Ignora las demás (ej. Perception)."""
    encontradas = []
    for nombre in diagnosticos:
        coincide = re.search(r"_(DIAGNOSTICO|SEGUIMIENTO|EVALUACION)_(\d+)_", nombre)
        if coincide:
            encontradas.append((ORDEN_TIPOS[coincide.group(1)], int(coincide.group(2)), nombre))
    return [nombre for _, _, nombre in sorted(encontradas)]


def primera_fila(tabla, estudiante):
    """Responsabilidad: devolver la PRIMERA respuesta (fila) del estudiante en una pestaña, con su fecha
    en _fecha, o None si no ha respondido. Solo cuenta el primer intento."""
    if "Estudiante" not in tabla.columns:
        return None
    filas = tabla[tabla["Estudiante"] == estudiante].copy()
    if filas.empty:
        return None
    # Fecha_Respuesta viene como texto día/mes/año (ej. 16/11/2026 11:16:59)
    filas["_fecha"] = pd.to_datetime(filas["Fecha_Respuesta"], dayfirst=True, errors="coerce")
    return filas.sort_values("_fecha").iloc[0]


def pestañas_del_estudiante(diagnosticos, estudiante):
    """Responsabilidad: nombres de pestaña de la secuencia donde el estudiante ya tiene respuestas, en orden."""
    return [n for n in pestañas_en_orden(diagnosticos) if primera_fila(diagnosticos[n], estudiante) is not None]


def minutos_de_sensor(titulo):
    """Responsabilidad: devolver los minutos de un sensor según el tipo que dice su título de botón."""
    titulo_min = titulo.lower()
    for raiz, minutos in MINUTOS_POR_TIPO.items():
        if raiz in titulo_min:
            return minutos
    raise ValueError(f"No reconozco el tipo de sensor en el título '{titulo}' (MINUTOS_POR_TIPO)")


def percepcion_pendiente(diagnosticos, estudiante, k, titulos):
    """Responsabilidad: decir si al estudiante le toca responder Perception ahora.
    k = cuántos sensores de la secuencia lleva respondidos; titulos = los títulos de los botones de la
    secuencia, en orden (de ahí salen los minutos de cada sensor). Le tocan tantas veces como veces
    haya completado PORCENTAJE_PERCEPCION % de los minutos totales; se compara con las veces que la respondió."""
    minutos = [minutos_de_sensor(titulo) for titulo in titulos]
    if not minutos:
        return False
    le_tocan = sum(minutos[:k]) * 100 // (sum(minutos) * PORCENTAJE_PERCEPCION)
    respondidas = sum(int((tabla["Estudiante"] == estudiante).sum())
                      for nombre, tabla in diagnosticos.items()
                      if PALABRA_PERCEPCION in nombre and "Estudiante" in tabla.columns)
    return respondidas < le_tocan


def grafico_competencias(diagnosticos, estudiante, perfil):
    """Responsabilidad: barras verticales, una por competencia, con el promedio de esa competencia en las
    primeras respuestas del estudiante en los seguimientos. Altura y letra: equivalencia de EE. UU.
    (convertir_nota); color: el del tramo (tramo_de_nota)."""
    valores = {}   # competencia -> notas (una por seguimiento donde aparece)
    for nombre in pestañas_en_orden(diagnosticos):
        if "_SEGUIMIENTO_" not in nombre:
            continue
        fila = primera_fila(diagnosticos[nombre], estudiante)
        if fila is None:
            continue
        for competencia in diagnosticos[nombre].columns:
            if competencia in COLUMNAS_META:
                continue
            nota = pd.to_numeric(fila[competencia], errors="coerce")
            if pd.notna(nota):
                valores.setdefault(competencia, []).append(float(nota))
    if not valores:
        return

    competencias = list(valores)
    promedios = [float(np.mean(valores[c])) for c in competencias]
    equivalencias = [convertir_nota(p, perfil) for p in promedios]
    porcentajes = [int(e["eeuu"]["porcentaje"].rstrip("%")) for e in equivalencias]
    letras = [e["eeuu"]["calificacion"] for e in equivalencias]
    colores = [tramo_de_nota(p, perfil)["color"] for p in promedios]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    fig.patch.set_alpha(0)
    ax.set_facecolor("none")
    ax.bar(competencias, porcentajes, color=colores)
    for i, (letra, pct) in enumerate(zip(letras, porcentajes)):
        ax.text(i, pct + 2, f"{letra}\n{pct}%", ha="center", color="#e6f1ff", fontweight="bold", fontsize=9)
    ax.set_ylim(0, 115)
    ax.set_ylabel("Equivalencia EE. UU. (%)", color="#e6f1ff")
    ax.tick_params(colors="#e6f1ff")
    plt.setp(ax.get_xticklabels(), rotation=25, ha="right", fontsize=8)
    for borde in ax.spines.values():
        borde.set_color("#e6f1ff")
    st.pyplot(fig, transparent=True)


def panel_sensores(diagnosticos, estudiante, programa):
    """Responsabilidad: mostrar al estudiante SOLO el siguiente sensor que le toca (orden fijo de
    programa["sensores"]; el primero siempre está habilitado; cada siguiente, programa["horas_espera"] horas
    después de la Fecha_Respuesta del anterior), el botón de Perception cuando le toca, y el gráfico de
    barras cuando ya respondió todos los sensores de la lista."""
    sensores = programa["sensores"]
    st.subheader("📝 Sensores / Sensors")
    if not sensores:
        st.info("Por ahora no tienes sensores para responder.")
        return

    # k = cuántos sensores seguidos (desde el primero) ya respondió el estudiante
    primeras = []
    for nombre in pestañas_en_orden(diagnosticos):
        fila = primera_fila(diagnosticos[nombre], estudiante)
        if fila is None:
            break
        primeras.append(fila)
    k = len(primeras)
    terminado = k >= len(sensores)

    botones = []
    if terminado:
        st.success("¡Completaste todos los sensores por ahora!")
    else:
        espera_hasta = None
        if k > 0:
            fecha_anterior = primeras[k - 1]["_fecha"]
            if pd.notna(fecha_anterior):
                espera_hasta = fecha_anterior + timedelta(hours=programa["horas_espera"])
        ahora = datetime.now(ZONA_BOGOTA).replace(tzinfo=None)

        if k > 0 and espera_hasta is None:
            st.warning("No se pudo leer la fecha de tu sensor anterior. Avisa a tu mentor.")
        elif espera_hasta is not None and ahora < espera_hasta:
            st.info(f"Tu siguiente sensor se habilitará el {espera_hasta:%d/%m/%Y}.")
        else:
            botones.append(sensores[k])

    if programa["percepcion"] and percepcion_pendiente(diagnosticos, estudiante, k, [titulo for titulo, _ in sensores]):
        botones.append(programa["percepcion"])

    if botones:
        columnas = st.columns(len(botones))
        for columna, (titulo, url) in zip(columnas, botones):
            columna.link_button(titulo, url.replace("NOMBRE_AQUI", quote(estudiante)), use_container_width=True)

    if terminado:
        st.subheader("📊 Rendimiento acumulado en los sensores de seguimientos")
        grafico_competencias(diagnosticos, estudiante, programa["perfil"])


def mostrar_college(df, df_glosario, programa, solo=None):
    """Responsabilidad: mostrar el reporte de un estudiante (polígono, semáforo de competencias, avatar, PDF y
    glosario) según el programa recibido (perfil de escalas, tipo de cliente y título)."""
    perfil = programa["perfil"]               # perfil de escalas_presentacion.py ("college" o "university")
    tipo_cliente = programa["tipo_cliente"]   # valor de la columna Tipo_Cliente del glosario
    meta = COLUMNAS_META
    categorias = [c for c in df.columns if c not in meta]
    fila_me = df[df["Estudiante"] == "ME"]
    values_me = [float(fila_me.iloc[0][c]) for c in categorias] if not fila_me.empty else [4.0] * len(categorias)
    df_est = df[df["Estudiante"] != "ME"]
    if solo:
        df_est = df_est[df_est["Estudiante"] == solo]

    # Paleta sobria de College (azul marino + turquesa)
    st.markdown('<style>.stApp{background-color:#0A1633 !important; color:#e6f1ff !important;} h1,h2,h3{color:#64ffda !important; font-family:Helvetica, Arial, sans-serif;} label, .stMarkdown p{color:#e6f1ff !important;} div[role="alert"]{font-family:Helvetica, Arial, sans-serif; color:#e6f1ff !important; background-color:#172a45 !important; border:2px solid #64ffda !important;}</style>', unsafe_allow_html=True)

    st.title(f"📈 Reporte: {programa['titulo']}")
    

    if df_est.empty:
        st.warning("Aún no hay registros para mostrar. Cuando se complete el diagnóstico, el reporte aparecerá aquí.")
        return

    estudiante = solo if solo else st.selectbox("Seleccione el Perfil para visualizar:", sorted(df_est["Estudiante"].unique()))
    regs = df_est[df_est["Estudiante"] == estudiante].reset_index(drop=True)
    etiquetas = [f"{r.Fecha_Respuesta} - {r.Test}" for r in regs.itertuples()]
    idx = st.selectbox("Ultimo Test Registrado:", range(len(regs)), index=len(regs) - 1, format_func=lambda i: etiquetas[i])
    fila = regs.iloc[idx]
    valores = [float(fila[c]) for c in categorias]
    promedio = float(np.mean(valores))
    # Sistema de notas del estudiante (según su Ubicacion): define la escala numérica del polígono
    # Sistema de notas del estudiante (según su Ubicacion): define la escala numérica del polígono
    sistema = sistema_de_ubicacion(fila.get("Ubicacion"))
    tramos, maximo = escala_del_sistema(perfil, sistema)
    inicio = inicio_del_eje(tramos, maximo)
    # Lo que queda por debajo del inicio del eje se dibuja en el centro (si no, el polígono se voltea)
    valores_g = [max(valor_en_sistema(v, perfil, sistema), inicio) for v in valores]
    me_g = [max(valor_en_sistema(v, perfil, sistema), inicio) for v in values_me]
    valores_c, me_c = valores_g + valores_g[:1], me_g + me_g[:1]
    angulos = np.linspace(0, 2 * np.pi, len(categorias), endpoint=False).tolist()
    angulos += angulos[:1]


    col1, col2 = st.columns([2, 0.7])

    with col1:
        fig, ax = plt.subplots(figsize=(6, 6), subplot_kw=dict(polar=True))
        fig.patch.set_alpha(0)
        # Franjas de fondo: salen de los tramos de escalas_presentacion (sin cortes escritos a mano)
        # Franjas de fondo: los pisos de cada tramo, recortados al inicio del eje
        techo = maximo
        for tramo in tramos:
            base = max(tramo["piso"], inicio)
            ax.bar(0, height=techo - base, width=2 * np.pi, color=tramo["color"],
                   alpha=0.85, zorder=0, bottom=base)
            techo = base
        ax.plot(angulos, me_c, color='#e6a029', linewidth=5, label='Meta Esperada (ME)', linestyle='dashdot')
        ax.plot(angulos, valores_c, color="#0047AB", linewidth=5, label=f'Progreso Actual: {estudiante}')
        ax.fill(angulos, valores_c, color='#0047AB', alpha=0.5, zorder=2)
        ax.set_ylim(inicio, maximo)
        marcas = [t["piso"] for t in reversed(tramos[:-1])]   # pisos de los tramos aprobatorios
        ax.set_yticks(marcas)
        ax.set_yticklabels([f"{m:.1f}" if sistema == "colombia" else f"{m:.0f}%" for m in marcas],
                           color="black", size=8)
        ax.set_xticks(angulos[:-1])
        ax.set_xticklabels(categorias, fontsize=8, fontweight='bold', color='#e6f1ff')
        ax.grid(True, linestyle='--', alpha=0.6)
        ax.legend(loc='lower left', bbox_to_anchor=(-0.3, -0.1), fontsize=9, frameon=True)
        st.pyplot(fig, transparent=True)

    with col2:
        st.write("---")

        # ===== AVATAR: cambia según el PROMEDIO del registro (umbral, imagen, brillo, alto, mensaje) =====
        base = "https://raw.githubusercontent.com/alexibmapelusa/Skills-trillizas/main/images/Jurasico_College_"
        niveles_img = [
            (4.6, "A_Adulto_1_d1c99858-a0fc-4cf9-8054-aa30ad3cae65-removebg-preview", "#7ea8fc", "150%", "Bien hecho 🎓📜"),
            (4.0, "B_Juvenil_1_07b7da26-06b1-4979-b367-ebf2d06efd9b-removebg-preview", "#29e68e", "110%", "Buen progreso 🖋️📚"),
            (3.5, "Cup_Cria_1_a11aa55e-889d-4af8-91b3-5f61a6684ef0-removebg-preview", "#4fe629", "95%", "¡Hay que ajustar detalles 🔍📚"),
            (3.0, "C_Cria_0_Cascaron_1_6ef1f87a-5b8f-42e6-80fe-98cd3b2d485c-removebg-preview", "#d1c40f", "85%", "...Tenemos que acelerar un poco más... 🔍📚📚"),
            (1.0, "D_Huevo_0_84df8a6f-0663-4fdc-a028-f6db1d3fb364-removebg-preview", "#d12f0f", "75%", "Hay que acelerar mucho... 🔍📚📚"),
            (0.0, "D_Huevo_0_84df8a6f-0663-4fdc-a028-f6db1d3fb364-removebg-preview", "#851802", "70%", "Hay que acelerar muchísimo... 🔍📚📚"),       
        ]
        _, suf, brillo, alto, msg = next(n for n in niveles_img if promedio >= n[0])
        estilo = "display: flex; justify-content: center; align-items: center; margin: -60px 0px 10px 0px; padding: 20px; box-shadow: 0px 10px 20px rgba(0,0,0,0.3); overflow: hidden;"
        forma = "width: 220px; height: 220px; border-radius: 15px; margin: 0px;"
        st.markdown(f"""<div style="background-color: #0e1336; {estilo} {forma}"><img src="{base}{suf}.png" style="height: {alto}; width: auto; filter: drop-shadow(0px 0px 10px {brillo}) drop-shadow(0px 0px 10px {brillo});"></div>""", unsafe_allow_html=True)
        st.info(msg)

        st.write(f"### Detalle de Competencias: {estudiante}")
        df_tabla = pd.DataFrame({"Categoria": categorias, estudiante: [int(v) for v in valores]})

        semaforo = crear_semaforo(perfil)
        
        def cat_estilo(val):
            return 'background-color: #172a45; color: #e6f1ff; font-family: Helvetica;'

        st.dataframe(df_tabla.style.map(cat_estilo, subset=['Categoria']).map(semaforo, subset=[estudiante]),
                     hide_index=True, use_container_width=True)

        try:
            pdf_bytes = generar_reporte_maestro(estudiante, tipo_cliente, df_tabla, df_glosario)
            st.download_button(label=f"📥 Descargar Reporte de Nivel: {estudiante}", data=pdf_bytes,
                               file_name=f"Reporte_{estudiante}.pdf", mime="application/pdf")
        except Exception as e:
            st.error(f"No se pudo generar el PDF: {e}")

    with st.expander("📖 Descriptor de cada competencia según el glosario"):
        for cat, val in zip(categorias, valores):
            f = df_glosario[(df_glosario["Categoria"] == cat) & (df_glosario["Tipo_Cliente"] == tipo_cliente)
                            & (df_glosario["Nivel"].astype(int) == int(val))]
            if not f.empty:
                st.markdown(f"**{cat}: nivel {int(val)} ({f['Estatus'].values[0]})** — {f['Descripción_Logro'].values[0]}")


# ============================== FLUJO ANTIGUO (Trillizas, TAF, Universidad, Entrenamiento) ==============================
def mostrar_reporte_clasico(df, df_glosario, pestaña_autorizada):
    st.title(f"📈 Reporte: {pestaña_autorizada.replace('_', ' ')}")

    columnas_estudiantes = [col for col in df.columns if col not in ['Categoria', 'ME']]
    estudiante = st.selectbox("Seleccione el Perfil para visualizar:", columnas_estudiantes)

    categorias = df['Categoria'].tolist()
    valores = df[estudiante].tolist()
    values_me = df['ME'].tolist()

    valores += valores[:1]
    values_me += values_me[:1]
    angulos = np.linspace(0, 2 * np.pi, len(categorias), endpoint=False).tolist()
    angulos += angulos[:1]

    col1, col2  = st.columns([2,0.7])

    with col1:
        with st.spinner('Calculando métricas de rendimiento...'):
            fig, ax = plt.subplots(figsize=(6, 6), subplot_kw=dict(polar=True))
            fig.patch.set_alpha(0)
            ax.bar(0, 5, width=2*np.pi, color='#fdf5e6', alpha=1.0, zorder=0)
            ax.bar(0, 2, width=2*np.pi, color='red', alpha=0.2, zorder=0)
            ax.bar(0, 4, width=2*np.pi, color='yellow', alpha=0.2, zorder=0, bottom=2)
            ax.bar(0, 5, width=2*np.pi, color='green', alpha=0.2, zorder=0, bottom=4)
            ax.plot(angulos, values_me, color='#e6a029', linewidth=5, label='Meta Esperada (ME)', linestyle='dashdot')
            ax.plot(angulos, valores, color="#0047AB", linewidth=5, label=f'Progreso Actual: {estudiante}', linestyle='-')
            ax.fill(angulos, valores, color='#0047AB', alpha=0.5, zorder=2)
            ax.set_ylim(0, 5)
            ax.set_yticks([1, 2, 3, 4, 5])
            ax.set_yticklabels(["20%", "40%", "60%", "80%", "100%"], color="black", size=9)
            ax.set_xticks(angulos[:-1])
            ax.set_xticklabels(categorias, fontsize=9, fontweight='bold')
            ax.grid(True, linestyle='--', alpha=0.6)
            ax.legend(loc='lower left', bbox_to_anchor=(-0.3, -0.1), fontsize=9, frameon=True)
            st.pyplot(fig, transparent=True)

    tipo_actual = "Otro"
    with col2:
        st.write("---")
        promedio = np.mean(valores)

        colegio = ["Gaby", "Isa", "Dani"]
        universidad = ["Nour", "Gimeno", "Valentin", "Simon"]
        entrenamiento = ["Alejandro", "Zahir", "Farid"]

        estilo_ajustado = "display: flex; justify-content: center; align-items: center; margin: -50px 0px 10px 40px; padding: 20px; box-shadow: 0px 10px 20px rgba(0,0,0,0.3); overflow: hidden;"
        margin_ajuste = "margin: -70px 0px 10px 100px;"
        img_base = "https://raw.githubusercontent.com/alexibmapelusa/Skills-trillizas/main/images/"

        if estudiante in colegio:
            tipo_actual = "Colegio"
            forma_box = "width: 147px; height: 175px; border-radius: 50% / 50%;"
            st.markdown('<style>.stApp{background-color:#1a4d2e !important;} h1,h2,h3{color:#d4af37 !important;} div[role="alert"]{font-family:Georgia, serif; color:#228b22 !important; background-color:#fdf5e6 !important; border:2px solid #d4af37 !important;}</style>', unsafe_allow_html=True)

            if promedio >= 4.2:
                color_bg = "#000000"
                url_img = img_base + "MascotaGabi1A.png"
                st.markdown(f"""<div style="background-color: {color_bg}; {estilo_ajustado} {forma_box} {margin_ajuste} display: flex; justify-content: center; align-items: center;">
                    <img src="{url_img}" style="height: 80%; width: auto;filter: drop-shadow(0px 0px 10px #1a4d2e) drop-shadow(0px 0px 10px #1a4d2e);"></div>""", unsafe_allow_html=True)
                st.info(" ☀️ ¡Nivel A: nivel leyenda alcanzado! ¡Continúa así!")
                st.link_button("🚀 ¡Practica 1 minuto en ThatQuiz!", "https://www.thatquiz.org/es/")
                st.toast("¡Sigue así! ¡Vas muy bien!", icon="🎉")
                st.balloons()

            elif promedio >= 3.7:
                color_bg = "#000000"
                url_img = img_base + "MascotaGabi1B.png"
                st.markdown(f"""<div style="background-color: {color_bg}; {estilo_ajustado} {forma_box} {margin_ajuste} display: flex; justify-content: center; align-items: center;">
                    <img src="{url_img}" style="height: 80%; width: auto;filter: drop-shadow(0px 0px 10px #d6e629) drop-shadow(0px 0px 10px #d6e629);"></div>""", unsafe_allow_html=True)
                st.info("⭐⭐ Nivel B: Buen progreso. Hay que ajustar detalles...¡Practica 3 minutos diarios! 🚀")
                st.link_button("🚀 ¡Dale 3 minutos a ThatQuiz!", "https://www.thatquiz.org/es/")
                st.toast("¡Vas por muy buen camino!", icon="💪")

            elif promedio >= 3.0:
                color_bg = "#000000"
                url_img = img_base + "MascotaGabi1C.png"
                st.markdown(f"""<div style="background-color: {color_bg}; {estilo_ajustado} {forma_box} {margin_ajuste} display: flex; justify-content: center; align-items: center;">
                    <img src="{url_img}" style="height: 80%; width: auto;filter: drop-shadow(0px 0px 10px #e6a029) drop-shadow(0px 0px 10px #e6a029);"></div>""", unsafe_allow_html=True)
                st.info("⭐ Nivel C: Vamos progresando pero hay que ajustar detalles...¡Practica 5 minutos diarios! 🚀")
                st.link_button("🚀 ¡Dale 2 minutos a phet.colorado.edu!", "https://phet.colorado.edu/sims/cheerpj/rotation/latest/rotation.html?simulation=rotation&locale=es")
                st.link_button("🚀 ¡Dale 3 minutos a ThatQuiz!", "https://www.thatquiz.org/es/")
                st.toast("¡Vamos mejorando!", icon="👍")

            else:
                color_bg = "#000000"
                url_img = img_base + "MascotaGabi1D.png"
                st.markdown(f"""<div style="background-color: {color_bg}; {estilo_ajustado} {forma_box} {margin_ajuste} display: flex; justify-content: center; align-items: center;">
                    <img src="{url_img}" style="height: 80%; width: auto;filter: drop-shadow(0px 0px 10px #d12f0f) drop-shadow(0px 0px 10px #d12f0f);"></div>""", unsafe_allow_html=True)
                st.info("⚙️⚙️ Nivel D: ¡Es momento de apretar tuercas!¡Practica 7 minutos diarios! 🚀 ")
                st.link_button("🚀 ¡Dale 2 minutos a phet.colorado.edu!", "https://phet.colorado.edu/sims/cheerpj/rotation/latest/rotation.html?simulation=rotation&locale=es")
                st.link_button("🚀 ¡Dale 5 minutos a ThatQuiz!", "https://www.thatquiz.org/es/")
                st.toast("¡A ponernos las pilas!", icon="🔋")

        elif estudiante in entrenamiento:
            tipo_actual = "Entrenamiento"
            forma_box = "width: 200px; height: 200px; border-radius: 50%;"
            st.markdown('<style>.stApp{background-color:#2d1b4e !important;} h1,h2,h3{color:#f1c40f !important; font-family:"Courier New", monospace;} div[role="alert"]{font-family:"Courier New", monospace; color:#ffffff !important; background-color:#6c5ce7 !important; border:2px solid #f1c40f !important; box-shadow: 0px 0px 15px #f1c40f;}</style>', unsafe_allow_html=True)

            if promedio >= 4.1:
                color_bg = "#3210F0"
                url_img = img_base + "Gohan_DragonBall_1A.png"
                st.markdown(f"""<div style="background-color: {color_bg}; {estilo_ajustado} {forma_box} display: flex; justify-content: center; align-items: center;">
                    <img src="{url_img}" style="height: 90%; width: auto;filter: drop-shadow(0px 0px 10px #b5f5f7) drop-shadow(0px 0px 10px #b5f5f7) contrast(1.2);"></div>""", unsafe_allow_html=True)
                st.info("🥇 Nivel A: ¡ Excelente ! 🤸‍♂️")
                st.toast("¡Bien hecho!", icon="🥋")

            elif promedio >= 3.2:
                color_bg = "#3210F0"
                url_img = img_base + "Krilin_DragonBall_1B.png"
                st.markdown(f"""<div style="background-color: {color_bg}; {estilo_ajustado} {forma_box} display: flex; justify-content: center; align-items: center;">
                    <img src="{url_img}" style="height: 105%; width: auto;filter: drop-shadow(0px 0px 25px #b5f5f7) drop-shadow(0px 0px 25px #b5f5f7) contrast(1.2);"></div>""", unsafe_allow_html=True)
                st.info("🥈 Nivel B: Vamos mejorando... 💪")
                st.toast("Buen progreso. ¡Hay que ajustar detalles...!", icon="🧱")

            elif promedio >= 2.5:
                color_bg = "#C9FAFC"
                url_img = img_base + "Yajirobe_DragonBall_1C.png"
                st.markdown(f"""<div style="background-color: {color_bg}; {estilo_ajustado} {forma_box} display: flex; justify-content: center; align-items: center;">
                    <img src="{url_img}" style="height: 105%; width: auto;filter: drop-shadow(0px 0px 5px #c6f7f7) drop-shadow(0px 0px 35px #c6f7f7) contrast(1.2);"></div>""", unsafe_allow_html=True)
                st.info("Nivel C: Medallita 🥉 porque ya vamos dando.. 🧘‍♀️")
                st.toast("Ya vamos dando...", icon="🍚")

            else:
                color_bg = "#C9FAFC"
                url_img = img_base + "Oolong_Dragon_Ball_1D.png"
                st.markdown(f"""<div style="background-color: {color_bg}; {estilo_ajustado} {forma_box} display: flex; justify-content: center; align-items: center;">
                    <img src="{url_img}" style="height: 95%; width: auto;filter: drop-shadow(0px 0px 5px #c6f7f7) drop-shadow(0px 0px 35px #c6f7f7) contrast(1.2);"></div>""", unsafe_allow_html=True)
                st.info("Nivel D: Sin medallitas...solo pastillas 💊💊 a ver si mejoramos...")
                st.toast("Ya vamos dando ... lástima", icon="⏳")

        elif estudiante in universidad:
            tipo_actual = "Universidad"
            forma_box = "width: 200px; height: 200px; border-radius: 15px;"
            st.markdown('<style>.stApp{background-color:#1a4d2e !important;} h1,h2,h3{color:#d4af37 !important;} div[role="alert"]{font-family:Georgia, serif; color:#228b22 !important; background-color:#fdf5e6 !important; border:2px solid #d4af37 !important;}</style>', unsafe_allow_html=True)

            if promedio >= 4.2:
                color_bg = "#140744"
                url_img = img_base + "Howl_Castillo_Vagabundo_2A.png"
                st.markdown(f"""<div style="background-color: {color_bg}; {estilo_ajustado} {forma_box} {margin_ajuste} display: flex; justify-content: center; align-items: center;">
                    <img src="{url_img}" style="height: 150%; width: auto;filter: drop-shadow(0px 0px 10px #7ea8fc) drop-shadow(0px 0px 10px #7ea8fc);"></div>""", unsafe_allow_html=True)
                st.info("Bien hecho 🎓📚")
                st.toast("¡Vamos bien!", icon="🏆")

            elif promedio >= 3.5:
                color_bg = "#140744"
                url_img = img_base + "Howl_Castillo_Vagabundo_2B.png"
                st.markdown(f"""<div style="background-color: {color_bg}; {estilo_ajustado} {forma_box} {margin_ajuste} display: flex; justify-content: center; align-items: center;">
                    <img src="{url_img}" style="height: 80%; width: auto;filter: drop-shadow(0px 0px 10px #d6e629) drop-shadow(0px 0px 10px #d6e629);"></div>""", unsafe_allow_html=True)
                st.info("Buen progreso. ¡Hay que ajustar detalles...! 📜🖋️")
                st.toast(" Vamos mejorando", icon="👍")

            elif promedio >= 3.0:
                color_bg = "#140744"
                url_img = img_base + "Howl_Castillo_Vagabundo_2C.png"
                st.markdown(f"""<div style="background-color: {color_bg}; {estilo_ajustado} {forma_box} {margin_ajuste} display: flex; justify-content: center; align-items: center;">
                    <img src="{url_img}" style="height: 80%; width: auto;filter: drop-shadow(0px 0px 10px #e6a029) drop-shadow(0px 0px 10px #e6a029);"></div>""", unsafe_allow_html=True)
                st.info("Hay que acelerar un poco mas... 🔍📚")
                st.toast("¡A ponernos las pilas!", icon="🔋")

            else:
                color_bg = "#140744"
                url_img = img_base + "Howl_Castillo_Vagabundo_1C.png"
                st.markdown(f"""<div style="background-color: {color_bg}; {estilo_ajustado} {forma_box} {margin_ajuste} display: flex; justify-content: center; align-items: center;">
                    <img src="{url_img}" style="height: 80%; width: auto;filter: drop-shadow(0px 0px 10px #d12f0f) drop-shadow(0px 0px 10px #d12f0f);"></div>""", unsafe_allow_html=True)
                st.info("Hay que acelerar mucho... 🔍🔍📚📚")
                st.toast("¡Estamos graves!", icon="🔋")

        else:
            color_bg = "#ffffff"
            url_img = img_base + "MagusOne.png"
            st.markdown(f'<div style="background-color: {color_bg}; {estilo_ajustado}"><img src="{url_img}" style="width: 100%;"></div>', unsafe_allow_html=True)
            st.info("Reporte de Actividad")

        # Tabla coloreada
        st.write(f"### Detalle de Competencias: {estudiante}")
        df_tabla = df[['Categoria', estudiante]]

        def estilo_categoria(val):
            return 'background-color: #fdf5e6; color: #5a3e1b; font-family: Georgia;'

        def semaforo_celda(val):
            if not isinstance(val, (int, float)):
                return 'font-family: Georgia; color: #383d41; background-color: #edd19d;'
            if val >= 4.0:
                color = '#d4edda'
            elif val >= 3.0:
                color = '#fff3cd'
            else:
                color = "#f8d7da"
            return f'font-family: Georgia; color: #1a4d2e; background-color: {color};'

        styled_df = (df_tabla.style.map(estilo_categoria, subset=['Categoria'])
                     .map(semaforo_celda, subset=[estudiante])).hide(axis="index")
        st.dataframe(styled_df, use_container_width=True)

        try:
            pdf_bytes = generar_reporte_maestro(estudiante, tipo_actual, df_tabla, df_glosario)
            st.download_button(label=f"📥 Descargar Reporte de Nivel: {estudiante}", data=pdf_bytes,
                               file_name=f"Reporte_{estudiante}_Marzo.pdf", mime="application/pdf")
        except Exception as e:
            st.error(f"Asegúrese de que el nombre coincide con la columna: {e}")

    if tipo_actual == "Colegio":
        try:
            NAME = "CLASES_FEB_MAR_2026.pdf"
            with open(NAME, "rb") as f:
                datos_pdf = f.read()
            st.download_button(label="📄" + NAME, data=datos_pdf, file_name=NAME, mime="application/pdf")
        except FileNotFoundError:
            st.warning("Suba el PDF al repositorio para habilitar la descarga.")


# ============================== INTERFAZ PRINCIPAL ==============================
st.sidebar.title("🔐 Validación de Mentoría")
password = st.sidebar.text_input("Ingrese su código de acceso:", type="password")

if password in llaves_acceso:
    st.toast("Reporte actualizado correctamente", icon="✅")
    pestaña_autorizada = llaves_acceso[password]
    # --- Programas con archivo de resultados privado (College, Álgebra Lineal...), leído con la cuenta de servicio ---
    if pestaña_autorizada in PROGRAMAS:
        programa = PROGRAMAS[pestaña_autorizada]
        nombre_estudiante = programa["estudiantes"].get(password)
        # Seguridad: si el código de acceso no tiene estudiante asignado, no se muestra nada.
        if not nombre_estudiante:
            st.error("Este código de acceso no tiene un estudiante asignado.")
            st.stop()
        try:
            diagnosticos, df_gl = leer_libro_college(programa["libro"])
            panel_sensores(diagnosticos, nombre_estudiante, programa)
            propias = pestañas_del_estudiante(diagnosticos, nombre_estudiante)
            if not propias:
                st.warning("Aún no hay resultados publicados para ti.")
            else:
                elegido = st.selectbox("Diagnóstico:", propias)
                mostrar_college(diagnosticos[elegido], df_gl, programa, nombre_estudiante)
        except Exception as e:
            st.error(f"No se pudo leer el archivo de {programa['titulo']}: {e}")
        st.stop()

    # --- Resto de claves: libro público por enlace, como siempre ---
    url_export = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=xlsx"
    try:
        xls = pd.ExcelFile(url_export)
        df = pd.read_excel(xls, sheet_name=pestaña_autorizada)
        df_glosario = pd.read_excel(xls, sheet_name="Glosario_Competencias")
        df = df.dropna(how='all', axis=1)
        mostrar_reporte_clasico(df, df_glosario, pestaña_autorizada)
    except Exception as e:
        st.error(f"Falla técnica en la lectura de la pestaña '{pestaña_autorizada}': {e}")
        st.info("Verifique que el formato del Excel mantenga la columna 'Categoria'.")

else:
    if password:
        st.sidebar.error("Credencial inválida.")
    st.info("Sistema de Gestión de Mentoría. Ingrese su clave para acceder a sus reportes de avance.")




