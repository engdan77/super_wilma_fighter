from pygame.mixer import Sound, init
from pygame.locals import *
import os
import sys

GAME_PATH = os.path.dirname(os.path.realpath(__file__))

init()

# Controls for keyboard (Player 1)
keyboard_binds = [
            [K_w, K_s, K_a, K_d],  # Up, down, left, right
            [K_u, K_i, K_o, K_j, K_k, K_l]  # Low punch, med punch, high punch, low kick, med kick, high kick
]

# Controls for keyboard (Player 2)
keyboard_binds_p2 = [
            [K_UP, K_DOWN, K_LEFT, K_RIGHT],  # Up, down, left, right
            [K_SPACE, K_LCTRL, K_LSHIFT, K_LALT, K_e, K_t]  # Low punch (A), med punch (B), high punch (X), low kick (Y), med kick (L1), high kick (R1)
]

# Mapping the controls allows the program to easily know which inputs are being activated
keyboard_map = {
            keyboard_binds[0][0]: 'up', keyboard_binds[0][1]: 'down', keyboard_binds[0][2]: 'left', keyboard_binds[0][3]: 'right',
            keyboard_binds[1][0]: 'lpunch', keyboard_binds[1][1]: 'mpunch', keyboard_binds[1][2]: 'hpunch', keyboard_binds[1][3]: 'lkick',
            keyboard_binds[1][4]: 'mkick', keyboard_binds[1][5]: 'hkick'
}

keyboard_map_p2 = {
            keyboard_binds_p2[0][0]: 'up', keyboard_binds_p2[0][1]: 'down', keyboard_binds_p2[0][2]: 'left', keyboard_binds_p2[0][3]: 'right',
            keyboard_binds_p2[1][0]: 'lpunch', keyboard_binds_p2[1][1]: 'mpunch', keyboard_binds_p2[1][2]: 'hpunch', keyboard_binds_p2[1][3]: 'lkick',
            keyboard_binds_p2[1][4]: 'mkick', keyboard_binds_p2[1][5]: 'hkick'
}

# Controller controls, joystick controls are handled separately.
# SDL/Pygame button order for common Bluetooth pads:
#   0=A/Cross, 1=B/Circle, 2=X/Square, 3=Y/Triangle, 4=LB/L1, 5=RB/R1
controller_binds = [2, 3, 5, 0, 1, 4]  # Low punch, med punch, high punch, low kick, med kick, high kick
controller_map = {
                controller_binds[0]: 'lpunch', controller_binds[1]: 'mpunch', controller_binds[2]: 'hpunch',
                controller_binds[3]: 'lkick', controller_binds[4]: 'mkick', controller_binds[5]: 'hkick'
}

# Menu/navigation buttons for SDL game controllers.
controller_menu_select_buttons = (0, 7, 9)  # A/Cross, Start/Menu
controller_menu_back_buttons = (1, 6)  # B/Circle, Back/Select
controller_menu_up_buttons = (11,)
controller_menu_down_buttons = (12,)
controller_menu_left_buttons = (13,)
controller_menu_right_buttons = (14,)

# Game constants
# Android TV often renders below the desktop frame rate; gameplay is frame-based,
# so Android gets a small pace boost while desktop/OnionOS keep their original feel.
ANDROID_PACE_MULTIPLIER = 1.4 if sys.platform == "android" else 1.0
SPEED = int(round(7 * ANDROID_PACE_MULTIPLIER))
AIR_SPEED = int(round(12 * ANDROID_PACE_MULTIPLIER))
GRAVITY = max(1, int(round(2 * ANDROID_PACE_MULTIPLIER * ANDROID_PACE_MULTIPLIER)))
XGRAVITY = max(1, int(round(3 * ANDROID_PACE_MULTIPLIER)))
SCREEN_WIDTH = 1920
FLOOR = 980
JUMP_STR = int(round(-50 * ANDROID_PACE_MULTIPLIER))
ATTACK_CD = 100
TOTAL_HEALTH = 50
TOLERANCE = 0.5  # Joystick tolerance
PY2 = int(sys.version.split('.').pop(0)) == 2
SPRITE_DRAW_SCALE = 4 if PY2 else 1

