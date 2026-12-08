# ---------------------------------------------------------------------
# RESPONSABILIDAD: ser la única fuente de los tramos de equivalencia entre
# la nota colombiana (0.0 a 5.0) y los sistemas de calificación de
# Inglaterra y EE. UU., y de los colores con que se muestran. Es solo de
# presentación: no calcula estados ni historial (eso es de
# escalas_evaluacion.py). No importa nada del proyecto.
# FUNCIÓN:
#   - ESCALAS_EQUIVALENCIA: tramos de cada perfil ("college", "universidad"):
#     nota mínima y máxima, calificación y porcentaje en Inglaterra y EE. UU.
#   - PALETA_SEMAFORO: 10 colores, de más fríos (mejor nota) a más cálidos
#     (peor nota). POSICIONES_POR_TRAMOS dice cuáles usa cada cantidad de tramos.
#   - tramos_con_color(perfil) y tramo_de_nota(nota, perfil): entregan los
#     tramos con su color y el tramo al que pertenece una nota (fondo del
#     polígono, barras y letras).
#   - crear_semaforo(perfil): devuelve semaforo(val), que da el estilo CSS
#     (fuente, color de texto y de fondo) según el tramo de la nota.
#   - convertir_nota(nota, nivel): equivalencia de una nota en Inglaterra y EE. UU.
#   - sistema_de_ubicacion: devolver el sistema de notas ("colombia", "inglaterra" o "eeuu") según el texto
#     de la ubicación del estudiante. Si está vacío o no se reconoce, usa "colombia".
#   - escala_del_sistema: devolver (tramos, máximo del eje) del perfil en el sistema de notas dado.
#     Cada tramo trae su color y su "piso" (límite inferior): colombia = min (eje 0 a 5);
#     inglaterra = primer valor de uk_pct y eeuu = primer valor de usa_pct (eje 0 a 100).
#   - valor_en_sistema: convertir una nota colombiana (0 a 5) al número de la escala del sistema:
#    la misma nota en colombia; el porcentaje de convertir_nota en inglaterra y eeuu.
# ---------------------------------------------------------------------

ESCALAS_EQUIVALENCIA = {
    "college": [
        {
            "min": 4.6, "max": 5.00,
            "uk_nota": "A* (BTEC: D*)", "uk_pct": (90, 100),
            "usa_nota": "A+",           "usa_pct": (97, 100)
        },
        {
            "min": 4.3, "max": 4.59,
            "uk_nota": "A (BTEC: D)",   "uk_pct": (80, 89),
            "usa_nota": "A",            "usa_pct": (93, 96)
        },
        {
            "min": 4.0, "max": 4.29,
            "uk_nota": "B (BTEC: D)",   "uk_pct": (70, 79),
            "usa_nota": "A-",           "usa_pct": (90, 92)
        },
        {
            "min": 3.5, "max": 3.99,
            "uk_nota": "C (BTEC: M)",   "uk_pct": (60, 69),
            "usa_nota": "B",            "usa_pct": (83, 89)
        },
        {
            "min": 3.2, "max": 3.49,
            "uk_nota": "D (BTEC: P)",   "uk_pct": (50, 59),
            "usa_nota": "C+",           "usa_pct": (77, 82)
        },
        {
            "min": 3.0, "max": 3.19,
            "uk_nota": "E (BTEC: P)",   "uk_pct": (40, 49),
            "usa_nota": "C",            "usa_pct": (70, 76)
        },
        {
            "min": 0.0, "max": 2.99,
            "uk_nota": "U (Fail)",      "uk_pct": (0, 39),
            "usa_nota": "F",            "usa_pct": (0, 69)
        },
    ],
    "universidad": [
        {
            "min": 4.5, "max": 5.00,
            "uk_nota": "1st (First-Class)",        "uk_pct": (70, 100),
            "usa_nota": "A / A+ (GPA 4.0)",        "usa_pct": (93, 100)
        },
        {
            "min": 4.0, "max": 4.49,
            "uk_nota": "2:1 (Upper Second-Class)", "uk_pct": (60, 69),
            "usa_nota": "A- / B+ (GPA 3.5)",       "usa_pct": (87, 92)
        },
        {
            "min": 3.5, "max": 3.99,
            "uk_nota": "2:2 (Lower Second-Class)", "uk_pct": (50, 59),
            "usa_nota": "B / B- (GPA 3.0)",        "usa_pct": (80, 86)
        },
        {
            "min": 3.0, "max": 3.49,
            "uk_nota": "3rd (Third-Class)",        "uk_pct": (40, 49),
            "usa_nota": "C / C+ (GPA 2.0)",        "usa_pct": (70, 79)
        },
        {
            "min": 0.0, "max": 2.99,
            "uk_nota": "Fail",                     "uk_pct": (0, 39),
            "usa_nota": "D / F (GPA 0.0)",         "usa_pct": (0, 69)
        },
    ]
}

