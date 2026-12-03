import asyncio
import random
from pathlib import Path
import pygame

# Inicializar Pygame
pygame.init()

# Configuracion de la ventana
ANCHO = 600
ALTO = 700
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Block Traffic")

reloj = pygame.time.Clock()

# Colores
BLANCO = (255, 255, 255)
NEGRO = (20, 20, 20)
GRIS = (65, 65, 65)
VERDE = (35, 125, 65)
AZUL = (40, 130, 255)
ROJO = (230, 55, 55)
AMARILLO = (255, 220, 50)

# Fuentes
fuente = pygame.font.Font(None, 36)
fuente_grande = pygame.font.Font(None, 64)
fuente_mediana = pygame.font.Font(None, 44)

# Carretera
LIMITE_IZQUIERDO = 100
LIMITE_DERECHO = 500

# Vehiculos
ANCHO_AUTO = 50
ALTO_AUTO = 80
VELOCIDAD_JUGADOR = 7

# Carriles donde aparecen los enemigos
carriles = [130, 225, 320, 415]

# Rutas seguras hacia archivos del proyecto
ARCHIVO_RECORD = Path(__file__).with_name("record.txt")
CARPETA_MEDIA = Path(__file__).with_name("Media")

# Cargar imagenes de fondo de la carretera
fondos = []
for nombre_img in ["carretera.png", "carretera2.png", "carretera3.png"]:
    ruta_img = CARPETA_MEDIA / nombre_img
    if ruta_img.exists():
        img = pygame.image.load(str(ruta_img)).convert()
        img = pygame.transform.scale(img, (ANCHO, ALTO))
        fondos.append(img)

# Cargar y reproducir musica de fondo (OGG para Docker/web, MP3 en local)
def iniciar_musica():
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        for nombre_audio in ["musica.ogg", "musica.mp3"]:
            ruta_audio = CARPETA_MEDIA / nombre_audio
            if ruta_audio.exists():
                pygame.mixer.music.load(str(ruta_audio))
                pygame.mixer.music.set_volume(0.5)
                pygame.mixer.music.play(-1)
                break
    except pygame.error as e:
        print(f"Aviso de audio: {e}")


def cargar_record():
    try:
        return int(ARCHIVO_RECORD.read_text().strip())
    except (FileNotFoundError, ValueError):
        return 0


def guardar_record(puntuacion):
    try:
        ARCHIVO_RECORD.write_text(str(puntuacion))
    except OSError:
        print("No se pudo guardar el record.")


def dibujar_texto(texto, fuente_usada, color, x, y):
    sombra = fuente_usada.render(texto, True, NEGRO)
    pantalla.blit(sombra, sombra.get_rect(center=(x + 2, y + 2)))
    imagen = fuente_usada.render(texto, True, color)
    rectangulo = imagen.get_rect(center=(x, y))
    pantalla.blit(imagen, rectangulo)


def reiniciar_juego():
    jugador = pygame.Rect(275, 570, ANCHO_AUTO, ALTO_AUTO)
    enemigos = []
    puntuacion = 0
    velocidad_enemigos = 5
    temporizador = 0

    return jugador, enemigos, puntuacion, velocidad_enemigos, temporizador


def dibujar_carretera(indice_fondo=0):
    if fondos:
        pantalla.blit(fondos[indice_fondo % len(fondos)], (0, 0))
        return

    pantalla.fill(VERDE)
    pygame.draw.rect(pantalla, GRIS, (LIMITE_IZQUIERDO, 0, 400, ALTO))
    pygame.draw.line(pantalla, BLANCO, (LIMITE_IZQUIERDO, 0), (LIMITE_IZQUIERDO, ALTO), 5)
    pygame.draw.line(pantalla, BLANCO, (LIMITE_DERECHO, 0), (LIMITE_DERECHO, ALTO), 5)
    for y in range(-20, ALTO, 100):
        pygame.draw.rect(pantalla, AMARILLO, (247, y, 5, 45))
        pygame.draw.rect(pantalla, AMARILLO, (347, y, 5, 45))


def dibujar_juego(jugador, enemigos, puntuacion, record, indice_fondo):
    dibujar_carretera(indice_fondo)

    # Dibujar el vehiculo del jugador
    pygame.draw.rect(pantalla, AZUL, jugador, border_radius=8)

    # Dibujar los enemigos
    for enemigo in enemigos:
        pygame.draw.rect(pantalla, ROJO, enemigo, border_radius=8)

    # Mostrar puntuacion y record
    dibujar_texto(f"Puntos: {puntuacion}", fuente, BLANCO, 85, 30)
    dibujar_texto(f"Record: {record}", fuente, BLANCO, 510, 30)


