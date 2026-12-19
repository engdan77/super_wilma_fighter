"""On-screen touch controls (src/ only; OnionOS uses the frozen onionos_src/).

Hidden on desktop until the first touch (or F2). A faint corner icon / F2 toggles it.
Buttons drive Wilma (the keyboard_binds_p2 key set) and also post KEYDOWN events,
so the menu, help and game-over screens work by touch too.
"""
import pygame
from settings import keyboard_binds_p2

W, H = 1920, 1080
R = 75

_up, _down, _left, _right = keyboard_binds_p2[0]
_atk = keyboard_binds_p2[1]

# (label, center, key)
BUTTONS = [
    ('^', (270, 680), _up),
    ('v', (270, 980), _down),
    ('<', (120, 830), _left),
    ('>', (420, 830), _right),
    ('P1', (1500, 780), _atk[0]),
    ('P2', (1660, 780), _atk[1]),
    ('P3', (1820, 780), _atk[2]),
    ('K1', (1500, 940), _atk[3]),
    ('K2', (1660, 940), _atk[4]),
    ('K3', (1820, 940), _atk[5]),
    ('MENU', (130, 60), pygame.K_ESCAPE),
]
TOGGLE = pygame.Rect(W - 110, 10, 100, 100)

enabled = False
_points = {}
_held = set()
_finger_seen = False
_sprites = None


class _Keys(object):
    """get_pressed() result merged with the touch buttons."""
    def __init__(self, real):
        self.real = real

    def __getitem__(self, k):
        return self.real[k] or k in _held


def merge(real_keys):
    return _Keys(real_keys) if _held else real_keys


def _build():
    global _sprites
    font = pygame.font.Font(None, 56)
    _sprites = []
    for label, center, key in BUTTONS:
        r = 60 if label == 'MENU' else R
        pair = []
        for pressed in (False, True):
            s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 255, 255, 150 if pressed else 60), (r, r), r)
            pygame.draw.circle(s, (255, 255, 255, 200), (r, r), r, 4)
            t = font.render(label, True, (255, 255, 255))
            s.blit(t, (r - t.get_width() // 2, r - t.get_height() // 2))
            pair.append(s)
        _sprites.append((pair, center, r))
    s = pygame.Surface(TOGGLE.size, pygame.SRCALPHA)
    pygame.draw.rect(s, (255, 255, 255, 110), s.get_rect(), 4, border_radius=18)
    t = font.render('X', True, (255, 255, 255))
    s.blit(t, (TOGGLE.w // 2 - t.get_width() // 2, TOGGLE.h // 2 - t.get_height() // 2))
    faint = pygame.Surface(TOGGLE.size, pygame.SRCALPHA)
    pygame.draw.rect(faint, (255, 255, 255, 50), faint.get_rect(), 3, border_radius=18)
    t = font.render('+', True, (255, 255, 255))
    faint.blit(t, (TOGGLE.w // 2 - t.get_width() // 2, TOGGLE.h // 2 - t.get_height() // 2))
    _sprites.append(([s, faint], TOGGLE.center, 0))


def _to_disp(pos):
    # mouse positions are window pixels; map to the 1920x1080 render surface
    w, h = pygame.display.get_surface().get_size()
    return (pos[0] * W / float(w), pos[1] * H / float(h))


def _hit(button, p):
    _, center, key = button
    r = 60 if button[0] == 'MENU' else R
    return (p[0] - center[0]) ** 2 + (p[1] - center[1]) ** 2 <= r * r


def toggle():
    global enabled
    enabled = not enabled
    _points.clear()
    _held.clear()


def update(events):
    """Process raw events; return them plus synthetic KEYDOWNs for touch button presses."""
    global enabled, _finger_seen
    out = []
    downs = []
    touched = False
    for e in events:
        t = e.type
        if t == pygame.KEYDOWN and e.key == pygame.K_F2:
            toggle()
            continue
        if t in (pygame.FINGERDOWN, pygame.FINGERMOTION):
            _finger_seen = True
            p = (e.x * W, e.y * H)
            _points[('f', e.finger_id)] = p
            if t == pygame.FINGERDOWN:
                downs.append(p)
                touched = True
        elif t == pygame.FINGERUP:
            _points.pop(('f', e.finger_id), None)
        elif t in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION, pygame.MOUSEBUTTONUP):
            from_touch = getattr(e, 'touch', False)
            if from_touch and _finger_seen:
                out.append(e)
                continue  # real finger events handle this
            if from_touch and t == pygame.MOUSEBUTTONDOWN:
                touched = True
            if t == pygame.MOUSEBUTTONUP:
                _points.pop('m', None)
            elif t == pygame.MOUSEBUTTONDOWN or (e.buttons[0] if hasattr(e, 'buttons') else False):
                p = _to_disp(e.pos)
                _points['m'] = p
                if t == pygame.MOUSEBUTTONDOWN:
                    downs.append(p)
        out.append(e)

    for p in downs:
        if TOGGLE.collidepoint(p):
            toggle()
            return out
    if touched and not enabled:
        enabled = True  # first touch on a phone/tablet turns the overlay on

    if not enabled:
        return out
    now = set()
    for p in _points.values():
        for b in BUTTONS:
            if _hit(b, p):
                now.add(b[2])
    for key in now - _held:
        out.append(pygame.event.Event(pygame.KEYDOWN, key=key, mod=0, unicode=u'', scancode=0))
    _held.clear()
    _held.update(now)
    return out


def draw(surface):
    if _sprites is None:
        _build()
    if not enabled:
        surface.blit(_sprites[-1][0][1], TOGGLE.topleft)
        return
    for (pair, center, r), b in zip(_sprites, BUTTONS):
        surface.blit(pair[1 if b[2] in _held else 0], (center[0] - r, center[1] - r))
    surface.blit(_sprites[-1][0][0], TOGGLE.topleft)


def start_events(events):
    """Start-screen variant: a first tap enables the overlay, no synthetic keys needed."""
    return update(events)