# Template values for inputs
DEFAULT_INPUTS = [
        [False, False, False, False],  # Up, down, left, right
        [False, False, False,  False, False, False]  # Low punch, med punch, high punch, low kick, med kick, high kick
    ]

# Animations
DANIEL_JUMP_STRAIGHT = "iter((self.frames[27], None, None, None, None, None, self.frames[28],None, None, None, None, None, self.frames[29], None, None, None,  self.frames[30], None, None, None, None, None, self.frames[31], None, None, None, None, None, None, None,self.frames[32], None, None, None, None, None, None, None, self.frames[33], None, None, self.frames[27], None, None, None, None, None, None, None, None, None))"
DANIEL_JUMP_SIDE = "iter((self.frames[36], None, None, None, None,None, None, None, self.frames[37], None, None,None, None, None, self.frames[38],None, None, None, None, self.frames[39],None, None, self.frames[40],None, None,None,None,None, None, None, self.frames[41],None, None, None, self.frames[42],None, None,None, None,  self.frames[43], None, None,self.frames[27],None, None,None,None,None,None,None, None))"

DANIEL_LPUNCH = "iter((None, None, self.frames[46], self.frames[47], None, None, None, self.frames[46], None, None, None, None, None, None))"
DANIEL_MPUNCH = "iter((self.frames[48], None, None, None,self.frames[49], self.frames[50], None, None, None, None,None,None, self.frames[49], None, None, None, None, None, None, None, None, None, None, None, None," \
             " self.frames[48], None, None, None, None, None, None, None))"
DANIEL_HPUNCH = "iter((self.frames[51], None, None,None, None, None, self.frames[52], None, None,None, None, None, None, None, None, None,  None,None, None, None,None, None, None, None, None, self.frames[51], None, None, None, None, None, " \
             "None))"
DANIEL_LKICK = "iter((self.frames[60], None, self.frames[56],None,  self.frames[57], None, None,  self.frames[58], None, None, None, None, None, None, self.frames[59], None, None, None, None, None, None, None, None, None))"
DANIEL_MKICK = "iter((self.frames[61], None, None, self.frames[62], None, None, self.frames[63], None, None, None, None, None, None, None, None, self.frames[62], None, None, None, None, None, None, " \
            "None, self.frames[61], None, None, None, None, None ))"
DANIEL_HKICK = "iter((self.frames[64], None, None, None, None, self.frames[65], None, None, None,None, None, None, None, self.frames[66], None, None, None, None, None, self.frames[67], None, None, None, self.frames[68], " \
            "None, None, None, None, None, None, None, self.frames[69], None, None, None, None, None, None))"

DANIEL_CROUCH_PUNCH = "iter((self.frames[78], None, None, self.frames[79], None, None, None, None, self.frames[80], None, None, None, self.frames[79], None, None, None, None, None,self.frames[78], None, None, None, None, None, None))"
DANIEL_CROUCH_KICK = "iter((self.frames[81], None, None, None, None, self.frames[82], None, None, None, None, None,  self.frames[83], None, None, None, None, None, None, self.frames[84], None, None,None, None, None, self.frames[85], " \
                  "None, None, None, None, None, self.frames[86], None, None, None, None, None))"

DANIEL_AIR_KICK = "iter((None, None, self.frames[70], None, None, None, None, None, None,None, None,  self.frames[71], None, None, None, self.frames[72], None, None, None, None, None, None))"
DANIEL_AIR_PUNCH = "iter((None, None, self.frames[75], None, None, None, self.frames[76], None, None, None, None, self.frames[77], None, None, None, None, None, None, None, None, None, None,))"

# Hitboxes
DANIEL_LPUNCH_HBOX = [180, 100]
DANIEL_MPUNCH_HBOX = [195, 100]
DANIEL_HPUNCH_HBOX = [210, 100]
DANIEL_LKICK_HBOX = [200, 400]
DANIEL_MKICK_HBOX = [230, 100]
DANIEL_HKICK_HBOX = [250, 100]

