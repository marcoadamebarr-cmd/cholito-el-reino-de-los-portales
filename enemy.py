from pathlib import Path
import math
import pygame


def suavizar_movimiento(actual, objetivo, factor=0.12):
    """Acerca una velocidad a su objetivo sin cambios bruscos."""
    return actual + (objetivo - actual) * factor


class Enemy:

    def __init__(self, x, y):
        self.carpeta_sprites = Path(__file__).resolve().parent / 'assets' / 'enemigo'
        self.animaciones = self.cargar_animaciones()
        self.animacion_actual = 'idle'
        self.indice_frame = 0
        self.contador_animacion = 0
        self.velocidad_animacion = 8
        self.rect = pygame.Rect(x, y, 50, 75)
        self.x = float(x)
        self.y = float(y)
        self.velocidad = 2.8
        self.velocidad_vertical = 0.8
        self.velocidad_x_actual = 0.0
        self.velocidad_y_actual = 0.0
        self.zona_muerta_vertical = 65
        self.mirando_derecha = True
        self.objetivo = None
        self.vida_maxima = 100
        self.vida = self.vida_maxima
        self.muerto = False
        self.retroceso = 0.0
        self.tiempo_danio = 0
        self.duracion_danio = 250

    def cargar_animaciones(self):
        animaciones = {}
        for estado in ['idle', 'run', 'jump', 'fall']:
            carpeta = self.carpeta_sprites / estado
            if not carpeta.is_dir():
                raise FileNotFoundError(f'No se encontró: {carpeta}')
            archivos = sorted(carpeta.glob('*.png'), key=lambda archivo: int(archivo.stem))
            if not archivos:
                raise FileNotFoundError(f'No hay imágenes en: {carpeta}')
            animaciones[estado] = []
            for archivo in archivos:
                imagen = pygame.image.load(str(archivo)).convert_alpha()
                imagen = pygame.transform.smoothscale(imagen, (85, 100))
                animaciones[estado].append(imagen)
        return animaciones

    def actualizar(self, jugador, plataformas):
        if self.muerto:
            return

        diferencia_x = jugador.rect.centerx - self.rect.centerx
        diferencia_y = jugador.rect.centery - self.rect.centery
        objetivo_vx = 0.0
        objetivo_vy = 0.0

        if abs(diferencia_x) > 12:
            objetivo_vx = self.velocidad if diferencia_x > 0 else -self.velocidad
            self.mirando_derecha = diferencia_x > 0

        if abs(diferencia_y) > self.zona_muerta_vertical:
            objetivo_vy = self.velocidad_vertical if diferencia_y > 0 else -self.velocidad_vertical

        self.velocidad_x_actual = suavizar_movimiento(self.velocidad_x_actual, objetivo_vx, 0.14)
        self.velocidad_y_actual = suavizar_movimiento(self.velocidad_y_actual, objetivo_vy, 0.1)
        self.x += self.velocidad_x_actual
        self.y += self.velocidad_y_actual

        if self.retroceso:
            self.x += self.retroceso
            self.retroceso *= 0.85
            if abs(self.retroceso) < 0.2:
                self.retroceso = 0

        self.rect.x = round(self.x)
        self.rect.y = round(self.y)

        if diferencia_y < -self.zona_muerta_vertical:
            nuevo_estado = 'jump'
        elif diferencia_y > self.zona_muerta_vertical:
            nuevo_estado = 'fall'
        elif abs(diferencia_x) > 12:
            nuevo_estado = 'run'
        else:
            nuevo_estado = 'idle'

        if nuevo_estado != self.animacion_actual:
            self.animacion_actual = nuevo_estado
            self.indice_frame = 0
            self.contador_animacion = 0

        self.contador_animacion += 1
        if self.contador_animacion >= self.velocidad_animacion:
            self.contador_animacion = 0
            cuadros = self.animaciones[self.animacion_actual]
            self.indice_frame = (self.indice_frame + 1) % len(cuadros)

    def dibujar(self, pantalla):
        if self.muerto:
            return

        cuadros = self.animaciones[self.animacion_actual]
        imagen = cuadros[self.indice_frame]

        if not self.mirando_derecha:
            imagen = pygame.transform.flip(imagen, True, False)

        posicion = imagen.get_rect(midbottom=self.rect.midbottom)
        pantalla.blit(imagen, posicion)

    def tocar_jugador(self, jugador):
        if self.muerto:
            return False
        return self.rect.colliderect(jugador.rect)

    def recibir_danio(self, cantidad=25, direccion=0):
        if self.muerto:
            return

        self.vida = max(0, self.vida - cantidad)
        self.retroceso = float(direccion * 5)
        self.tiempo_danio = pygame.time.get_ticks()

        if self.vida <= 0:
            self.muerto = True

    def esta_muerto(self):
        return self.muerto


