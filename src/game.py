# Keyboard Controls -- Player 1 (Wilma): arrows + Space/LCtrl/LShift/LAlt/E/T; Player 2 (Daniel): WASD + UIOJKL
# Controller controls -- left stick for movement, abxy + bumpers for attack
# Special move -- Hadouken -- Down, Down-Forward, Forward + Punch
import pygame
from pygame.locals import *
from lib import *
from time import sleep
from settings import *
import random
import os
import sys
import asyncio
import touch

PYGAME_VERSION = pygame.version.ver
PY2 = int(sys.version.split('.').pop(0)) == 2
WEB = sys.platform == "emscripten"
LOGGING = not WEB

# GAME_PATH is defined in settings.py
LOG_FILE = GAME_PATH + '/log.txt'
CRASH_FILE = GAME_PATH + '/crash_report.log'

if not WEB and os.path.exists(LOG_FILE):
    os.unlink(LOG_FILE)


def write_log(msg):
    print(msg)
    if not LOGGING:
        return
    for path in (LOG_FILE, CRASH_FILE):
        try:
            with open(path, 'a') as f:
                f.write(msg + '\n')
        except OSError:
            pass


write_log('Current game path: ' + GAME_PATH)

# Game state
MENU_ITEMS = ["1 Spelare", "2 Spelare", u"Hjälp"]
menu_index = 0

# Initialize pygame
write_log('Boot: initializing pygame')
pygame.init()
pygame.display.set_caption("Super Wilma Fighter")
disp = pygame.Surface((1920, 1080))
if PY2 or sys.platform == "emscripten":
    window = pygame.display.set_mode((640, 480))
else:
    window = pygame.display.set_mode(disp.get_size(), pygame.SCALED | pygame.FULLSCREEN)
if WEB:
    # Match the canvas pixel format so transform.scale(disp, ..., window) works
    disp = disp.convert()
clock = pygame.time.Clock()
write_log('Boot: pygame display ready; window={}x{} internal={}x{}'.format(window.get_width(), window.get_height(), disp.get_width(), disp.get_height()))

# Font setup
font = pygame.font.Font(None, 74)
small_font = pygame.font.Font(None, 36)


write_log('Boot: loading menu image')
menu_image = pygame.transform.scale(pygame.image.load(GAME_PATH + "/GFX/menu.png").convert(), disp.get_size())
menu_font = pygame.font.Font(None, 90)
RED = (255, 0, 0)

def draw_menu():
    disp.blit(menu_image, (0, 0))
    line_height = 100
    top = 1080 - 80 - line_height * len(MENU_ITEMS)
    padding = 30
    box_width = max(menu_font.size(item)[0] for item in MENU_ITEMS) + 2 * 60 + 2 * padding
    box_height = line_height * len(MENU_ITEMS) + 2 * padding - (line_height - menu_font.get_height())
    box = pygame.Rect(0, top - padding, box_width, box_height)
    box.centerx = SCREEN_WIDTH // 2
    pygame.draw.rect(disp, (0, 0, 0), box)
    for i, item in enumerate(MENU_ITEMS):
        text = menu_font.render(item, True, RED)
        x = SCREEN_WIDTH // 2 - text.get_width() // 2
        y = top + i * line_height
        disp.blit(text, (x, y))
        if i == menu_index:
            arrow = menu_font.render("<", True, RED)
            disp.blit(arrow, (x + text.get_width() + 20, y))

help_font = pygame.font.Font(None, 56)
help_title_font = pygame.font.Font(None, 120)