DANIEL_CROUCH_PUNCH_HBOX = [180, 100]
DANIEL_CROUCH_KICK_HBOX = [300, 100]

DANIEL_AIR_PUNCH_HBOX = [150, 300]
DANIEL_AIR_KICK_HBOX = [300, 300]

# Knockback
DANIEL_LPUNCH_KB = 1
DANIEL_MPUNCH_KB = 3
DANIEL_HPUNCH_KB = 6
DANIEL_LKICK_KB = 2
DANIEL_MKICK_KB = 4
DANIEL_HKICK_KB = 6

DANIEL_CROUCH_PUNCH_KB = 1
DANIEL_CROUCH_KICK_KB = 3

DANIEL_AIR_PUNCH_KB = 5
DANIEL_AIR_KICK_KB = 12

DANIEL_HADOUKEN_KB = 2

# Stun times
DANIEL_LPUNCH_ST = 2
DANIEL_MPUNCH_ST = 8
DANIEL_HPUNCH_ST = 16
DANIEL_LKICK_ST = 4
DANIEL_MKICK_ST = 10
DANIEL_HKICK_ST = 14

DANIEL_CROUCH_PUNCH_ST = 3
DANIEL_CROUCH_KICK_ST = 6

DANIEL_AIR_PUNCH_ST = 8
DANIEL_AIR_KICK_ST = 18

DANIEL_HADOUKEN_ST = 5

# Damage
DANIEL_LPUNCH_DMG = 6
DANIEL_MPUNCH_DMG = 14
DANIEL_HPUNCH_DMG = 17
DANIEL_LKICK_DMG = 7
DANIEL_MKICK_DMG = 13
DANIEL_HKICK_DMG = 16

DANIEL_CROUCH_PUNCH_DMG = 4
DANIEL_CROUCH_KICK_DMG = 8

DANIEL_AIR_PUNCH_DMG = 9
DANIEL_AIR_KICK_DMG = 16

DANIEL_HADOUKEN_DMG = 3

DANIEL_HADOUKEN_SPEED = 15
DANIEL_HADOUKEN_LEEWAY = 200  # How fast the inputs must be for multi step actions

# SFX
def load_sound(path):
    try:
        return Sound(GAME_PATH + '/' + path)
    except:
        print("Warning: Could not load sound file {}".format(path))
        return None

# Create SFX directory if it doesn't exist
if sys.platform != "emscripten":
    if not os.path.exists(GAME_PATH + "/SFX"):
        os.makedirs(GAME_PATH + "/SFX")
    if not os.path.exists(GAME_PATH + "/SFX/Daniel"):
        os.makedirs(GAME_PATH + "/SFX/Daniel")

DANIEL_DEATH_SFX = load_sound("SFX/Daniel/death.ogg")
DANIEL_HURT_SFX = load_sound("SFX/Daniel/hurt.ogg")
DANIEL_JUMP_SFX = load_sound("SFX/Daniel/jump.ogg")
DANIEL_HEAVY_SFX = load_sound("SFX/Daniel/heavy.ogg")
DANIEL_MEDIUM_SFX = load_sound("SFX/Daniel/medium.ogg")
DANIEL_LIGHT_SFX = load_sound("SFX/Daniel/light.ogg")
DANIEL_HADOUKEN_SFX = load_sound("SFX/Daniel/hadouken.ogg")

WILMA_HURT_SFX = load_sound("SFX/Wilma/hurt.ogg")
WILMA_JUMP_SFX = load_sound("SFX/Wilma/jump.ogg")
WILMA_HEAVY_SFX = load_sound("SFX/Wilma/heavy.ogg")
WILMA_MEDIUM_SFX = load_sound("SFX/Wilma/medium.ogg")
WILMA_LIGHT_SFX = load_sound("SFX/Wilma/light.ogg")
WILMA_HADOUKEN_SFX = load_sound("SFX/Wilma/hadouken.ogg")



