import pygame


# ============================================================
# NIVEL 1: CIUDAD DE LAS ISLAS FLOTANTES
# ============================================================

def crear_plataformas():

    return [
        pygame.Rect(0, 600, 3000, 50),

        pygame.Rect(180, 500, 200, 45),
        pygame.Rect(420, 420, 200, 45),
        pygame.Rect(680, 340, 210, 45),
        pygame.Rect(400, 260, 200, 45),
        pygame.Rect(120, 180, 210, 45),

        pygame.Rect(1050, 500, 220, 45),
        pygame.Rect(1300, 410, 200, 45),
        pygame.Rect(1550, 320, 220, 45),
        pygame.Rect(1800, 430, 200, 45),
        pygame.Rect(2050, 500, 220, 45),
        pygame.Rect(2300, 400, 200, 45),
        pygame.Rect(2550, 300, 220, 45),
    ]


# ============================================================
# NIVEL 2: BOSQUE ENCANTADO
# ============================================================

def crear_plataformas_nivel2():

    return [
        pygame.Rect(0, 600, 3000, 50),

        pygame.Rect(170, 500, 190, 45),
        pygame.Rect(430, 410, 170, 45),
        pygame.Rect(680, 320, 180, 45),
        pygame.Rect(950, 450, 170, 45),
        pygame.Rect(1180, 350, 160, 45),
        pygame.Rect(1410, 260, 180, 45),
        pygame.Rect(1640, 370, 160, 45),
        pygame.Rect(1850, 470, 180, 45),
        pygame.Rect(2080, 370, 160, 45),
        pygame.Rect(2310, 270, 180, 45),
        pygame.Rect(2550, 390, 170, 45),
    ]


# ============================================================
# NIVEL 3: EL REINO CELESTIAL
# ============================================================

def crear_plataformas_nivel3():

    return [
        # Suelo principal
        pygame.Rect(0, 600, 3000, 50),

        # Primera zona
        pygame.Rect(180, 500, 190, 45),
        pygame.Rect(450, 410, 180, 45),
        pygame.Rect(720, 320, 190, 45),

        # Segunda zona
        pygame.Rect(990, 430, 180, 45),
        pygame.Rect(1260, 340, 190, 45),

        # Plataforma central: más abajo y centrada
        pygame.Rect(1530, 470, 190, 45),

        # Plataforma superior
        pygame.Rect(1530, 250, 190, 45),

        # Tercera zona
        pygame.Rect(1800, 360, 180, 45),
        pygame.Rect(2070, 450, 190, 45),
        pygame.Rect(2340, 350, 190, 45),

        # Zona final
        pygame.Rect(2610, 450, 190, 45),
    ]