def draw_help():
    disp.fill((0, 0, 0))
    white = (255, 255, 255)
    title = help_title_font.render("Super Wilma Fighter", True, white)
    disp.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 60))

    lines = [
        ("Styrning:", True),
        (u"Wilma (höger): Piltangenter för att röra sig", False),
        (u"Daniel (vänster): W A S D för att röra sig", False),
        ("Attacker:", True),
        (u"Wilma: Mellanslag = Lågt slag, Vänster Ctrl = Medelslag, Vänster Skift = Högt slag", False),
        (u"Wilma: Vänster Alt = Låg spark, E = Medelspark, T = Hög spark", False),
        (u"Daniel: U = Lågt slag, I = Medelslag, O = Högt slag", False),
        (u"Daniel: J = Låg spark, K = Medelspark, L = Hög spark", False),
        ("Specialattack:", True),
        (u"Hadouken: Ner, Ner-Framåt, Framåt + Slag", False),
        (u"Tryck ESC eller Mellanslag för att gå tillbaka", True),
    ]
    y = 220
    for text, heading in lines:
        if text:
            surf = help_font.render(text, True, RED if heading else white)
            disp.blit(surf, (SCREEN_WIDTH//2 - surf.get_width()//2, y))
        y += 65

def load_wins_image(path):
    try:
        return pygame.transform.scale(pygame.image.load(path).convert(), disp.get_size())
    except Exception as e:
        write_log("Warning: Could not load {}: {}".format(path, e))
        return None


def start_music():
    global music_started
    if music_started or pygame.mixer.music.get_busy():
        return
    try:
        pygame.mixer.music.load(GAME_PATH + "/music/fight_music.ogg")
        pygame.mixer.music.play(-1)
        music_started = True
        write_log('Boot: started fight music')
    except Exception as e:
        write_log("Warning: Could not start fight music: {}".format(e))


wilma_wins_image = None
daniel_wins_image = None

def draw_game_over(winner):
    # winner 1 = Player 1 (Wilma), winner 2 = Player 2 (Daniel)
    global wilma_wins_image, daniel_wins_image
    if winner == 1 and wilma_wins_image is None:
        write_log('Boot: lazy-loading Wilma game-over image')
        wilma_wins_image = load_wins_image(GAME_PATH + "/GFX/wilma_wins.png")
    if winner == 2 and daniel_wins_image is None:
        write_log('Boot: lazy-loading Daniel game-over image')
        daniel_wins_image = load_wins_image(GAME_PATH + "/GFX/daniel_wins.png")
    image = wilma_wins_image if winner == 1 else daniel_wins_image
    if image is not None:
        disp.blit(image, (0, 0))
        return
    disp.fill((0, 0, 0))
    game_over = font.render("PLAYER {} WINS!".format(winner), True, (255, 255, 255))
    restart_text = small_font.render("PRESS ANY KEY TO PLAY AGAIN", True, (255, 255, 255))
    menu_text = small_font.render("PRESS ESC TO RETURN TO MENU", True, (255, 255, 255))
    disp.blit(game_over, (SCREEN_WIDTH//2 - game_over.get_width()//2, 300))
    disp.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, 400))
    disp.blit(menu_text, (SCREEN_WIDTH//2 - menu_text.get_width()//2, 450))

playersize = [144*5, 130*5]
#playersize = [144, 130] #  small
if PY2:
    playersize = [144, 130]
    write_log('Boot: using reduced player sprites for Python 2 / low-memory device')

# Load all music into a list
music = []
music_started = False

write_log('Boot: internal render surface 1920x1080, window 640x480, player size {}'.format(playersize))
write_log('Boot: sprite draw scale {}'.format(SPRITE_DRAW_SCALE))
write_log('Boot: controller probe starting')
write_log('No controller found, using keyboard for both players')
controller = None
use_controller = False


write_log('Boot: loading stage background')
background = pygame.transform.scale(pygame.image.load(GAME_PATH + "/GFX/stage.png").convert(), disp.get_size())

# Initialize players
# Player 1 (Wilma) is on the right and uses the second key set; Player 2 (Daniel) is on the left and uses the first key set
write_log('Boot: creating player objects')
player1 = Wilma(True, controller if use_controller else None, [1600, FLOOR], playersize, None, disp)
player1.player = 1  # Set player number for key binding
player2 = Daniel(False, None, [0, FLOOR], playersize, player1, disp)
player2.player = 0  # Set player number for key binding
player1.opponent = player2
write_log('Boot: player objects ready')


def present():
    if WEB:
        # Scale into a new surface, then blit: avoids the format-compatibility check on the canvas
        window.blit(pygame.transform.scale(disp, window.get_size()), (0, 0))
    else:
        pygame.transform.scale(disp, window.get_size(), window)


# Game loop
async def game_loop():
    write_log('Boot: entering game loop')
    # Game states
    MENU = 0
    GAME = 1
    GAME_OVER = 2
    HELP = 3
    current_state = MENU

    global menu_index

    if WEB:
        # Browsers require a user gesture before audio can play
        waiting = True
        while waiting:
            for event in touch.start_events(pygame.event.get()):
                if event.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN, pygame.FINGERDOWN):
                    waiting = False
            disp.fill((0, 0, 0))
            prompt = font.render("CLICK OR PRESS A KEY TO START", True, (255, 255, 255))
            disp.blit(prompt, (SCREEN_WIDTH // 2 - prompt.get_width() // 2, 500))
            present()
            pygame.display.flip()
            await asyncio.sleep(0)
        try:
            pygame.mixer.init()
        except Exception as e:
            write_log("Warning: mixer init failed: {}".format(e))

    running = True
    while running:
        events = touch.update(pygame.event.get()) if not PY2 else pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if current_state in (GAME_OVER, GAME, HELP):
                        current_state = MENU
                    else:
                        running = False
                if current_state == MENU:
                    if event.key == pygame.K_UP:
                        menu_index = (menu_index - 1) % len(MENU_ITEMS)
                    elif event.key == pygame.K_DOWN:
                        menu_index = (menu_index + 1) % len(MENU_ITEMS)
                    elif event.key == pygame.K_SPACE:
                        if menu_index == 2:
                            current_state = HELP
                        else:
                            current_state = GAME
                            player2.ai = (menu_index == 0)  # 1 Spelare: Daniel is computer controlled
                            player2.ai_hold = 0
                            player1.reset()
                            player2.reset()
                elif event.key == pygame.K_SPACE and current_state == HELP:
                    current_state = MENU
                if current_state == GAME_OVER and event.key != pygame.K_ESCAPE and pygame.time.get_ticks() - game_over_time >= 2000:
                    current_state = GAME
                    player1.reset()
                    player2.reset()

        if current_state == MENU:
            draw_menu()
        elif current_state == HELP:
            draw_help()
        elif current_state == GAME:
            start_music()
            disp.blit(background, (0,0))
            player1.attack()
            player2.attack()
            player1.update()
            player2.update()
            player1.move()
            player2.move()
            draw_hpbar(disp, player1, player2)

            # Check for game over
            if player1.health <= 0 or player2.health <= 0:
                current_state = GAME_OVER
                game_over_time = pygame.time.get_ticks()
                winner = 2 if player1.health <= 0 else 1
        elif current_state == GAME_OVER:
            draw_game_over(winner)

        touch.draw(disp)
        present()
        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    if not PY2:
        asyncio.run(game_loop())
