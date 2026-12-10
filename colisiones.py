
def mover_con_colisiones(jugador, plataformas):

    # ==========================================
    # MOVIMIENTO HORIZONTAL
    # ==========================================

    jugador.x += jugador.velocidad_x
    jugador.rect.x = round(jugador.x)

    for plataforma in plataformas:

        if jugador.rect.colliderect(plataforma):

            if jugador.velocidad_x > 0:
                jugador.rect.right = plataforma.left

            elif jugador.velocidad_x < 0:
                jugador.rect.left = plataforma.right

            jugador.x = float(jugador.rect.x)

    # ==========================================
    # MOVIMIENTO VERTICAL
    # ==========================================

    jugador.y += jugador.velocidad_y
    jugador.rect.y = round(jugador.y)

    jugador.en_suelo = False

    for plataforma in plataformas:

        if jugador.rect.colliderect(plataforma):

            if jugador.velocidad_y > 0:

                # Está cayendo y toca una plataforma.
                jugador.rect.bottom = plataforma.top
                jugador.en_suelo = True

            elif jugador.velocidad_y < 0:

                # Golpea una plataforma desde abajo.
                jugador.rect.top = plataforma.bottom

            jugador.y = float(jugador.rect.y)
            jugador.velocidad_y = 0

    # ==========================================
    # COMPROBAR SI SIGUE APOYADO EN EL SUELO
    # ==========================================

    if not jugador.en_suelo and jugador.velocidad_y >= 0:

        comprobacion_suelo = jugador.rect.move(0, 1)

        for plataforma in plataformas:

            if comprobacion_suelo.colliderect(plataforma):

                jugador.en_suelo = True
                jugador.velocidad_y = 0
                jugador.y = float(jugador.rect.y)
                break