class EnemyGuardian:

    def __init__(self, x, y):
        self.carpeta_sprites = Path(__file__).resolve().parent / 'assets' / 'enemigo_guardian'
        self.animaciones = self.cargar_animaciones()
        self.animacion_actual = 'idle'
        self.indice_frame = 0
        self.contador_animacion = 0
        self.velocidad_animacion = 8
        self.rect = pygame.Rect(x, y, 50, 75)
        self.x = float(x)
        self.y = float(y)
        self.home_x = float(x)
        self.home_y = float(y)
        self.velocidad = 2.2
        self.velocidad_vertical = 1.8
        self.velocidad_x_actual = 0.0
        self.velocidad_y_actual = 0.0
        self.distancia_activacion = 500
        self.limite_horizontal = 300
        self.limite_vertical = 130
        self.mirando_derecha = False
        self.proyectiles = []
        self.velocidad_proyectil = 7
        self.tiempo_entre_disparos = 900
        self.ultimo_disparo = 0
        self.vida_maxima = 250
        self.vida = self.vida_maxima
        self.muerto = False
        self.retroceso = 0.0
        self.tiempo_danio = 0
        self.duracion_danio = 250

    def cargar_animaciones(self):
        animaciones = {}
        for estado in ['idle', 'run', 'jump', 'fall']:
            carpeta = self.carpeta_sprites / estado
            if not carpeta.is_dir():
                raise FileNotFoundError(f'No se encontró: {carpeta}')
            archivos = sorted(carpeta.glob('*.png'), key=lambda archivo: int(archivo.stem))
            if not archivos:
                raise FileNotFoundError(f'No hay imágenes en: {carpeta}')
            animaciones[estado] = []
            for archivo in archivos:
                imagen = pygame.image.load(str(archivo)).convert_alpha()
                imagen = pygame.transform.smoothscale(imagen, (85, 100))
                animaciones[estado].append(imagen)
        return animaciones

    def disparar(self, jugador):
        if self.muerto:
            return

        origen_x = self.rect.centerx
        origen_y = self.rect.centery
        destino_x = jugador.rect.centerx
        destino_y = jugador.rect.centery
        diferencia_x = destino_x - origen_x
        diferencia_y = destino_y - origen_y
        distancia = math.hypot(diferencia_x, diferencia_y)

        if distancia == 0:
            return

        velocidad_x = diferencia_x / distancia * self.velocidad_proyectil
        velocidad_y = diferencia_y / distancia * self.velocidad_proyectil
        proyectil_rect = pygame.Rect(origen_x - 10, origen_y - 10, 20, 20)

        self.proyectiles.append({
            'rect': proyectil_rect,
            'x': float(proyectil_rect.x),
            'y': float(proyectil_rect.y),
            'vx': velocidad_x,
            'vy': velocidad_y,
            'vida': 240
        })

    def actualizar_proyectiles(self):
        for proyectil in self.proyectiles[:]:
            proyectil['x'] += proyectil['vx']
            proyectil['y'] += proyectil['vy']
            proyectil['rect'].x = round(proyectil['x'])
            proyectil['rect'].y = round(proyectil['y'])
            proyectil['vida'] -= 1

            if (
                proyectil['vida'] <= 0
                or proyectil['rect'].right < 0
                or proyectil['rect'].left > 3000
                or proyectil['rect'].bottom < 0
                or proyectil['rect'].top > 640
            ):
                self.proyectiles.remove(proyectil)

    def dibujar_proyectiles(self, pantalla, camara_x):
        for proyectil in self.proyectiles:
            rect = proyectil['rect']
            x = rect.centerx - camara_x
            y = rect.centery
            pygame.draw.circle(pantalla, (100, 35, 180), (x, y), 17)
            pygame.draw.circle(pantalla, (190, 65, 255), (x, y), 12)
            pygame.draw.circle(pantalla, (245, 220, 255), (x, y), 6)

    def quitar_proyectil(self, proyectil):
        if proyectil in self.proyectiles:
            self.proyectiles.remove(proyectil)

    def actualizar(self, jugador, plataformas):
        if self.muerto:
            return

        distancia_x_portal = jugador.rect.centerx - self.home_x
        distancia_y_portal = jugador.rect.centery - self.home_y

        jugador_detectado = (
            abs(distancia_x_portal) <= self.distancia_activacion
            and abs(distancia_y_portal) <= 250
        )

        if jugador_detectado:
            objetivo_x = jugador.rect.centerx - self.rect.width / 2
            objetivo_y = jugador.rect.centery - self.rect.height / 2
        else:
            objetivo_x = self.home_x
            objetivo_y = self.home_y

        diferencia_x = objetivo_x - self.x
        diferencia_y = objetivo_y - self.y
        objetivo_vx = 0.0
        objetivo_vy = 0.0

        if abs(diferencia_x) > 8:
            objetivo_vx = self.velocidad if diferencia_x > 0 else -self.velocidad
            self.mirando_derecha = diferencia_x > 0

        if abs(diferencia_y) > 8:
            objetivo_vy = self.velocidad_vertical if diferencia_y > 0 else -self.velocidad_vertical

        self.velocidad_x_actual = suavizar_movimiento(self.velocidad_x_actual, objetivo_vx, 0.09)
        self.velocidad_y_actual = suavizar_movimiento(self.velocidad_y_actual, objetivo_vy, 0.08)
        self.x += self.velocidad_x_actual
        self.y += self.velocidad_y_actual

        if self.retroceso:
            self.x += self.retroceso
            self.retroceso *= 0.85

            if abs(self.retroceso) < 0.2:
                self.retroceso = 0

        self.x = max(
            self.home_x - self.limite_horizontal,
            min(self.x, self.home_x + self.limite_horizontal)
        )
        self.y = max(
            self.home_y - self.limite_vertical,
            min(self.y, self.home_y + self.limite_vertical)
        )

        self.rect.x = round(self.x)
        self.rect.y = round(self.y)
        tiempo_actual = pygame.time.get_ticks()

        if jugador_detectado:
            if tiempo_actual - self.ultimo_disparo >= self.tiempo_entre_disparos:
                self.disparar(jugador)
                self.ultimo_disparo = tiempo_actual

        self.actualizar_proyectiles()

        if diferencia_y < -15:
            nuevo_estado = 'jump'
        elif diferencia_y > 15:
            nuevo_estado = 'fall'
        elif abs(diferencia_x) > 8:
            nuevo_estado = 'run'
        else:
            nuevo_estado = 'idle'

        if nuevo_estado != self.animacion_actual:
            self.animacion_actual = nuevo_estado
            self.indice_frame = 0
            self.contador_animacion = 0

        self.contador_animacion += 1
        if self.contador_animacion >= self.velocidad_animacion:
            self.contador_animacion = 0
            cuadros = self.animaciones[self.animacion_actual]
            self.indice_frame = (self.indice_frame + 1) % len(cuadros)

    def dibujar(self, pantalla):
        if self.muerto:
            return

        cuadros = self.animaciones[self.animacion_actual]
        imagen = cuadros[self.indice_frame]

        if self.mirando_derecha:
            imagen = pygame.transform.flip(imagen, True, False)

        posicion = imagen.get_rect(midbottom=self.rect.midbottom)
        pantalla.blit(imagen, posicion)

    def tocar_jugador(self, jugador):
        if self.muerto:
            return False
        return self.rect.colliderect(jugador.rect)

    def recibir_danio(self, cantidad=25, direccion=0):
        if self.muerto:
            return

        self.vida = max(0, self.vida - cantidad)
        self.retroceso = float(direccion * 5)
        self.tiempo_danio = pygame.time.get_ticks()

        if self.vida <= 0:
            self.muerto = True
            self.proyectiles.clear()

    def esta_muerto(self):
        return self.muerto


