
import sys
import math
from pathlib import Path
import pygame

from nivel import crear_plataformas, crear_plataformas_nivel2, crear_plataformas_nivel3
from player import Player
from plataformas import DibujadorPlataformas
from enemy import Enemy, EnemyGuardian, GuardianBosque, MurcielagoFantasma, Zarvak


ANCHO, ALTO = 960, 640
FPS = 60
ANCHO_MUNDO = 3000
FACTOR_PARALLAX = 0.35
COLOR_FONDO = (30, 36, 56)
VIDA_MAXIMA = 100
DANO_FANTASMA = 10
DANO_GUARDIAN = 20
TIEMPO_ENTRE_GOLPES = 1000
TOTAL_LLAVES = 13

DANO_CUCHILLO = 25
TIEMPO_ENTRE_CUCHILLOS = 700
VELOCIDAD_CUCHILLO = 11

CARPETA_ASSETS = Path(__file__).resolve().parent / "assets"


class Cuchillo:

    def __init__(self, x, y, direccion):
        self.x = float(x)
        self.y = float(y)
        self.direccion = 1 if direccion >= 0 else -1
        self.velocidad = VELOCIDAD_CUCHILLO
        self.danio = DANO_CUCHILLO
        self.rect = pygame.Rect(round(self.x), round(self.y), 38, 12)
        self.activo = True

    def actualizar(self):
        if not self.activo:
            return

        self.x += self.velocidad * self.direccion
        self.rect.x = round(self.x)

        if self.rect.right < 0 or self.rect.left > ANCHO_MUNDO:
            self.activo = False

    def dibujar(self, pantalla, camara_x):
        if not self.activo:
            return

        centro_x = int(self.rect.centerx - camara_x)
        centro_y = self.rect.centery
        punta_x = centro_x + 18 * self.direccion
        punta_y = centro_y
        base_x = centro_x - 15 * self.direccion

        pygame.draw.ellipse(
            pantalla,
            (45, 105, 190),
            (centro_x - 25, centro_y - 7, 50, 14),
            2
        )

        puntos_hoja = [
            (punta_x, punta_y),
            (base_x, centro_y - 5),
            (base_x - 5 * self.direccion, centro_y),
            (base_x, centro_y + 5)
        ]

        pygame.draw.polygon(pantalla, (100, 190, 255), puntos_hoja)

        pygame.draw.polygon(
            pantalla,
            (225, 245, 255),
            [
                (punta_x, punta_y),
                (base_x, centro_y - 3),
                (base_x, centro_y + 1)
            ]
        )

        pygame.draw.line(
            pantalla,
            (35, 45, 65),
            (base_x - 5 * self.direccion, centro_y),
            (base_x - 12 * self.direccion, centro_y),
            5
        )

        pygame.draw.line(
            pantalla,
            (120, 190, 255),
            (base_x - 5 * self.direccion, centro_y - 2),
            (base_x - 12 * self.direccion, centro_y - 2),
            1
        )


# ============================================================
# FONDOS DE LOS NIVELES
# ============================================================