async def main():
    iniciar_musica()
    record = cargar_record()
    jugador, enemigos, puntuacion, velocidad_enemigos, temporizador = reiniciar_juego()
    estado = "inicio"
    ejecutando = True

    while ejecutando:
        reloj.tick(60)

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutando = False

            if evento.type == pygame.KEYDOWN:
                if estado == "inicio" and evento.key == pygame.K_SPACE:
                    estado = "jugando"

                elif estado == "fin" and evento.key == pygame.K_r:
                    jugador, enemigos, puntuacion, velocidad_enemigos, temporizador = reiniciar_juego()
                    estado = "jugando"

                elif estado == "fin" and evento.key == pygame.K_ESCAPE:
                    jugador, enemigos, puntuacion, velocidad_enemigos, temporizador = reiniciar_juego()
                    estado = "inicio"

        if estado == "jugando":
            teclas = pygame.key.get_pressed()

            if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
                jugador.x -= VELOCIDAD_JUGADOR
            if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
                jugador.x += VELOCIDAD_JUGADOR
            if teclas[pygame.K_UP] or teclas[pygame.K_w]:
                jugador.y -= VELOCIDAD_JUGADOR
            if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
                jugador.y += VELOCIDAD_JUGADOR

            jugador.left = max(LIMITE_IZQUIERDO, min(jugador.left, LIMITE_DERECHO - ANCHO_AUTO))
            jugador.top = max(0, min(jugador.top, ALTO - ALTO_AUTO))

            temporizador += 1
            intervalo = max(20, 45 - puntuacion)

            if temporizador >= intervalo:
                x_enemigo = random.choice(carriles)
                enemigo = pygame.Rect(x_enemigo, -ALTO_AUTO, ANCHO_AUTO, ALTO_AUTO)
                enemigos.append(enemigo)
                temporizador = 0

            for enemigo in enemigos[:]:
                enemigo.y += velocidad_enemigos

                if enemigo.top > ALTO:
                    enemigos.remove(enemigo)
                    puntuacion += 1
                    velocidad_enemigos = min(5 + puntuacion // 3, 18)

                elif jugador.colliderect(enemigo):
                    estado = "fin"
                    if puntuacion > record:
                        record = puntuacion
                        guardar_record(record)
                    break

        if estado == "inicio":
            indice_fondo = pygame.time.get_ticks() // 3000
            dibujar_carretera(indice_fondo)
            dibujar_texto("BLOCK TRAFFIC", fuente_grande, AMARILLO, ANCHO // 2, 200)
            dibujar_texto("Esquiva los vehiculos", fuente, BLANCO, ANCHO // 2, 280)
            dibujar_texto("Flechas o W, A, S, D para moverte", fuente, BLANCO, ANCHO // 2, 340)
            dibujar_texto("Presiona ESPACIO para comenzar", fuente, AMARILLO, ANCHO // 2, 430)
            dibujar_texto(f"Record: {record}", fuente_mediana, BLANCO, ANCHO // 2, 500)
        else:
            indice_fondo = puntuacion // 5
            dibujar_juego(jugador, enemigos, puntuacion, record, indice_fondo)

            if estado == "fin":
                capa = pygame.Surface((ANCHO, ALTO))
                capa.set_alpha(180)
                capa.fill(NEGRO)
                pantalla.blit(capa, (0, 0))

                dibujar_texto("¡CHOCASTE!", fuente_grande, ROJO, ANCHO // 2, 260)
                dibujar_texto(f"Puntuacion: {puntuacion}", fuente_mediana, BLANCO, ANCHO // 2, 330)
                dibujar_texto(f"Record: {record}", fuente_mediana, AMARILLO, ANCHO // 2, 380)
                dibujar_texto("Presiona R para volver a jugar", fuente, BLANCO, ANCHO // 2, 450)
                dibujar_texto("ESC para volver al inicio", fuente, BLANCO, ANCHO // 2, 495)

        pygame.display.flip()
        await asyncio.sleep(0)

    if pygame.mixer.get_init():
        pygame.mixer.music.stop()
    pygame.quit()


asyncio.run(main())