class GuardianBosque:
    ANCHO_LIENZO = 140
    ALTO_LIENZO = 140

    def __init__(self, x, y):
        self.carpeta_sprites = Path(__file__).resolve().parent / 'assets' / 'fantasma_bosque'
        self.animaciones = self.cargar_animaciones()
        self.animacion_actual = 'idle'
        self.indice_frame = 0
        self.contador_animacion = 0
        self.velocidad_animacion = 8
        self.rect = pygame.Rect(x, y, 85, 100)
        self.x = float(x)
        self.y = float(y)
        self.posicion_base_y = float(y)
        self.posicion_base_x = float(x)
        self.limite_horizontal = 260
        self.velocidad = 2.8
        self.velocidad_vertical = 1.2
        self.velocidad_persecucion = 5.2
        self.factor_persecucion = 0.06
        self.velocidad_vertical_persecucion = 2.8
        self.factor_vertical_persecucion = 0.065
        self.velocidad_x_actual = 0.0
        self.velocidad_y_actual = 0.0
        self.amplitud_flotacion = 4
        self.fase_flotacion = 0.0
        self.distancia_activacion = 1600
        self.distancia_segura = 185
        self.limite_vertical = 100
        self.mirando_derecha = True
        self.vida_maxima = 150
        self.vida = self.vida_maxima
        self.muerto = False
        self.retroceso = 0.0
        self.tiempo_muerte = 0
        self.duracion_muerte = 700
        self.tiempo_danio = 0
        self.duracion_danio = 280
        self.proyectiles = []
        self.velocidad_proyectil = 6.2
        self.tiempo_entre_disparos = 1900
        self.ultimo_disparo = 0
        self.atacando = False
        self.inicio_ataque = 0
        self.duracion_ataque = 720
        self.proyectil_lanzado_en_ataque = False
        self.distancia_ataque = 520

    def cargar_animaciones(self):
        animaciones = {}
        estados = ('idle', 'fly', 'attack', 'damage', 'death')

        for estado in estados:
            carpeta = self.carpeta_sprites / estado
            archivos = []

            if carpeta.is_dir():
                archivos = sorted(
                    carpeta.glob('*.png'),
                    key=lambda archivo: int(archivo.stem.split('_')[-1])
                    if archivo.stem.split('_')[-1].isdigit()
                    else archivo.stem
                )

            cuadros = []

            for archivo in archivos:
                imagen = pygame.image.load(str(archivo)).convert_alpha()
                imagen = self.preparar_sprite(imagen)
                cuadros.append(imagen)

            if cuadros:
                animaciones[estado] = cuadros

        if 'idle' not in animaciones:
            raise FileNotFoundError('Falta assets/fantasma_bosque/idle con imágenes PNG.')

        animaciones.setdefault('fly', animaciones['idle'])
        animaciones.setdefault('attack', animaciones['idle'])
        animaciones.setdefault('damage', animaciones['idle'])
        animaciones.setdefault('death', animaciones['idle'])

        self.animaciones_proyectil = self._cargar_efectos('projectile')
        self.animaciones_impacto = self._cargar_efectos('impact')

        return animaciones

    def _cargar_efectos(self, nombre):
        carpeta = self.carpeta_sprites / nombre
        cuadros = []

        if carpeta.is_dir():
            archivos = sorted(
                carpeta.glob('*.png'),
                key=lambda archivo: int(archivo.stem.split('_')[-1])
                if archivo.stem.split('_')[-1].isdigit()
                else archivo.stem
            )

            for archivo in archivos:
                imagen = pygame.image.load(str(archivo)).convert_alpha()
                limites = imagen.get_bounding_rect(min_alpha=1)

                if limites.width and limites.height:
                    imagen = imagen.subsurface(limites).copy()

                factor = 64 / max(imagen.get_width(), imagen.get_height(), 1)
                tam = (
                    max(1, int(imagen.get_width() * factor)),
                    max(1, int(imagen.get_height() * factor))
                )
                cuadros.append(pygame.transform.smoothscale(imagen, tam))

        return cuadros

    def preparar_sprite(self, imagen):
        limites = imagen.get_bounding_rect(min_alpha=1)
        lienzo = pygame.Surface((self.ANCHO_LIENZO, self.ALTO_LIENZO), pygame.SRCALPHA)

        if limites.width == 0 or limites.height == 0:
            return lienzo

        figura = imagen.subsurface(limites).copy()
        escala = min(125 / figura.get_width(), 125 / figura.get_height())
        nuevo_tamano = (
            max(1, int(figura.get_width() * escala)),
            max(1, int(figura.get_height() * escala))
        )
        figura = pygame.transform.smoothscale(figura, nuevo_tamano)

        lienzo.blit(
            figura,
            (
                (self.ANCHO_LIENZO - nuevo_tamano[0]) // 2,
                self.ALTO_LIENZO - nuevo_tamano[1] - 5
            )
        )

        return lienzo

    def cambiar_animacion(self, estado):
        if estado not in self.animaciones:
            estado = 'idle'

        if estado != self.animacion_actual:
            self.animacion_actual = estado
            self.indice_frame = 0
            self.contador_animacion = 0

    def actualizar_frames(self):
        cuadros = self.animaciones[self.animacion_actual]

        if not cuadros:
            return

        self.contador_animacion += 1

        if self.contador_animacion >= self.velocidad_animacion:
            self.contador_animacion = 0

            if self.animacion_actual == 'death':
                self.indice_frame = min(self.indice_frame + 1, len(cuadros) - 1)
            else:
                self.indice_frame = (self.indice_frame + 1) % len(cuadros)

    def disparar(self, jugador):
        if self.muerto:
            return

        origen_x = self.rect.centerx + (42 if self.mirando_derecha else -42)
        origen_y = self.rect.centery - 3
        dx = jugador.rect.centerx - origen_x
        dy = jugador.rect.centery - origen_y
        distancia = math.hypot(dx, dy)

        if distancia <= 0:
            return

        vx = dx / distancia * self.velocidad_proyectil
        vy = dy / distancia * self.velocidad_proyectil
        rect = pygame.Rect(origen_x - 13, origen_y - 13, 26, 26)

        self.proyectiles.append({
            'x': float(rect.x),
            'y': float(rect.y),
            'vx': vx,
            'vy': vy,
            'rect': rect,
            'vida': 210,
            'frame': 0,
            'contador': 0
        })

    def actualizar_proyectiles(self):
        for proyectil in self.proyectiles[:]:
            proyectil['x'] += proyectil['vx']
            proyectil['y'] += proyectil['vy']
            proyectil['rect'].topleft = (
                round(proyectil['x']),
                round(proyectil['y'])
            )
            proyectil['vida'] -= 1
            proyectil['contador'] += 1

            if proyectil['contador'] >= 5:
                proyectil['contador'] = 0

                if self.animaciones_proyectil:
                    proyectil['frame'] = (
                        proyectil['frame'] + 1
                    ) % len(self.animaciones_proyectil)

            if (
                proyectil['vida'] <= 0
                or proyectil['rect'].right < 0
                or proyectil['rect'].left > 5000
                or proyectil['rect'].bottom < -100
                or proyectil['rect'].top > 1000
            ):
                self.proyectiles.remove(proyectil)

    def dibujar_proyectiles(self, pantalla, camara_x):
        for proyectil in self.proyectiles:
            x = proyectil['rect'].centerx - camara_x
            y = proyectil['rect'].centery

            if self.animaciones_proyectil:
                imagen = self.animaciones_proyectil[proyectil['frame']]

                if proyectil['vx'] < 0:
                    imagen = pygame.transform.flip(imagen, True, False)

                pantalla.blit(imagen, imagen.get_rect(center=(x, y)))
            else:
                pygame.draw.circle(pantalla, (35, 220, 55), (x, y), 18)
                pygame.draw.circle(pantalla, (170, 255, 110), (x, y), 10)
                pygame.draw.circle(pantalla, (245, 255, 220), (x, y), 4)

    def quitar_proyectil(self, proyectil):
        if proyectil in self.proyectiles:
            self.proyectiles.remove(proyectil)

    def actualizar(self, jugador, plataformas):
        if self.muerto:
            self.atacando = False
            self.proyectiles.clear()
            self.cambiar_animacion('death')
            self.actualizar_frames()
            return

        ahora = pygame.time.get_ticks()
        dx = jugador.rect.centerx - self.rect.centerx
        dy = jugador.rect.centery - self.rect.centery
        distancia = math.hypot(dx, dy)
        detectado = distancia <= self.distancia_activacion

        if abs(dx) > 12:
            self.mirando_derecha = dx > 0

        if detectado and (not self.atacando) and (ahora - self.tiempo_danio > self.duracion_danio):
            limite_x = self.velocidad_persecucion
            objetivo_vx = (
                max(-limite_x, min(limite_x, dx * self.factor_persecucion))
                if abs(dx) > 18 else 0.0
            )

            objetivo_y = jugador.rect.centery - self.rect.height / 2 - 35
            diferencia_y = objetivo_y - self.y
            limite_y = self.velocidad_vertical_persecucion

            objetivo_vy = (
                max(-limite_y, min(limite_y, diferencia_y * self.factor_vertical_persecucion))
                if abs(diferencia_y) > 8 else 0.0
            )

            self.velocidad_x_actual = suavizar_movimiento(self.velocidad_x_actual, objetivo_vx, 0.16)
            self.velocidad_y_actual = suavizar_movimiento(self.velocidad_y_actual, objetivo_vy, 0.14)
            self.x += self.velocidad_x_actual
            self.y += self.velocidad_y_actual

        if not detectado or self.atacando:
            self.velocidad_x_actual = suavizar_movimiento(self.velocidad_x_actual, 0.0, 0.1)
            self.velocidad_y_actual = suavizar_movimiento(self.velocidad_y_actual, 0.0, 0.1)

        if self.retroceso:
            self.x += self.retroceso
            self.retroceso *= 0.82

            if abs(self.retroceso) < 0.25:
                self.retroceso = 0

        limite_izquierdo = self.posicion_base_x - self.limite_horizontal
        limite_derecho = self.posicion_base_x + self.limite_horizontal
        self.x = max(limite_izquierdo, min(self.x, limite_derecho))

        self.fase_flotacion += 0.035
        flotacion = math.sin(self.fase_flotacion) * self.amplitud_flotacion
        self.rect.x = round(self.x)
        self.rect.y = round(self.y + flotacion)
        self.rect.y = max(-40, min(self.rect.y, 560))
        self.y = float(self.rect.y - flotacion)

        if self.atacando:
            if ahora - self.inicio_ataque >= self.duracion_ataque:
                self.atacando = False
                self.ultimo_disparo = ahora
                self.cambiar_animacion('fly' if detectado else 'idle')

            elif not self.proyectil_lanzado_en_ataque and ahora - self.inicio_ataque >= 390:
                self.disparar(jugador)
                self.proyectil_lanzado_en_ataque = True
                self.cambiar_animacion('attack')

        elif (
            detectado
            and distancia <= self.distancia_ataque
            and ahora - self.ultimo_disparo >= self.tiempo_entre_disparos
            and ahora - self.tiempo_danio > self.duracion_danio
        ):
            self.atacando = True
            self.inicio_ataque = ahora
            self.proyectil_lanzado_en_ataque = False
            self.cambiar_animacion('attack')

        elif ahora - self.tiempo_danio <= self.duracion_danio:
            self.cambiar_animacion('damage')

        elif detectado:
            self.cambiar_animacion('fly')

        else:
            self.cambiar_animacion('idle')

        self.actualizar_proyectiles()
        self.actualizar_frames()

    def recibir_danio(self, cantidad, direccion=0):
        if self.muerto:
            return

        self.vida = max(0, self.vida - cantidad)
        self.retroceso = float(direccion * 5)
        self.tiempo_danio = pygame.time.get_ticks()
        self.atacando = False

        if self.vida <= 0:
            self.muerto = True
            self.tiempo_muerte = pygame.time.get_ticks()
            self.atacando = False
            self.proyectil_lanzado_en_ataque = False
            self.proyectiles.clear()
            self.cambiar_animacion('death')

    def tocar_jugador(self, jugador):
        if self.muerto:
            return False
        return self.rect.colliderect(jugador.rect)

    def dibujar(self, pantalla, camara_x=0):
        cuadros = self.animaciones.get(self.animacion_actual, [])

        if not cuadros:
            return

        indice = min(self.indice_frame, len(cuadros) - 1)
        imagen = cuadros[indice]

        if not self.mirando_derecha:
            imagen = pygame.transform.flip(imagen, True, False)

        posicion = imagen.get_rect(
            center=(self.rect.centerx - camara_x, self.rect.centery)
        )
        pantalla.blit(imagen, posicion)

    def esta_muerto(self):
        return self.muerto


