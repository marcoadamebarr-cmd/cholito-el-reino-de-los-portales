from pathlib import Path
import pygame


class DibujadorPlataformas:
    """Dibuja las plataformas de los tres niveles."""

    def __init__(self):
        self.ruta_assets = Path(__file__).resolve().parent / "assets"

        self.imagenes = {
            1: self.cargar_imagen("plataforma.png"),
            2: self.cargar_imagen("plataforma_roca_nivel2.png"),
            3: self.cargar_imagen("plataforma_celestial.png")
        }

        self.cache = {}

    def cargar_imagen(self, nombre):
        ruta = self.ruta_assets / nombre

        if not ruta.is_file():
            print(f"No se encontró la imagen: {ruta}")
            return None

        imagen = pygame.image.load(str(ruta)).convert_alpha()

        limites = imagen.get_bounding_rect(min_alpha=30)

        if limites.width and limites.height:
            imagen = imagen.subsurface(limites).copy()

        return imagen

    def imagen_escalada(self, imagen, ancho, alto):
        medida = (ancho, alto)

        clave = (id(imagen), ancho, alto)

        if clave not in self.cache:
            self.cache[clave] = pygame.transform.smoothscale(
                imagen,
                medida
            )

        return self.cache[clave]

    def dibujar(self, pantalla, plataformas, nivel=1):

        imagen = self.imagenes.get(nivel)

        for rect in plataformas:

            alto_imagen = int(rect.height * 1.2)

            if imagen is None:

                colores = {
                    1: (255, 210, 160),
                    2: (100, 100, 100),
                    3: (180, 170, 255)
                }

                pygame.draw.rect(
                    pantalla,
                    colores.get(nivel, (255, 255, 255)),
                    rect,
                    border_radius=4
                )

                continue

            if rect.width > 300:

                for x in range(rect.left, rect.right, 160):

                    ancho = min(160, rect.right - x)

                    imagen_escalada = self.imagen_escalada(
                        imagen,
                        ancho,
                        alto_imagen
                    )

                    pantalla.blit(
                        imagen_escalada,
                        (x, rect.top - (alto_imagen - rect.height))
                    )

            else:

                imagen_escalada = self.imagen_escalada(
                    imagen,
                    rect.width,
                    alto_imagen
                )

                pantalla.blit(
                    imagen_escalada,
                    (
                        rect.left,
                        rect.top - (alto_imagen - rect.height)
                    )
                )