PALETA_SEMAFORO = [
    "#a78bfa",  # 0 Violeta suave (más frío)
    "#818cf8",  # 1 Índigo suave
    "#60a5fa",  # 2 Azul cielo suave
    "#5ce1e6",  # 3 Cian / turquesa
    "#6ee798",  # 4 Verde menta
    "#b6e380",  # 5 Verde lima
    "#fde068",  # 6 Amarillo suave
    "#fb923c",  # 7 Naranja durazno
    "#fb7185",  # 8 Coral / rosa rojizo
    "#e11d48",  # 9 Carmesí (más cálido)
]


# Posición de PALETA_SEMAFORO donde se centran todas las escalas (verde lima).
# Cada escala usa tantos colores seguidos como tramos tenga, repartidos alrededor de este centro:
# las escalas con más tramos crecen hacia los colores más fríos (arriba) y más cálidos (abajo).
POSICION_CENTRAL = 5

# Ancho visible del último tramo (reprobado) en el eje del polígono, medido en anchos promedio de los
# demás tramos. 1.0 = el centro muestra una franja tan ancha como las otras.
ANCHO_VISIBLE_DEL_ULTIMO = 1.0


def inicio_del_eje(tramos, maximo):
    """Responsabilidad: devolver el valor donde empieza el eje radial del polígono (su centro).
    El último tramo (desde 0 hasta su techo) es muy ancho y aplasta a los demás; por eso el eje no empieza
    en 0: empieza ANCHO_VISIBLE_DEL_ULTIMO por debajo del piso del penúltimo tramo, usando el ancho
    promedio de los tramos aprobatorios. Lo que quede por debajo se dibuja en el centro."""
    if len(tramos) < 3:
        return 0.0
    pisos = [t["piso"] for t in tramos]
    techos = [maximo] + pisos[:-1]
    anchos = [techo - piso for techo, piso in zip(techos, pisos)][:-1]
    return pisos[-2] - ANCHO_VISIBLE_DEL_ULTIMO * sum(anchos) / len(anchos)

    
def _colores_para_perfil(perfil):
    """Responsabilidad: devolver un color por cada tramo del perfil, centrados en POSICION_CENTRAL,
    del más frío (mejor nota) al más cálido."""
    n = len(ESCALAS_EQUIVALENCIA[perfil])
    if n > len(PALETA_SEMAFORO):
        raise ValueError(f"La paleta tiene {len(PALETA_SEMAFORO)} colores y el perfil '{perfil}' tiene {n} tramos")
    inicio = POSICION_CENTRAL - n // 2
    return PALETA_SEMAFORO[inicio:inicio + n]


def tramos_con_color(perfil):
    """Responsabilidad: devolver los tramos del perfil (de mayor a menor nota), cada uno con su color.
    Lo usa skills.py para el fondo del polígono y las barras."""
    colores = _colores_para_perfil(perfil)
    return [dict(tramo, color=color) for tramo, color in zip(ESCALAS_EQUIVALENCIA[perfil], colores)]


def tramo_de_nota(nota, perfil):
    """Responsabilidad: devolver el tramo (con su color) al que pertenece una nota de 0 a 5.
    Recorre los tramos de mayor a menor y devuelve el primero que cumple nota >= min."""
    tramos = tramos_con_color(perfil)
    for tramo in tramos:
        if nota >= tramo["min"]:
            return tramo
    return tramos[-1]   # nota vacía o fuera de rango: último tramo


def crear_semaforo(perfil):
    """Responsabilidad: devolver la función semaforo(val) del perfil, con el estilo CSS del tramo de la nota."""
    def semaforo(val):
        color = tramo_de_nota(val, perfil)["color"]
        return f"font-family: Helvetica; color: #ffffff; background-color: {color};"
    return semaforo