class MurcielagoFantasma:
    ANCHO_LIENZO = 90
    ALTO_LIENZO = 90

    def __init__(self, x, y):
        self.carpeta_sprites = Path(__file__).resolve().parent / 'assets' / 'enemigo_murcielago'
        self.animaciones = self.cargar_animaciones()
        self.animacion_actual = 'idle'
        self.indice_frame = 0
        self.contador_animacion = 0
        self.velocidad_animacion = 7
        self.rect = pygame.Rect(x, y, 48, 40)
        self.x = float(x)
        self.y = float(y)
        self.posicion_inicial_x = float(x)
        self.posicion_inicial_y = float(y)
        self.velocidad_patrulla = 1.8
        self.velocidad_persecucion = 2.7
        self.velocidad_vertical = 0.9
        self.velocidad_x_actual = 0.0
        self.velocidad_y_actual = 0.0
        self.limite_vertical = 45
        self.rango_patrulla = 190
        self.distancia_activacion = 460
        self.distancia_ataque = 115
        self.direccion = 1
        self.mirando_derecha = True
        self.fase_flotacion = 0.0
        self.amplitud_flotacion = 5
        self.velocidad_flotacion = 0.055
        self.atacando = False
        self.inicio_ataque = 0
        self.duracion_ataque = 520
        self.tiempo_entre_ataques = 1450
        self.ultimo_ataque = 0
        self.velocidad_embestida = 5.0
        self.direccion_ataque_x = 0
        self.direccion_ataque_y = 0
        self.vida_maxima = 3
        self.vida = self.vida_maxima
        self.muerto = False
        self.tiempo_muerte = 0
        self.duracion_muerte = 650
        self.tiempo_danio = 0
        self.duracion_danio = 250
        self.retroceso_x = 0.0
        self.retroceso_y = 0.0

    def cargar_animaciones(self):
        animaciones = {}
        estados = ('idle', 'fly', 'attack', 'damage', 'death')

        for estado in estados:
            carpeta = self.carpeta_sprites / estado

            if not carpeta.is_dir():
                raise FileNotFoundError(f'No se encontro la carpeta: {carpeta}')

            archivos = sorted(
                carpeta.glob('*.png'),
                key=lambda archivo: int(archivo.stem.split('_')[-1])
                if archivo.stem.split('_')[-1].isdigit()
                else archivo.stem
            )

            if not archivos:
                raise FileNotFoundError(f'No hay imagenes PNG en: {carpeta}')

            animaciones[estado] = []

            for archivo in archivos:
                imagen = pygame.image.load(str(archivo)).convert_alpha()
                limites = imagen.get_bounding_rect(min_alpha=1)

                if limites.width == 0 or limites.height == 0:
                    continue

                figura = imagen.subsurface(limites).copy()
                escala = min(75 / figura.get_width(), 75 / figura.get_height())
                nuevo_tamano = (
                    max(1, int(figura.get_width() * escala)),
                    max(1, int(figura.get_height() * escala))
                )
                figura = pygame.transform.smoothscale(figura, nuevo_tamano)

                lienzo = pygame.Surface(
                    (self.ANCHO_LIENZO, self.ALTO_LIENZO),
                    pygame.SRCALPHA
                )

                lienzo.blit(
                    figura,
                    (
                        (self.ANCHO_LIENZO - figura.get_width()) // 2,
                        (self.ALTO_LIENZO - figura.get_height()) // 2
                    )
                )

                animaciones[estado].append(lienzo)

            if not animaciones[estado]:
                raise ValueError(f'No se pudieron cargar sprites: {carpeta}')

        return animaciones

    def cambiar_animacion(self, estado):
        if estado not in self.animaciones:
            estado = 'idle'

        if estado != self.animacion_actual:
            self.animacion_actual = estado
            self.indice_frame = 0
            self.contador_animacion = 0

    def actualizar_frames(self):
        cuadros = self.animaciones[self.animacion_actual]

        if not cuadros:
            return

        self.contador_animacion += 1

        if self.contador_animacion >= self.velocidad_animacion:
            self.contador_animacion = 0

            if self.animacion_actual == 'death':
                self.indice_frame = min(self.indice_frame + 1, len(cuadros) - 1)
            else:
                self.indice_frame = (self.indice_frame + 1) % len(cuadros)

    def iniciar_ataque(self, jugador):
        dx = jugador.rect.centerx - self.rect.centerx
        dy = jugador.rect.centery - self.rect.centery
        distancia = math.hypot(dx, dy)

        if distancia == 0:
            distancia = 1

        self.direccion_ataque_x = dx / distancia
        self.direccion_ataque_y = dy / distancia
        self.mirando_derecha = dx >= 0
        self.atacando = True
        self.inicio_ataque = pygame.time.get_ticks()
        self.ultimo_ataque = self.inicio_ataque
        self.cambiar_animacion('attack')

    def actualizar(self, jugador, plataformas=None):
        if self.muerto:
            self.cambiar_animacion('death')
            self.actualizar_frames()
            return

        ahora = pygame.time.get_ticks()
        dx = jugador.rect.centerx - self.rect.centerx
        dy = jugador.rect.centery - self.rect.centery
        distancia = math.hypot(dx, dy)
        detectado = distancia <= self.distancia_activacion

        if abs(dx) > 5:
            self.mirando_derecha = dx > 0

        if self.atacando:
            tiempo_ataque = ahora - self.inicio_ataque

            if tiempo_ataque <= self.duracion_ataque:
                velocidad_objetivo_x = self.direccion_ataque_x * self.velocidad_embestida
                velocidad_objetivo_y = self.direccion_ataque_y * self.velocidad_embestida

                self.velocidad_x_actual = suavizar_movimiento(
                    self.velocidad_x_actual,
                    velocidad_objetivo_x,
                    0.22
                )

                self.velocidad_y_actual = suavizar_movimiento(
                    self.velocidad_y_actual,
                    velocidad_objetivo_y,
                    0.22
                )

                self.x += self.velocidad_x_actual
                self.y += self.velocidad_y_actual
                self.cambiar_animacion('attack')

            else:
                self.atacando = False
                self.velocidad_x_actual *= 0.55
                self.velocidad_y_actual *= 0.55
                self.cambiar_animacion('fly')

        elif detectado:
            objetivo_vx = (
                self.velocidad_persecucion
                if dx > 18
                else -self.velocidad_persecucion
                if dx < -18
                else 0.0
            )

            objetivo_vy = (
                max(-self.velocidad_vertical, min(self.velocidad_vertical, dy * 0.035))
                if abs(dy) > 28
                else 0.0
            )

            self.velocidad_x_actual = suavizar_movimiento(
                self.velocidad_x_actual,
                objetivo_vx,
                0.12
            )

            self.velocidad_y_actual = suavizar_movimiento(
                self.velocidad_y_actual,
                objetivo_vy,
                0.1
            )

            self.x += self.velocidad_x_actual
            self.y += self.velocidad_y_actual

            if distancia <= self.distancia_ataque and ahora - self.ultimo_ataque >= self.tiempo_entre_ataques:
                self.iniciar_ataque(jugador)

            elif ahora - self.tiempo_danio <= self.duracion_danio:
                self.cambiar_animacion('damage')

            else:
                self.cambiar_animacion('fly')

        else:
            limite_izquierdo = self.posicion_inicial_x - self.rango_patrulla
            limite_derecho = self.posicion_inicial_x + self.rango_patrulla
            velocidad_patrulla_objetivo = self.velocidad_patrulla * self.direccion

            self.velocidad_x_actual = suavizar_movimiento(
                self.velocidad_x_actual,
                velocidad_patrulla_objetivo,
                0.08
            )

            self.velocidad_y_actual = suavizar_movimiento(
                self.velocidad_y_actual,
                0.0,
                0.08
            )

            self.x += self.velocidad_x_actual

            if self.x <= limite_izquierdo:
                self.x = limite_izquierdo
                self.direccion = 1
                self.velocidad_x_actual = abs(self.velocidad_x_actual) * 0.35

            elif self.x >= limite_derecho:
                self.x = limite_derecho
                self.direccion = -1
                self.velocidad_x_actual = -abs(self.velocidad_x_actual) * 0.35

            self.mirando_derecha = self.direccion > 0
            self.cambiar_animacion('fly')
            self.fase_flotacion += self.velocidad_flotacion
            altura = math.sin(self.fase_flotacion) * self.amplitud_flotacion
            self.y = self.posicion_inicial_y + altura

        if self.retroceso_x or self.retroceso_y:
            self.x += self.retroceso_x
            self.y += self.retroceso_y
            self.retroceso_x *= 0.82
            self.retroceso_y *= 0.82

            if abs(self.retroceso_x) < 0.15:
                self.retroceso_x = 0

            if abs(self.retroceso_y) < 0.15:
                self.retroceso_y = 0

        limite_superior = self.posicion_inicial_y - self.limite_vertical
        limite_inferior = self.posicion_inicial_y + self.limite_vertical
        self.y = max(limite_superior, min(self.y, limite_inferior))
        self.rect.center = (
            round(self.x + self.rect.width / 2),
            round(self.y + self.rect.height / 2)
        )

        self.actualizar_frames()

    def dibujar(self, pantalla, camara_x=0):
        cuadros = self.animaciones.get(self.animacion_actual, [])

        if not cuadros:
            return

        indice = min(self.indice_frame, len(cuadros) - 1)
        imagen = cuadros[indice]

        if not self.mirando_derecha:
            imagen = pygame.transform.flip(imagen, True, False)

        posicion = imagen.get_rect(
            center=(self.rect.centerx - camara_x, self.rect.centery)
        )
        pantalla.blit(imagen, posicion)

    def tocar_jugador(self, jugador):
        if self.muerto:
            return False
        return self.rect.colliderect(jugador.rect)

    def recibir_danio(self, cantidad=1, direccion=0):
        if self.muerto:
            return

        self.vida = max(0, self.vida - cantidad)
        self.tiempo_danio = pygame.time.get_ticks()
        self.atacando = False
        self.retroceso_x = float(direccion * 4)
        self.retroceso_y = -1.5

        if self.vida <= 0:
            self.muerto = True
            self.tiempo_muerte = pygame.time.get_ticks()
            self.cambiar_animacion('death')

    def esta_muerto(self):
        return self.muerto


