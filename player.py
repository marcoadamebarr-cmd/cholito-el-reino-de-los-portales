from pathlib import Path
import pygame
from colisiones import mover_con_colisiones

CARPETA_SPRITES = Path(__file__).resolve().parent / "assets" / "player" / "cholito"
ESTADOS = ("idle", "run", "jump", "fall")
VELOCIDAD_ANIMACION = 0.15


def cargar_animaciones():
    """Carga, recorta y escala los sprites conservando sus proporciones."""
    animaciones = {}

    for estado in ESTADOS:
        carpeta = CARPETA_SPRITES / estado
        archivos = sorted(carpeta.glob("*.png")) if carpeta.is_dir() else []
        animaciones[estado] = []

        for ruta in archivos:
            imagen = pygame.image.load(str(ruta)).convert_alpha()
            limites = imagen.get_bounding_rect(min_alpha=20)
            if limites.width == 0 or limites.height == 0:
                continue
            imagen = imagen.subsurface(limites).copy()

            altura = 90
            proporcion = altura / imagen.get_height()
            ancho = max(1, int(imagen.get_width() * proporcion))
            imagen = pygame.transform.smoothscale(imagen, (ancho, altura))

            lienzo = pygame.Surface((90, 120), pygame.SRCALPHA)
            posicion = imagen.get_rect(midbottom=(45, 110))
            lienzo.blit(imagen, posicion)
            animaciones[estado].append(lienzo)

    if not animaciones["idle"]:
        raise FileNotFoundError(
            f"No hay sprites de idle en: {CARPETA_SPRITES / 'idle'}"
        )
    for estado in ESTADOS:
        if not animaciones[estado]:
            animaciones[estado] = animaciones["idle"]

    return animaciones


class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 40, 55)
        self.x, self.y = float(x), float(y)
        self.velocidad_x = 0
        self.velocidad_y = 0
        self.velocidad_movimiento = 5
        self.fuerza_salto = -13
        self.gravedad = 0.6
        self.velocidad_caida_maxima = 14
        self.en_suelo = False
        self.mira_derecha = True
        self.animaciones = cargar_animaciones()
        self.estado = "idle"
        self.cuadro = 0.0
        self.vida = 100
        self.vida_maxima = 100

    def mover_izquierda(self):
        self.velocidad_x = -self.velocidad_movimiento
        self.mira_derecha = False

    def mover_derecha(self):
        self.velocidad_x = self.velocidad_movimiento
        self.mira_derecha = True

    def detener(self):
        self.velocidad_x = 0

    def saltar(self):
        if self.en_suelo:
            self.velocidad_y = self.fuerza_salto
            self.en_suelo = False

    def actualizar(self, plataformas, ancho_pantalla=None):
        self.velocidad_y = min(
            self.velocidad_y + self.gravedad,
            self.velocidad_caida_maxima
        )
        mover_con_colisiones(self, plataformas)
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

        if not self.en_suelo:
            estado = "jump" if self.velocidad_y < 0 else "fall"
        elif self.velocidad_x:
            estado = "run"
        else:
            estado = "idle"

        if estado != self.estado:
            self.estado = estado
            self.cuadro = 0.0

        cuadros = self.animaciones[self.estado]
        if cuadros:
            self.cuadro = (
                self.cuadro + VELOCIDAD_ANIMACION
            ) % len(cuadros)

    def dibujar(self, pantalla):
        cuadros = self.animaciones[self.estado]
        if not cuadros:
            pygame.draw.rect(
                pantalla, (255, 190, 70), self.rect, border_radius=6
            )
            return

        imagen = cuadros[int(self.cuadro) % len(cuadros)]
        if not self.mira_derecha:
            imagen = pygame.transform.flip(imagen, True, False)

        posicion = imagen.get_rect(midbottom=self.rect.midbottom)
        posicion.y += 10

        mascara = pygame.mask.from_surface(imagen)
        contorno = mascara.to_surface(
            setcolor=(207, 192, 161, 210),
            unsetcolor=(0, 0, 0, 0)
        )
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            pantalla.blit(contorno, posicion.move(dx, dy))
        pantalla.blit(imagen, posicion)


class Cuchillo:
    """Proyectil físico que Cholito lanza horizontalmente."""

    VELOCIDAD = 11
    DANIO = 25

    def __init__(self, x, y, direccion):
        self.direccion = 1 if direccion >= 0 else -1
        self.x = float(x)
        self.y = float(y)
        self.rect = pygame.Rect(round(x), round(y), 30, 10)
        self.activo = True

    def actualizar(self, ancho_mundo=3000):
        self.x += self.VELOCIDAD * self.direccion
        self.rect.x = round(self.x)
        if self.rect.right < 0 or self.rect.left > ancho_mundo:
            self.activo = False

    def dibujar(self, pantalla, camara_x=0):
        if not self.activo:
            return

        centro_x = self.rect.centerx - camara_x
        centro_y = self.rect.centery

        brillo = pygame.Surface((48, 30), pygame.SRCALPHA)
        pygame.draw.ellipse(
            brillo, (35, 145, 255, 55), (0, 4, 48, 22)
        )
        pantalla.blit(brillo, (centro_x - 24, centro_y - 15))

        if self.direccion > 0:
            puntos = [
                (centro_x - 13, centro_y - 4),
                (centro_x + 10, centro_y - 4),
                (centro_x + 15, centro_y),
                (centro_x + 10, centro_y + 4),
                (centro_x - 13, centro_y + 4)
            ]
        else:
            puntos = [
                (centro_x + 13, centro_y - 4),
                (centro_x - 10, centro_y - 4),
                (centro_x - 15, centro_y),
                (centro_x - 10, centro_y + 4),
                (centro_x + 13, centro_y + 4)
            ]

        pygame.draw.polygon(pantalla, (205, 235, 255), puntos)
        pygame.draw.polygon(pantalla, (55, 155, 255), puntos, 1)