def convertir_nota(nota_colombia: float, nivel: str = "college") -> dict:
    nivel = nivel.lower()
    if nivel not in ESCALAS_EQUIVALENCIA:
        raise ValueError("El nivel debe ser 'college' o 'universidad'")
    if not (0.0 <= nota_colombia <= 5.0):
        raise ValueError("La nota debe estar entre 0.0 y 5.0")

    nota = round(nota_colombia, 2)

    for rango in ESCALAS_EQUIVALENCIA[nivel]:
        if rango["min"] <= nota <= rango["max"]:
            span = rango["max"] - rango["min"]
            proporcion = (nota - rango["min"]) / span if span > 0 else 0

            uk_min, uk_max = rango["uk_pct"]
            usa_min, usa_max = rango["usa_pct"]

            pct_uk = round(uk_min + proporcion * (uk_max - uk_min))
            pct_usa = round(usa_min + proporcion * (usa_max - usa_min))

            return {
                "nivel": nivel,
                "colombia": nota,
                "inglaterra": {
                    "calificacion": rango["uk_nota"],
                    "porcentaje": f"{pct_uk}%"
                },
                "eeuu": {
                    "calificacion": rango["usa_nota"],
                    "porcentaje": f"{pct_usa}%"
                }
            }

# Texto de ubicación que identifica cada sistema de notas (en minúsculas). Lo que no se reconozca usa Colombia.
PALABRAS_INGLATERRA = ("united kingdom", "reino unido", "inglaterra", "england", "great britain",
                       "gran bretaña", "scotland", "escocia", "wales", "gales")
PALABRAS_EEUU = ("united states", "estados unidos", "ee. uu", "ee.uu", "eeuu")
SIGLAS_INGLATERRA = ("uk", "u.k.")
SIGLAS_EEUU = ("us", "usa", "u.s.", "u.s.a.")


def sistema_de_ubicacion(ubicacion):
    """Responsabilidad: devolver el sistema de notas ("colombia", "inglaterra" o "eeuu") según el texto
    de la ubicación del estudiante. Si está vacío o no se reconoce, usa "colombia"."""
    texto = str(ubicacion or "").strip().lower()
    if texto in SIGLAS_INGLATERRA or any(p in texto for p in PALABRAS_INGLATERRA):
        return "inglaterra"
    if texto in SIGLAS_EEUU or any(p in texto for p in PALABRAS_EEUU):
        return "eeuu"
    return "colombia"


def escala_del_sistema(perfil, sistema):
    """Responsabilidad: devolver (tramos, máximo del eje) del perfil en el sistema de notas dado.
    Cada tramo trae su color y su "piso" (límite inferior): colombia = min (eje 0 a 5);
    inglaterra = primer valor de uk_pct y eeuu = primer valor de usa_pct (eje 0 a 100)."""
    clave = {"inglaterra": "uk_pct", "eeuu": "usa_pct"}.get(sistema)
    tramos = tramos_con_color(perfil)
    for tramo in tramos:
        tramo["piso"] = tramo["min"] if clave is None else tramo[clave][0]
    return tramos, (5.0 if clave is None else 100.0)


def valor_en_sistema(nota, perfil, sistema):
    """Responsabilidad: convertir una nota colombiana (0 a 5) al número de la escala del sistema:
    la misma nota en colombia; el porcentaje de convertir_nota en inglaterra y eeuu."""
    if sistema not in ("inglaterra", "eeuu"):
        return float(nota)
    return float(convertir_nota(nota, perfil)[sistema]["porcentaje"].rstrip("%"))




# Prueba rápida con 3.5:
#print("COLLEGE:", convertir_nota(3.5, nivel="college"))
#print("UNIVERSIDAD:", convertir_nota(3.5, nivel="universidad"))
#print("NOTA:", ESCALAS_EQUIVALENCIA["college"][0]["min"])
#print("NOTA:", ESCALAS_EQUIVALENCIA["college"][2]["min"])
#print("NOTA:", ESCALAS_EQUIVALENCIA["universidad"][0]["min"])
#print("NOTA:", ESCALAS_EQUIVALENCIA["universidad"][2]["min"])





semaforo_college = crear_semaforo("college")
print(semaforo_college)  # usa intervalo >= 4.3 -> #5ce1e6
semaforo_uni = crear_semaforo("universidad")
print(semaforo_uni)      # usa intervalo >= 4.0 -> #6ee798
tramos = tramos_con_color("college")
for tramo in tramos:
    print(tramo["uk_pct"][0])     