class Zarvak:
    """
    Jefe final. Carga los PNG desde:
    assets/zarvak/IDLE, RUN, JUMP, FALL, ATTACK, DAMAGE y DEATH.

    Mantiene la misma interfaz que GuardianBosque para que main.py
    pueda actualizarlo, dibujarlo, dañarlo y consultar su estado.
    """

    ANCHO_LIENZO = 320
    ALTO_LIENZO = 320

    def __init__(self, x, y):
        self.carpeta_sprites = Path(__file__).resolve().parent / 'assets' / 'zarvak'
        self.animaciones = self.cargar_animaciones()
        self.animacion_actual = 'idle'
        self.indice_frame = 0
        self.contador_animacion = 0
        self.velocidad_animacion = 7
        self.rect = pygame.Rect(x, y, 125, 165)

        # Zarvak comienza y permanece en una zona fija de la mitad derecha.
        self.x_inicial = max(1500.0, min(float(x), 3000.0 - self.rect.width))
        self.x = self.x_inicial
        self.y = float(y)
        self.rect.x = round(self.x)
        self.rect.y = round(self.y)

        self.vida_maxima = 190
        self.vida = self.vida_maxima
        self.muerto = False

        # Velocidades ajustadas para que el jugador pueda escapar.
        self.velocidad = 3.2
        self.velocidad_carga = 4.2
        self.velocidad_vertical = 2.8
        self.velocidad_y_actual = 0.0
        self.altura_vuelo = 65

        self.limite_vertical = 220
        self.fase_flotacion = 0.0
        self.velocidad_flotacion = 0.045
        self.y_inicial = float(y)
        self.mirando_derecha = False
        self.distancia_activacion = 1600
        self.distancia_ataque = 560

        # Limita su patrulla a una zona de la derecha, sin recorrer todo el mapa.
        # Puede retroceder un poco, pero nunca abandonar esta zona.
        self.limite_izquierdo = max(1500, self.x_inicial - 350)
        self.limite_derecho = min(3000 - self.rect.width, self.x_inicial + 180)
        self.umbral_giro = 110

        self.proyectiles = []
        self.velocidad_proyectil = 7.0
        self.tiempo_entre_disparos = 1800
        self.ultimo_disparo = 0
        self.atacando = False
        self.inicio_ataque = 0
        self.duracion_ataque = 650
        self.proyectil_lanzado = False
        self.cargando = False
        self.inicio_carga = 0
        self.duracion_carga = 500
        self.direccion_carga = 0
        self.retroceso = 0.0
        self.tiempo_danio = 0
        self.duracion_danio = 300
        self.tiempo_muerte = 0

    def cargar_animaciones(self):
        animaciones = {}

        estados = {
            'idle': 'IDLE',
            'run': 'RUN',
            'jump': 'JUMP',
            'fall': 'FALL',
            'attack': 'ATTACK',
            'damage': 'DAMAGE',
            'death': 'DEATH'
        }

        for estado, carpeta_nombre in estados.items():
            carpeta = self.carpeta_sprites / carpeta_nombre

            if not carpeta.is_dir():
                carpeta = self.carpeta_sprites / estado

            if not carpeta.is_dir():
                raise FileNotFoundError(
                    f'No se encontró la carpeta de Zarvak: {carpeta}'
                )

            archivos = sorted(
                carpeta.glob('*.png'),
                key=lambda archivo: int(archivo.stem.split('_')[-1])
                if archivo.stem.split('_')[-1].isdigit()
                else archivo.stem
            )

            if not archivos:
                raise FileNotFoundError(f'No hay imágenes PNG en: {carpeta}')

            cuadros = []

            for archivo in archivos:
                imagen = pygame.image.load(str(archivo)).convert_alpha()
                limites = imagen.get_bounding_rect(min_alpha=1)

                if limites.width == 0 or limites.height == 0:
                    continue

                figura = imagen.subsurface(limites).copy()
                escala = min(
                    292 / figura.get_width(),
                    292 / figura.get_height()
                )

                nuevo_tamano = (
                    max(1, int(figura.get_width() * escala)),
                    max(1, int(figura.get_height() * escala))
                )

                figura = pygame.transform.smoothscale(figura, nuevo_tamano)
                lienzo = pygame.Surface(
                    (self.ANCHO_LIENZO, self.ALTO_LIENZO),
                    pygame.SRCALPHA
                )

                lienzo.blit(
                    figura,
                    (
                        (self.ANCHO_LIENZO - figura.get_width()) // 2,
                        self.ALTO_LIENZO - figura.get_height() - 5
                    )
                )

                cuadros.append(lienzo)

            if not cuadros:
                raise ValueError(
                    f'No se pudieron cargar los sprites de Zarvak: {carpeta}'
                )

            animaciones[estado] = cuadros

        return animaciones

    def cambiar_animacion(self, estado):
        if estado not in self.animaciones:
            estado = 'idle'

        if estado != self.animacion_actual:
            self.animacion_actual = estado
            self.indice_frame = 0
            self.contador_animacion = 0

    def actualizar_frames(self):
        cuadros = self.animaciones[self.animacion_actual]

        if not cuadros:
            return

        self.contador_animacion += 1

        if self.contador_animacion >= self.velocidad_animacion:
            self.contador_animacion = 0

            if self.animacion_actual == 'death':
                self.indice_frame = min(self.indice_frame + 1, len(cuadros) - 1)
            else:
                self.indice_frame = (self.indice_frame + 1) % len(cuadros)

    def disparar(self, jugador):
        if self.muerto:
            return

        origen_x = self.rect.centerx + (55 if self.mirando_derecha else -55)
        origen_y = self.rect.centery - 25
        dx = jugador.rect.centerx - origen_x
        dy = jugador.rect.centery - origen_y
        distancia = math.hypot(dx, dy)

        if distancia <= 0:
            return

        vx = dx / distancia * self.velocidad_proyectil
        vy = dy / distancia * self.velocidad_proyectil
        rect = pygame.Rect(origen_x - 15, origen_y - 15, 30, 30)

        self.proyectiles.append({
            'x': float(rect.x),
            'y': float(rect.y),
            'vx': vx,
            'vy': vy,
            'rect': rect,
            'vida': 220
        })

    def actualizar_proyectiles(self):
        for proyectil in self.proyectiles[:]:
            proyectil['x'] += proyectil['vx']
            proyectil['y'] += proyectil['vy']
            proyectil['rect'].topleft = (
                round(proyectil['x']),
                round(proyectil['y'])
            )
            proyectil['vida'] -= 1

            if (
                proyectil['vida'] <= 0
                or proyectil['rect'].right < 0
                or proyectil['rect'].left > 3000
                or proyectil['rect'].bottom < -100
                or proyectil['rect'].top > 800
            ):
                self.proyectiles.remove(proyectil)

    def dibujar_proyectiles(self, pantalla, camara_x):
        for proyectil in self.proyectiles:
            x = proyectil['rect'].centerx - camara_x
            y = proyectil['rect'].centery

            pygame.draw.circle(pantalla, (95, 15, 150), (x, y), 22)
            pygame.draw.circle(pantalla, (180, 45, 255), (x, y), 15)
            pygame.draw.circle(pantalla, (245, 205, 255), (x, y), 7)

    def quitar_proyectil(self, proyectil):
        if proyectil in self.proyectiles:
            self.proyectiles.remove(proyectil)

    def actualizar(self, jugador, plataformas):
        if self.muerto:
            self.cambiar_animacion('death')
            self.actualizar_frames()
            self.proyectiles.clear()
            return

        ahora = pygame.time.get_ticks()
        dx = jugador.rect.centerx - self.rect.centerx
        dy = jugador.rect.centery - self.rect.centery
        distancia = math.hypot(dx, dy)

        # Usa un umbral amplio para evitar que Zarvak cambie de orientación
        # por pequeñas variaciones cuando Cholito pasa cerca de él.
        if self.mirando_derecha:
            if dx < -self.umbral_giro:
                self.mirando_derecha = False
        else:
            if dx > self.umbral_giro:
                self.mirando_derecha = True

        if self.cargando:
            if ahora - self.inicio_carga < self.duracion_carga:
                self.x += self.direccion_carga * self.velocidad_carga

                # La embestida tampoco puede salir de la mitad derecha.
                self.x = max(
                    self.limite_izquierdo,
                    min(self.x, self.limite_derecho)
                )

                self.cambiar_animacion('run')
            else:
                self.cargando = False
                self.x = max(
                    self.limite_izquierdo,
                    min(self.x, self.limite_derecho)
                )

        elif self.atacando:
            if ahora - self.inicio_ataque >= self.duracion_ataque:
                self.atacando = False
                self.ultimo_disparo = ahora

            elif (
                not self.proyectil_lanzado
                and ahora - self.inicio_ataque >= 260
            ):
                self.disparar(jugador)
                self.proyectil_lanzado = True

        elif distancia <= self.distancia_activacion:
            # Persigue al jugador, pero deja espacio para escapar.
            if abs(dx) > 110:
                velocidad_x = self.velocidad if dx > 0 else -self.velocidad
                self.x += velocidad_x
                self.cambiar_animacion('run')
            else:
                self.cambiar_animacion('idle')

            if (
                distancia <= self.distancia_ataque
                and ahora - self.ultimo_disparo >= self.tiempo_entre_disparos
            ):
                if abs(dx) > 180:
                    self.atacando = True
                    self.inicio_ataque = ahora
                    self.proyectil_lanzado = False
                    self.cambiar_animacion('attack')
                else:
                    self.cargando = True
                    self.inicio_carga = ahora
                    self.direccion_carga = 1 if dx > 0 else -1
                    self.ultimo_disparo = ahora
                    self.cambiar_animacion('run')

        else:
            self.cambiar_animacion('idle')

        if self.retroceso:
            self.x += self.retroceso
            self.retroceso *= 0.82

            if abs(self.retroceso) < 0.2:
                self.retroceso = 0

        # Límite horizontal: de la mitad del escenario hasta el extremo derecho.
        self.x = max(
            self.limite_izquierdo,
            min(self.x, self.limite_derecho)
        )

        self.fase_flotacion += self.velocidad_flotacion

        if distancia <= self.distancia_activacion:
            # Mantiene una separación sobre el jugador y lo sigue al saltar o caer.
            objetivo_y = (
                jugador.rect.centery
                - self.rect.height / 2
                - self.altura_vuelo
            )

            diferencia_y = objetivo_y - self.y

            velocidad_objetivo_y = max(
                -self.velocidad_vertical,
                min(self.velocidad_vertical, diferencia_y * 0.12)
            )

        else:
            objetivo_y = self.y_inicial + math.sin(self.fase_flotacion) * 35
            diferencia_y = objetivo_y - self.y

            velocidad_objetivo_y = max(
                -2.0,
                min(2.0, diferencia_y * 0.06)
            )

        self.velocidad_y_actual = suavizar_movimiento(
            self.velocidad_y_actual,
            velocidad_objetivo_y,
            0.22 if distancia <= self.distancia_activacion else 0.12
        )

        self.y += self.velocidad_y_actual

        limite_superior = 20
        limite_inferior = 640 - self.rect.height
        self.y = max(
            limite_superior,
            min(self.y, limite_inferior)
        )

        self.rect.x = round(self.x)
        self.rect.y = round(self.y)

        if ahora - self.tiempo_danio <= self.duracion_danio:
            self.cambiar_animacion('damage')

        elif self.atacando:
            self.cambiar_animacion('attack')

        elif self.cargando:
            self.cambiar_animacion('run')

        elif self.velocidad_y_actual < -0.25:
            self.cambiar_animacion('jump')

        elif self.velocidad_y_actual > 0.25:
            self.cambiar_animacion('fall')

        elif distancia <= self.distancia_activacion and abs(dx) > 100:
            self.cambiar_animacion('run')

        else:
            self.cambiar_animacion('idle')

        self.actualizar_proyectiles()
        self.actualizar_frames()

    def recibir_danio(self, cantidad=25, direccion=0):
        if self.muerto:
            return

        self.vida = max(0, self.vida - cantidad)
        self.tiempo_danio = pygame.time.get_ticks()
        self.retroceso = float(direccion * 5)

        if self.vida <= 0:
            self.muerto = True
            self.tiempo_muerte = pygame.time.get_ticks()
            self.atacando = False
            self.cargando = False
            self.proyectiles.clear()
            self.cambiar_animacion('death')

    def tocar_jugador(self, jugador):
        if self.muerto:
            return False
        return self.rect.colliderect(jugador.rect)

    def dibujar(self, pantalla):
        cuadros = self.animaciones[self.animacion_actual]

        if not cuadros:
            return

        imagen = cuadros[min(self.indice_frame, len(cuadros) - 1)]

        if not self.mirando_derecha:
            imagen = pygame.transform.flip(imagen, True, False)

        posicion = imagen.get_rect(midbottom=self.rect.midbottom)
        pantalla.blit(imagen, posicion)

    def esta_muerto(self):
        return self.muerto