def cargar_fondo(numero_nivel=1):

    nombres = {
        1: "fondo_nivel1_completo.png",
        2: "fondo_nivel2.png",
        3: "fondo_nivel3.png"
    }

    nombre = nombres.get(numero_nivel, nombres[1])
    ruta = CARPETA_ASSETS / nombre

    if not ruta.is_file():
        print("No se encontró:", ruta)
        return None

    imagen_original = pygame.image.load(str(ruta)).convert()

    ancho_parallax = int(
        ANCHO + (ANCHO_MUNDO - ANCHO) * FACTOR_PARALLAX
    )

    ancho_original, alto_original = imagen_original.get_size()

    if ancho_original <= 0 or alto_original <= 0:
        return None

    escala_cubrir = max(
        ancho_parallax / ancho_original,
        ALTO / alto_original
    )

    tamano_cubrir = (
        max(1, int(ancho_original * escala_cubrir)),
        max(1, int(alto_original * escala_cubrir))
    )

    fondo_relleno = pygame.transform.smoothscale(
        imagen_original,
        tamano_cubrir
    )

    recorte_x = max(0, (tamano_cubrir[0] - ancho_parallax) // 2)
    recorte_y = max(0, (tamano_cubrir[1] - ALTO) // 2)

    fondo_relleno = fondo_relleno.subsurface(
        pygame.Rect(recorte_x, recorte_y, ancho_parallax, ALTO)
    ).copy()

    miniatura = pygame.transform.smoothscale(
        fondo_relleno,
        (max(1, ancho_parallax // 12), max(1, ALTO // 12))
    )

    fondo_relleno = pygame.transform.smoothscale(
        miniatura,
        (ancho_parallax, ALTO)
    )

    escala_completa = min(
        ancho_parallax / ancho_original,
        ALTO / alto_original
    )

    tamano_completo = (
        max(1, int(ancho_original * escala_completa)),
        max(1, int(alto_original * escala_completa))
    )

    imagen_completa = pygame.transform.smoothscale(
        imagen_original,
        tamano_completo
    )

    fondo_relleno.blit(
        imagen_completa,
        (
            (ancho_parallax - tamano_completo[0]) // 2,
            (ALTO - tamano_completo[1]) // 2
        )
    )

    return fondo_relleno


def preparar_fondo_parallax(fondo):

    if fondo is None:
        return None

    ancho = int(
        ANCHO + (ANCHO_MUNDO - ANCHO) * FACTOR_PARALLAX
    )

    if fondo.get_size() == (ancho, ALTO):
        return fondo

    return pygame.transform.smoothscale(
        fondo,
        (ancho, ALTO)
    )


# ============================================================
# CARGA DE RECURSOS
# ============================================================

def crear_imagen_llave_respaldo(alto=42):
    """Crea una llave dorada visible cuando no existe el PNG del asset."""
    alto = max(24, int(alto or 42))
    imagen = pygame.Surface((alto, alto), pygame.SRCALPHA)
    cx = int(alto * 0.31)
    cy = int(alto * 0.30)
    radio = max(5, int(alto * 0.19))
    grosor = max(3, int(alto * 0.09))
    dorado = (255, 205, 35)
    sombra = (135, 85, 10)

    pygame.draw.circle(imagen, sombra, (cx, cy), radio + 2, grosor + 2)
    pygame.draw.circle(imagen, dorado, (cx, cy), radio, grosor)
    pygame.draw.line(
        imagen, dorado,
        (cx + radio - 1, cy + radio - 1),
        (int(alto * 0.82), int(alto * 0.82)),
        grosor
    )
    pygame.draw.line(
        imagen, sombra,
        (cx + radio - 1, cy + radio),
        (int(alto * 0.82), int(alto * 0.82)),
        2
    )
    pygame.draw.line(
        imagen, dorado,
        (int(alto * 0.66), int(alto * 0.66)),
        (int(alto * 0.66), int(alto * 0.84)),
        max(3, grosor - 1)
    )
    pygame.draw.line(
        imagen, dorado,
        (int(alto * 0.76), int(alto * 0.76)),
        (int(alto * 0.76), int(alto * 0.91)),
        max(3, grosor - 1)
    )
    return imagen


def cargar_imagen(nombre, alto=None):

    ruta = CARPETA_ASSETS / nombre

    if not ruta.is_file():
        if "llave" in nombre.lower() or "key" in nombre.lower():
            alternativas = (
                "llave.png",
                "key.png",
                "llave_ciudad_flotante.png",
                "llave_nivel1.png"
            )
            ruta_alternativa = next(
                (CARPETA_ASSETS / archivo for archivo in alternativas
                 if (CARPETA_ASSETS / archivo).is_file()),
                None
            )
            if ruta_alternativa is None:
                print(
                    f"No se encontró {ruta.name}; se usará una llave dorada generada."
                )
                return crear_imagen_llave_respaldo(alto or 42)
            ruta = ruta_alternativa
        else:
            print("No se encontró:", ruta)
            return None

    try:
        imagen = pygame.image.load(str(ruta)).convert_alpha()
        limites = imagen.get_bounding_rect()

        if limites.width and limites.height:
            imagen = imagen.subsurface(limites).copy()

        if alto:
            ancho = max(
                1,
                int(imagen.get_width() * alto / imagen.get_height())
            )

            imagen = pygame.transform.smoothscale(
                imagen,
                (ancho, alto)
            )

        return imagen

    except pygame.error as error:
        print("Error al cargar", nombre, error)
        return None


def cargar_fuentes():

    ruta = CARPETA_ASSETS / "pirata-one-latin-400-normal.ttf"

    if ruta.is_file():
        return (
            pygame.font.Font(str(ruta), 48),
            pygame.font.Font(str(ruta), 29),
            pygame.font.Font(str(ruta), 24),
            pygame.font.Font(str(ruta), 27),
            pygame.font.Font(str(ruta), 27)
        )

    return (
        pygame.font.Font(None, 48),
        pygame.font.Font(None, 29),
        pygame.font.Font(None, 24),
        pygame.font.Font(None, 30),
        pygame.font.Font(None, 30)
    )


def cargar_sonido_llave():

    ruta = CARPETA_ASSETS / "sonido_llave.wav"

    if ruta.is_file():
        try:
            return pygame.mixer.Sound(str(ruta))
        except pygame.error:
            print("No se pudo cargar el sonido de la llave.")

    return None


# ============================================================
# MUSICA DEL JUEGO
# ============================================================

def reproducir_musica(nombre_archivo):
    """Reproduce música en bucle desde la subcarpeta de canciones."""
    if not pygame.mixer.get_init():
        return

    carpeta_musica = CARPETA_ASSETS / "cholito_menu_fondo_tranquilo"
    ruta = carpeta_musica / nombre_archivo

    if not ruta.is_file():
        print("No se encontró la música:", ruta)
        return

    try:
        pygame.mixer.music.load(str(ruta))
        pygame.mixer.music.set_volume(0.30)
        pygame.mixer.music.play(-1, fade_ms=1000)
    except pygame.error as error:
        print("No se pudo reproducir la música:", error)


# ============================================================
# LLAVES
# ============================================================

def crear_llaves(numero_nivel=1, llaves_ya_obtenidas=None):

    llaves_ya_obtenidas = llaves_ya_obtenidas or set()

    if numero_nivel == 1:
        posiciones = [
            (258, 454),
            (1638, 274),
            (2608, 254),
            (203, 122)
        ]

    elif numero_nivel == 2:
        plataformas_nivel = crear_plataformas_nivel2()
        indices_plataformas = [1, 4, 7, 10]
        posiciones = []

        for indice in indices_plataformas:
            plataforma = plataformas_nivel[indice]
            posiciones.append((
                plataforma.centerx - 22,
                plataforma.top - 44
            ))

    elif numero_nivel == 3:
        plataformas_nivel = crear_plataformas_nivel3()
        indices_plataformas = [1, 3, 5, 7, 9]
        posiciones = []

        for indice in indices_plataformas:
            plataforma = plataformas_nivel[indice]
            posiciones.append((
                plataforma.centerx - 22,
                plataforma.top - 44
            ))

    else:
        posiciones = []

    desplazamiento_id = {
        1: 0,
        2: 4,
        3: 8
    }.get(numero_nivel, 0)

    return [
        {
            "id": indice + desplazamiento_id,
            "rect": pygame.Rect(x, y, 44, 44),
            "recogida": indice + desplazamiento_id in llaves_ya_obtenidas
        }
        for indice, (x, y) in enumerate(posiciones)
    ]


# ============================================================
# PARTICULAS
# ============================================================

def crear_particulas(particulas, centro):

    for i in range(12):
        angulo = math.tau * i / 12

        particulas.append([
            float(centro[0]),
            float(centro[1]),
            math.cos(angulo) * 2.5,
            math.sin(angulo) * 2.5,
            30
        ])


def actualizar_particulas(particulas):

    for p in particulas[:]:
        p[0] += p[2]
        p[1] += p[3]
        p[4] -= 1

        if p[4] <= 0:
            particulas.remove(p)


def dibujar_particulas(pantalla, particulas, camara_x):

    for p in particulas:
        pygame.draw.circle(
            pantalla,
            (255, 220, 70),
            (int(p[0] - camara_x), int(p[1])),
            max(1, p[4] // 8)
        )


# ============================================================
# DIBUJAR LLAVES
# ============================================================

def dibujar_llaves(pantalla, llaves, imagen, camara_x, tiempo):

    for llave in llaves:

        if llave["recogida"]:
            continue

        rect = llave["rect"]
        x = rect.centerx - camara_x

        y = rect.centery + int(
            math.sin(tiempo * 0.004 + rect.x) * 5
        )

        if imagen is not None:
            pantalla.blit(
                imagen,
                imagen.get_rect(center=(x, y))
            )

        else:
            pygame.draw.circle(
                pantalla,
                (255, 205, 0),
                (x, y),
                12,
                4
            )


# ============================================================
# DIBUJAR PERSONAJES CON CAMARA
# ============================================================

def dibujar_personaje_con_camara(personaje, pantalla, camara_x):

    posicion = personaje.rect.topleft
    personaje.rect.x = posicion[0] - camara_x

    personaje.dibujar(pantalla)

    personaje.rect.topleft = posicion


# ============================================================
# BARRA DE VIDA
# ============================================================

_CACHE_BARRA_VIDA = {}


def dibujar_barra_vida(pantalla, imagen, vida):

    if imagen is None:
        pygame.draw.rect(
            pantalla,
            (70, 20, 20),
            (20, 20, 200, 20)
        )

        pygame.draw.rect(
            pantalla,
            (210, 20, 35),
            (
                20,
                20,
                int(200 * max(0, vida) / VIDA_MAXIMA),
                20
            )
        )

        return

    ancho_original, alto_original = imagen.get_size()

    factor = min(
        320 / ancho_original,
        135 / alto_original,
        1
    )

    ancho_imagen = max(1, int(ancho_original * factor))
    alto_imagen = max(1, int(alto_original * factor))

    clave_cache = (id(imagen), ancho_imagen, alto_imagen)
    imagen_ajustada = _CACHE_BARRA_VIDA.get(clave_cache)

    if imagen_ajustada is None:
        imagen_ajustada = pygame.transform.smoothscale(
            imagen,
            (ancho_imagen, alto_imagen)
        )
        _CACHE_BARRA_VIDA[clave_cache] = imagen_ajustada

    posicion_x = 12
    posicion_y = 8

    pantalla.blit(
        imagen_ajustada,
        (posicion_x, posicion_y)
    )

    ancho_barra = max(0, int(ancho_imagen * 0.64) - 6)
    alto_barra = max(4, int(alto_imagen * 0.14))

    x_barra = posicion_x + int(ancho_imagen * 0.225) + 3
    y_barra = posicion_y + int(alto_imagen * 0.42)

    vida_actual = max(0, min(vida, VIDA_MAXIMA))
    ancho_relleno = int(ancho_barra * vida_actual / VIDA_MAXIMA)

    pygame.draw.rect(
        pantalla,
        (205, 12, 28),
        (x_barra, y_barra, ancho_relleno, alto_barra),
        border_radius=4
    )


# ============================================================
# CONTADOR DE LLAVES
# ============================================================

def dibujar_contador_llaves(pantalla, fuente, cantidad, imagen_llave):

    fondo = pygame.Rect(
        ANCHO - 235,
        20,
        215,
        50
    )

    pygame.draw.rect(
        pantalla,
        (10, 25, 53),
        fondo,
        border_radius=12
    )

    pygame.draw.rect(
        pantalla,
        (225, 174, 62),
        fondo,
        3,
        border_radius=12
    )

    if imagen_llave is not None:
        icono = pygame.transform.smoothscale(
            imagen_llave,
            (33, 33)
        )

        pantalla.blit(
            icono,
            (fondo.x + 8, fondo.y + 8)
        )

    texto = fuente.render(
        f"LLAVES: {cantidad:02d}/{TOTAL_LLAVES:02d}",
        True,
        (242, 190, 76)
    )

    pantalla.blit(
        texto,
        (fondo.x + 48, fondo.y + 12)
    )


# ============================================================
# BOTONES Y MENUS
# ============================================================

def dibujar_boton(pantalla, rect, texto, fuente, color):

    pygame.draw.rect(
        pantalla,
        (0, 0, 0),
        rect.move(4, 5),
        border_radius=12
    )

    pygame.draw.rect(
        pantalla,
        (12, 23, 43),
        rect,
        border_radius=12
    )

    pygame.draw.rect(
        pantalla,
        (218, 166, 61),
        rect,
        3,
        border_radius=12
    )

    imagen = fuente.render(texto, True, color)
    pantalla.blit(imagen, imagen.get_rect(center=rect.center))


def dibujar_menu_final(pantalla, titulo, subtitulo, fuentes, victoria):

    fuente_titulo, fuente_boton, fuente_texto = fuentes

    oscurecer = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    oscurecer.fill((0, 0, 0, 210))
    pantalla.blit(oscurecer, (0, 0))

    panel = pygame.Rect(ANCHO // 2 - 380, 145, 760, 370)

    pygame.draw.rect(
        pantalla,
        (9, 17, 34),
        panel,
        border_radius=22
    )

    pygame.draw.rect(
        pantalla,
        (218, 166, 61),
        panel,
        4,
        border_radius=22
    )

    color = (255, 205, 75) if victoria else (255, 75, 75)

    imagen = fuente_titulo.render(titulo, True, color)
    pantalla.blit(imagen, imagen.get_rect(center=(ANCHO // 2, 225)))

    imagen = fuente_texto.render(subtitulo, True, (235, 235, 235))
    pantalla.blit(imagen, imagen.get_rect(center=(ANCHO // 2, 290)))

    boton = pygame.Rect(ANCHO // 2 - 210, 355, 420, 65)

    texto = "SIGUIENTE NIVEL" if victoria else "VOLVER A JUGAR"
    color_boton = (255, 220, 130) if victoria else (255, 130, 130)

    dibujar_boton(
        pantalla,
        boton,
        texto,
        fuente_boton,
        color_boton
    )

    return boton


# ============================================================
# FONDO DEL MENU PRINCIPAL
# ============================================================

def cargar_fondo_menu():
    """
    Busca el archivo del menú dentro de assets.
    Acepta nombres como 'fondo principal.png', 'fondo principal.jpg'
    o 'fondo principal' con cualquier extensión compatible.
    """

    extensiones = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}

    if not CARPETA_ASSETS.is_dir():
        print("No se encontró la carpeta assets.")
        return None

    for archivo in CARPETA_ASSETS.iterdir():

        if (
            archivo.is_file()
            and archivo.stem.strip().lower() == "fondo principal"
            and archivo.suffix.lower() in extensiones
        ):

            try:
                return pygame.image.load(str(archivo)).convert()

            except pygame.error as error:
                print("No se pudo cargar el fondo principal:", error)
                return None

    print("No se encontró 'fondo principal' dentro de assets.")
    return None


def dibujar_fondo_pantalla_completa(pantalla, imagen):

    if imagen is None:
        pantalla.fill((8, 13, 29))
        return

    ancho_original, alto_original = imagen.get_size()

    if ancho_original <= 0 or alto_original <= 0:
        pantalla.fill((8, 13, 29))
        return

    escala = max(
        ANCHO / ancho_original,
        ALTO / alto_original
    )

    nuevo_ancho = max(1, int(ancho_original * escala))
    nuevo_alto = max(1, int(alto_original * escala))

    imagen_ajustada = pygame.transform.smoothscale(
        imagen,
        (nuevo_ancho, nuevo_alto)
    )

    recorte_x = (nuevo_ancho - ANCHO) // 2
    recorte_y = (nuevo_alto - ALTO) // 2

    pantalla.blit(
        imagen_ajustada,
        (0, 0),
        pygame.Rect(
            recorte_x,
            recorte_y,
            ANCHO,
            ALTO
        )
    )


def dibujar_menu_inicio(pantalla, fuentes, tiempo, fondo_menu):

    fuente_titulo = fuentes[0]
    fuente_boton = fuentes[3]
    fuente_texto = fuentes[2]

    dibujar_fondo_pantalla_completa(
        pantalla,
        fondo_menu
    )

    capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    capa.fill((5, 9, 25, 105))
    pantalla.blit(capa, (0, 0))

    pulso = 100 + int((math.sin(tiempo * 0.002) + 1) * 15)
    halo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)

    pygame.draw.circle(
        halo,
        (45, 115, 255, 24),
        (ANCHO // 2, 285),
        pulso + 145
    )

    pantalla.blit(halo, (0, 0))

    titulo_principal = fuente_titulo.render(
        "CHOLITO",
        True,
        (255, 225, 145)
    )

    pantalla.blit(
        titulo_principal,
        titulo_principal.get_rect(
            center=(ANCHO // 2, 175)
        )
    )

    ruta_fuente = CARPETA_ASSETS / "pirata-one-latin-400-normal.ttf"

    if ruta_fuente.is_file():
        fuente_subtitulo = pygame.font.Font(
            str(ruta_fuente),
            38
        )
    else:
        fuente_subtitulo = pygame.font.Font(None, 42)

    titulo_secundario = fuente_subtitulo.render(
        "EL REINO DE LOS PORTALES",
        True,
        (240, 245, 255)
    )

    if titulo_secundario.get_width() > ANCHO - 80:

        factor = (ANCHO - 80) / titulo_secundario.get_width()

        titulo_secundario = pygame.transform.smoothscale(
            titulo_secundario,
            (
                int(titulo_secundario.get_width() * factor),
                int(titulo_secundario.get_height() * factor)
            )
        )

    pantalla.blit(
        titulo_secundario,
        titulo_secundario.get_rect(
            center=(ANCHO // 2, 235)
        )
    )

    descripcion = fuente_texto.render(
        "Una aventura para rescatar a su hermano.",
        True,
        (230, 237, 255)
    )

    pantalla.blit(
        descripcion,
        descripcion.get_rect(
            center=(ANCHO // 2, 315)
        )
    )

    boton = pygame.Rect(
        ANCHO // 2 - 190,
        405,
        380,
        76
    )

    color_boton = (
        (255, 235, 175)
        if boton.collidepoint(pygame.mouse.get_pos())
        else (255, 210, 115)
    )

    dibujar_boton(
        pantalla,
        boton,
        "COMENZAR JUEGO",
        fuente_boton,
        color_boton
    )

    return boton


# ============================================================
# CREAR PERSONAJES
# ============================================================

def crear_personajes():

    return (
        Player(80, 450),
        Enemy(700, 515),
        EnemyGuardian(ANCHO_MUNDO - 250, 515)
    )


def crear_guardian_bosque(plataformas):

    plataforma = plataformas[6]
    posicion_x = ANCHO_MUNDO - 390

    return GuardianBosque(
        posicion_x,
        plataforma.top - 150
    )


def crear_murcielagos_nivel2():

    posiciones = [
        (650, 260),
        (1450, 190),
        (1900, 350),
        (2250, 270)
    ]

    return [
        MurcielagoFantasma(x, y)
        for x, y in posiciones
    ]


def crear_plataformas_nivel3_con_plataforma_central():
    """Usa las plataformas del nivel 3 definidas en nivel.py."""
    # La plataforma central ya está definida en crear_plataformas_nivel3().
    # No se agrega otra para evitar que aparezca duplicada.
    return crear_plataformas_nivel3()


# ============================================================
# REINICIAR NIVEL
# ============================================================

def reiniciar_nivel(nivel_actual, llaves_obtenidas):

    jugador, enemigo, guardian = crear_personajes()

    if nivel_actual == 2:

        plataformas = crear_plataformas_nivel2()
        guardian_bosque = crear_guardian_bosque(plataformas)
        murcielagos = crear_murcielagos_nivel2()

    elif nivel_actual == 3:

        plataformas = crear_plataformas_nivel3_con_plataforma_central()

        guardian_bosque = Zarvak(
            ANCHO_MUNDO - 390,
            plataformas[-2].top - 150
        )

        murcielagos = []

    else:

        plataformas = crear_plataformas()
        guardian_bosque = None
        murcielagos = []

    llaves = crear_llaves(
        nivel_actual,
        llaves_obtenidas
    )

    return (
        jugador,
        enemigo,
        guardian,
        plataformas,
        guardian_bosque,
        murcielagos,
        llaves
    )


# ============================================================
# COMBATE CON CUCHILLOS
# ============================================================

def lanzar_cuchillo(jugador, cuchillos):

    direccion = 1 if jugador.mira_derecha else -1

    x = (
        jugador.rect.right
        if direccion > 0
        else jugador.rect.left - 38
    )

    y = jugador.rect.centery - 6

    cuchillos.append(
        Cuchillo(x, y, direccion)
    )


def actualizar_cuchillos(cuchillos):

    for cuchillo in cuchillos[:]:

        cuchillo.actualizar()

        if not cuchillo.activo:
            cuchillos.remove(cuchillo)


def comprobar_impactos_cuchillos(cuchillos, enemigos):

    for cuchillo in cuchillos[:]:

        if not cuchillo.activo:
            continue

        for enemigo in enemigos:

            if enemigo is None:
                continue

            if not hasattr(enemigo, "recibir_danio"):
                continue

            if hasattr(enemigo, "esta_muerto"):

                if enemigo.esta_muerto():
                    continue

            elif getattr(enemigo, "muerto", False):
                continue

            if cuchillo.rect.colliderect(enemigo.rect):

                enemigo.recibir_danio(
                    cuchillo.danio,
                    cuchillo.direccion
                )

                cuchillo.activo = False

                if cuchillo in cuchillos:
                    cuchillos.remove(cuchillo)

                break


# ============================================================
# JUEGO PRINCIPAL
# ============================================================

def main():

    pygame.init()

    try:
        pygame.mixer.init()
    except pygame.error:
        pass

    pantalla = pygame.display.set_mode((ANCHO, ALTO))

    pygame.display.set_caption(
        "CHOLITO: EL REINO DE LOS PORTALES"
    )

    reloj = pygame.time.Clock()

    fuentes = cargar_fuentes()
    fuente_gotica = fuentes[1]
    fuente = fuentes[2]
    fuente_boton = fuentes[3]

    imagen_llave = cargar_imagen(
        "llave_1_ciudad_flotante.png",
        42
    )

    barra_vida = cargar_imagen("barra_vida.png")
    portal_imagen = cargar_imagen("portal.png")

    fondo_menu = cargar_fondo_menu()

    sonido_llave = cargar_sonido_llave()

    nivel_actual = 1
    plataformas = crear_plataformas()

    dibujador = DibujadorPlataformas()

    jugador, enemigo, guardian = crear_personajes()

    guardian_bosque = None
    murcielagos = []

    cuchillos = []

    ultimo_lanzamiento_cuchillo = 0
    ultimo_golpe_guardian = 0
    ultimo_golpe_murcielago = 0

    vida = VIDA_MAXIMA

    llaves_recolectadas = 0
    llaves_obtenidas = set()

    llaves = crear_llaves(
        nivel_actual,
        llaves_obtenidas
    )

    particulas = []

    muerto = False
    nivel_completado = False

    boton_final = None

    mensaje = ""
    mensaje_final = ""

    puerta = pygame.Rect(
        ANCHO_MUNDO - 180,
        470,
        90,
        130
    )

    fondo = cargar_fondo(nivel_actual)
    fondo_parallax = preparar_fondo_parallax(fondo)

    ejecutando = True
    juego_iniciado = False

    # Música del menú
    reproducir_musica("menu_fondo_tranquilo.wav")

    boton_inicio = pygame.Rect(
        ANCHO // 2 - 190,
        405,
        380,
        76
    )

    while ejecutando:

        ahora = pygame.time.get_ticks()

        # ====================================================
        # EVENTOS
        # ====================================================

        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                ejecutando = False

            if evento.type == pygame.KEYDOWN:

                if evento.key == pygame.K_ESCAPE:
                    ejecutando = False

                if evento.key in (
                    pygame.K_SPACE,
                    pygame.K_UP,
                    pygame.K_w
                ) and not muerto and not nivel_completado:
                    jugador.saltar()

                if (
                    evento.key == pygame.K_a
                    and not muerto
                    and not nivel_completado
                    and ahora - ultimo_lanzamiento_cuchillo >= TIEMPO_ENTRE_CUCHILLOS
                ):
                    lanzar_cuchillo(jugador, cuchillos)
                    ultimo_lanzamiento_cuchillo = ahora

                if evento.key == pygame.K_r and muerto:

                    (
                        jugador,
                        enemigo,
                        guardian,
                        plataformas,
                        guardian_bosque,
                        murcielagos,
                        llaves
                    ) = reiniciar_nivel(
                        nivel_actual,
                        llaves_obtenidas
                    )

                    cuchillos.clear()
                    vida = VIDA_MAXIMA

                    ultimo_golpe_guardian = 0
                    ultimo_golpe_murcielago = 0
                    ultimo_lanzamiento_cuchillo = 0

                    muerto = False
                    nivel_completado = False
                    mensaje = ""

                    fondo = cargar_fondo(nivel_actual)
                    fondo_parallax = preparar_fondo_parallax(fondo)

            # =================================================
            # CLIC DEL MOUSE
            # =================================================

            if evento.type == pygame.MOUSEBUTTONDOWN:

                if (
                    evento.button == 1
                    and not juego_iniciado
                    and boton_inicio.collidepoint(evento.pos)
                ):
                    juego_iniciado = True

                    # Música del nivel 1
                    reproducir_musica("nivel1_aventura_heroica.wav")

                if (
                    evento.button == 1
                    and boton_final is not None
                    and boton_final.collidepoint(evento.pos)
                ):

                    if nivel_completado and nivel_actual in (1, 2):

                        nivel_actual += 1

                        vida = VIDA_MAXIMA

                        if nivel_actual == 2:

                            # Música del nivel 2
                            reproducir_musica("nivel2_bosque_encantado.wav")

                            plataformas = crear_plataformas_nivel2()
                            guardian_bosque = crear_guardian_bosque(plataformas)
                            murcielagos = crear_murcielagos_nivel2()

                        else:

                            # Música del nivel 3
                            reproducir_musica("nivel3_zarvak_epico.wav")

                            plataformas = crear_plataformas_nivel3_con_plataforma_central()

                            guardian_bosque = Zarvak(
                                ANCHO_MUNDO - 390,
                                plataformas[-2].top - 150
                            )

                            murcielagos = []

                        jugador = Player(80, 450)
                        enemigo = None
                        guardian = None

                        cuchillos.clear()

                        ultimo_golpe_guardian = 0
                        ultimo_golpe_murcielago = 0
                        ultimo_lanzamiento_cuchillo = 0

                        llaves = crear_llaves(
                            nivel_actual,
                            llaves_obtenidas
                        )

                        nivel_completado = False
                        muerto = False
                        mensaje = ""

                        puerta = pygame.Rect(
                            ANCHO_MUNDO - 180,
                            470,
                            90,
                            130
                        )

                        fondo = cargar_fondo(nivel_actual)
                        fondo_parallax = preparar_fondo_parallax(fondo)

                    elif muerto:

                        (
                            jugador,
                            enemigo,
                            guardian,
                            plataformas,
                            guardian_bosque,
                            murcielagos,
                            llaves
                        ) = reiniciar_nivel(
                            nivel_actual,
                            llaves_obtenidas
                        )

                        cuchillos.clear()
                        vida = VIDA_MAXIMA

                        ultimo_golpe_guardian = 0
                        ultimo_golpe_murcielago = 0
                        ultimo_lanzamiento_cuchillo = 0

                        muerto = False
                        nivel_completado = False
                        mensaje = ""

                        fondo = cargar_fondo(nivel_actual)
                        fondo_parallax = preparar_fondo_parallax(fondo)

        # ====================================================
        # CONTROLES
        # ====================================================

        teclas = pygame.key.get_pressed()

        if juego_iniciado and not muerto and not nivel_completado:

            if teclas[pygame.K_LEFT]:
                jugador.mover_izquierda()

            elif teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
                jugador.mover_derecha()

            else:
                jugador.detener()

            # ================================================
            # ACTUALIZAR NIVELES
            # ================================================

            if nivel_actual == 1:

                jugador.actualizar(plataformas)

                if enemigo is not None:
                    enemigo.actualizar(jugador, plataformas)

                if guardian is not None:

                    cerca_del_portal = abs(
                        jugador.rect.centerx - puerta.centerx
                    ) <= 750

                    guardian.velocidad = (
                        3.6 if cerca_del_portal else 2.2
                    )

                    guardian.velocidad_vertical = (
                        2.4 if cerca_del_portal else 1.8
                    )

                    guardian.distancia_activacion = (
                        800 if cerca_del_portal else 500
                    )

                    guardian.actualizar(jugador, plataformas)

            elif nivel_actual in (2, 3):

                jugador.actualizar(plataformas)

                if guardian_bosque is not None:

                    cerca_del_portal = abs(
                        jugador.rect.centerx - puerta.centerx
                    ) <= 850

                    guardian_bosque.distancia_activacion = ANCHO_MUNDO

                    guardian_bosque.distancia_ataque = (
                        650 if cerca_del_portal else 520
                    )

                    guardian_bosque.actualizar(jugador, plataformas)

                for murcielago in murcielagos:
                    murcielago.actualizar(jugador, plataformas)

            # ================================================
            # ACTUALIZAR CUCHILLOS
            # ================================================

            actualizar_cuchillos(cuchillos)

            if nivel_actual == 1:
                enemigos_atacables = [enemigo, guardian]
            else:
                enemigos_atacables = [guardian_bosque] + murcielagos

            comprobar_impactos_cuchillos(
                cuchillos,
                enemigos_atacables
            )

            # ================================================
            # RECOGER LLAVES
            # ================================================

            for llave in llaves:

                if (
                    not llave["recogida"]
                    and jugador.rect.colliderect(llave["rect"])
                ):

                    llave["recogida"] = True
                    llaves_obtenidas.add(llave["id"])
                    llaves_recolectadas += 1

                    crear_particulas(
                        particulas,
                        llave["rect"].center
                    )

                    if sonido_llave is not None:
                        sonido_llave.play()

            if llaves_recolectadas >= TOTAL_LLAVES:
                mensaje_final = "¡Has conseguido todas las llaves!"

            # ================================================
            # DAÑO RECIBIDO EN NIVEL 1
            # ================================================

            if nivel_actual == 1:

                if ahora - ultimo_golpe_guardian >= TIEMPO_ENTRE_GOLPES:

                    if (
                        enemigo is not None
                        and not enemigo.esta_muerto()
                        and enemigo.rect.colliderect(jugador.rect)
                    ):
                        vida = max(0, vida - DANO_FANTASMA)
                        ultimo_golpe_guardian = ahora

                    elif (
                        guardian is not None
                        and not guardian.esta_muerto()
                        and guardian.rect.colliderect(jugador.rect)
                    ):
                        vida = max(0, vida - DANO_GUARDIAN)
                        ultimo_golpe_guardian = ahora

                if guardian is not None:

                    for proyectil in guardian.proyectiles[:]:

                        if proyectil["rect"].colliderect(jugador.rect):

                            guardian.quitar_proyectil(proyectil)

                            if ahora - ultimo_golpe_guardian >= TIEMPO_ENTRE_GOLPES:
                                vida = max(0, vida - DANO_GUARDIAN)
                                ultimo_golpe_guardian = ahora

                            break

            # ================================================
            # DAÑO RECIBIDO EN NIVELES 2 Y 3
            # ================================================

            elif nivel_actual in (2, 3):

                if guardian_bosque is not None:

                    if ahora - ultimo_golpe_guardian >= TIEMPO_ENTRE_GOLPES:

                        if (
                            not guardian_bosque.esta_muerto()
                            and guardian_bosque.rect.colliderect(jugador.rect)
                        ):
                            vida = max(0, vida - DANO_GUARDIAN)
                            ultimo_golpe_guardian = ahora

                    for proyectil in guardian_bosque.proyectiles[:]:

                        if proyectil["rect"].colliderect(jugador.rect):

                            guardian_bosque.quitar_proyectil(proyectil)

                            if ahora - ultimo_golpe_guardian >= TIEMPO_ENTRE_GOLPES:
                                vida = max(0, vida - DANO_GUARDIAN)
                                ultimo_golpe_guardian = ahora

                            break

                if ahora - ultimo_golpe_murcielago >= TIEMPO_ENTRE_GOLPES:

                    for murcielago in murcielagos:

                        if (
                            not murcielago.esta_muerto()
                            and murcielago.tocar_jugador(jugador)
                        ):
                            vida = max(0, vida - DANO_FANTASMA)
                            ultimo_golpe_murcielago = ahora
                            break

            # ================================================
            # COMPROBAR MUERTE DEL JUGADOR
            # ================================================

            if vida <= 0:
                muerto = True

            # ================================================
            # PROTECCION DE LA PUERTA
            # ================================================

            if nivel_actual == 1:

                enemigo_cerca = (
                    enemigo is not None
                    and not enemigo.esta_muerto()
                    and abs(enemigo.rect.centerx - puerta.centerx) < 120
                    and abs(enemigo.rect.bottom - puerta.bottom) < 100
                )

                guardian_cerca = (
                    guardian is not None
                    and not guardian.esta_muerto()
                    and abs(guardian.rect.centerx - puerta.centerx) < 120
                    and abs(guardian.rect.bottom - puerta.bottom) < 100
                )

            else:

                enemigo_cerca = False

                guardian_cerca = (
                    guardian_bosque is not None
                    and not guardian_bosque.esta_muerto()
                )

            mensaje = ""

            if jugador.rect.colliderect(puerta):

                if enemigo_cerca or guardian_cerca:
                    mensaje = "¡Los enemigos protegen la salida!"

                else:
                    nivel_completado = True

        # ====================================================
        # ACTUALIZAR PARTICULAS
        # ====================================================

        actualizar_particulas(particulas)

        # ====================================================
        # CAMARA
        # ====================================================

        camara_x = max(
            0,
            min(
                jugador.rect.centerx - ANCHO // 2,
                ANCHO_MUNDO - ANCHO
            )
        )

        # ====================================================
        # DIBUJAR ESCENA
        # ====================================================

        pantalla.fill(COLOR_FONDO)

        if fondo_parallax is not None:
            pantalla.blit(
                fondo_parallax,
                (-int(camara_x * FACTOR_PARALLAX), 0)
            )

        plataformas_pantalla = [
            pygame.Rect(
                p.x - camara_x,
                p.y,
                p.width,
                p.height
            )
            for p in plataformas
        ]

        # ================================================
        # PLATAFORMAS
        # ================================================

        dibujador.dibujar(
            pantalla,
            plataformas_pantalla,
            nivel_actual
        )

        # ================================================
        # LLAVES Y PARTICULAS
        # ================================================

        tiempo = pygame.time.get_ticks()

        dibujar_llaves(
            pantalla,
            llaves,
            imagen_llave,
            camara_x,
            tiempo
        )

        dibujar_particulas(
            pantalla,
            particulas,
            camara_x
        )

        # ================================================
        # PORTAL
        # ================================================

        if portal_imagen is not None:

            centro = puerta.centerx - camara_x
            ancho_original, alto_original = portal_imagen.get_size()

            if ancho_original > 0 and alto_original > 0:

                escala = min(
                    165 / ancho_original,
                    220 / alto_original
                )

                tamano_portal = (
                    max(1, int(ancho_original * escala)),
                    max(1, int(alto_original * escala))
                )

                if not hasattr(main, "_cache_portal"):
                    main._cache_portal = {}

                clave_portal = (id(portal_imagen), tamano_portal)
                portal_ajustado = main._cache_portal.get(clave_portal)

                if portal_ajustado is None:
                    portal_ajustado = pygame.transform.smoothscale(
                        portal_imagen,
                        tamano_portal
                    )
                    luces_preparadas = []
                    for tamano, color, y_luz in (
                        ((150, 28), (35, 115, 255, 12), 565),
                        ((115, 21), (145, 55, 255, 15), 570),
                        ((80, 14), (70, 160, 255, 18), 575)
                    ):
                        luz = pygame.Surface(tamano, pygame.SRCALPHA)
                        pygame.draw.ellipse(luz, color, (0, 0, *tamano))
                        luces_preparadas.append((luz, y_luz))
                    main._cache_portal[clave_portal] = (portal_ajustado, luces_preparadas)
                else:
                    portal_ajustado, luces_preparadas = portal_ajustado

                for luz, y in luces_preparadas:
                    tamano = luz.get_size()

                    pantalla.blit(
                        luz,
                        (centro - tamano[0] // 2, y)
                    )

                portal_rect = portal_ajustado.get_rect(
                    midbottom=(centro, 600)
                )

                pantalla.blit(portal_ajustado, portal_rect)

        # ================================================
        # JUGADOR
        # ================================================

        dibujar_personaje_con_camara(
            jugador,
            pantalla,
            camara_x
        )

        # ================================================
        # ENEMIGOS NIVEL 1
        # ================================================

        if nivel_actual == 1:

            if enemigo is not None:
                dibujar_personaje_con_camara(
                    enemigo,
                    pantalla,
                    camara_x
                )

            if guardian is not None:
                dibujar_personaje_con_camara(
                    guardian,
                    pantalla,
                    camara_x
                )

                guardian.dibujar_proyectiles(
                    pantalla,
                    camara_x
                )

        # ================================================
        # ENEMIGOS NIVELES 2 Y 3
        # ================================================

        elif nivel_actual in (2, 3):

            if guardian_bosque is not None:
                dibujar_personaje_con_camara(
                    guardian_bosque,
                    pantalla,
                    camara_x
                )

                guardian_bosque.dibujar_proyectiles(
                    pantalla,
                    camara_x
                )

            for murcielago in murcielagos:
                murcielago.dibujar(
                    pantalla,
                    camara_x
                )

        # ================================================
        # DIBUJAR CUCHILLOS
        # ================================================

        for cuchillo in cuchillos:
            cuchillo.dibujar(
                pantalla,
                camara_x
            )

        # ================================================
        # INTERFAZ
        # ================================================

        dibujar_barra_vida(
            pantalla,
            barra_vida,
            vida
        )

        dibujar_contador_llaves(
            pantalla,
            fuente_gotica,
            llaves_recolectadas,
            imagen_llave
        )

        if mensaje:
            texto = fuente.render(
                mensaje,
                True,
                (255, 80, 80)
            )

            pantalla.blit(
                texto,
                (ANCHO // 2 - texto.get_width() // 2, 100)
            )

        # ================================================
        # MENU DE NIVEL COMPLETADO
        # ================================================

        if nivel_completado:

            subtitulo = mensaje_final or "Has conseguido escapar."

            boton_final = dibujar_menu_final(
                pantalla,
                f"¡NIVEL {nivel_actual} COMPLETADO!",
                subtitulo,
                fuentes[:3],
                True
            )

        # ================================================
        # GAME OVER
        # ================================================

        if muerto:

            boton_final = dibujar_menu_final(
                pantalla,
                "¡GAME OVER!",
                "Cholito ha sido derrotado.",
                fuentes[:3],
                False
            )

        if not juego_iniciado:

            boton_inicio = dibujar_menu_inicio(
                pantalla,
                fuentes,
                pygame.time.get_ticks(),
                fondo_menu
            )

        pygame.display.flip()
        reloj.tick(FPS)


# ============================================================
# EJECUTAR JUEGO
# ============================================================

if __name__ == "__main__":
    main()
