from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path
import pygame

W, H = 1280, 720
VOID = (7, 14, 29)
BASE = (12, 19, 34)
PANEL = (11, 21, 40)
PANEL_ALT = (14, 27, 51)
ACTIVE = (14, 27, 51)
CYAN = (0, 212, 255)
GREEN = (0, 245, 155)
AMBER = (255, 183, 3)
RED = (255, 64, 105)
WHITE = (220, 230, 246)
MUTED = (142, 160, 180)
LINE = (40, 67, 88)


def font(size: int, bold: bool = False, mono: bool = False):
    if not pygame.font.get_init():
        pygame.font.init()
        _cached_font.cache_clear()
    try:
        f = _cached_font(size, bold, mono)
        f.get_height()
        return f
    except pygame.error:
        _cached_font.cache_clear()
        return _cached_font(size, bold, mono)


@lru_cache(maxsize=64)
def _cached_font(size: int, bold: bool = False, mono: bool = False):
    return pygame.font.Font(str(font_file(bold)), size)


def font_file(bold: bool = False) -> Path:
    weight = "Bold" if bold else "Regular"
    return Path(__file__).resolve().parent / "fonts" / f"BeVietnamPro-{weight}.ttf"


def clipped_polygon(rect: pygame.Rect, cut: int = 9):
    x, y, w, h = rect
    c = min(cut, w // 5, h // 5)
    return [(x, y), (x+w-c, y), (x+w, y+c), (x+w, y+h),
            (x+c, y+h), (x, y+h-c)]


def panel(surface, rect, fill=PANEL, border=LINE, cut=8, active=False):
    rect = pygame.Rect(rect)
    pygame.draw.polygon(surface, fill, clipped_polygon(rect, cut))
    pygame.draw.lines(surface, CYAN if active else border, True,
                      clipped_polygon(rect, cut), 2 if active else 1)
    if active:
        pygame.draw.line(surface, (28, 91, 117), (rect.x+12, rect.y+5), (rect.right-20, rect.y+5), 1)


def draw_text(surface, value, x, y, size=18, color=WHITE, bold=False, mono=False, align="topleft"):
    rendered = font(size, bold, mono).render(str(value), True, color)
    target = rendered.get_rect(**{align: (int(x), int(y))})
    surface.blit(rendered, target)
    return target


def wrap(value: str, max_width: int, size=17, bold=False, mono=False):
    ft = font(size, bold, mono)
    lines: list[str] = []
    for paragraph in str(value).splitlines() or [""]:
        words = paragraph.split()
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if current and ft.size(candidate)[0] > max_width:
                lines.append(current)
                current = word
            else:
                current = candidate
        lines.append(current)
    return lines


def paragraph(surface, value, x, y, width, size=17, color=WHITE, bold=False, line_height=None, max_lines=20):
    lines = wrap(value, width, size, bold)[:max_lines]
    step = line_height or size + 8
    for index, line in enumerate(lines):
        draw_text(surface, line, x, y + index*step, size, color, bold)
    return y + len(lines)*step


def button(surface, rect, label, mouse, enabled=True, accent=CYAN, selected=False, size=17, align_left=False):
    rect = pygame.Rect(rect)
    hover = enabled and rect.collidepoint(mouse)
    fill = (0, 77, 96) if (hover or selected) else (14, 27, 51)
    border = accent if (hover or selected) else (48, 77, 96)
    if not enabled:
        fill, border, accent = (13, 22, 36), (40, 52, 66), (103, 119, 138)
    pts = [(rect.x, rect.y), (rect.right-11, rect.y), (rect.right, rect.y+11),
           (rect.right, rect.bottom), (rect.x+11, rect.bottom), (rect.x, rect.bottom-11)]
    pygame.draw.polygon(surface, fill, pts)
    pygame.draw.lines(surface, border, True, pts, 2 if hover or selected else 1)
    pygame.draw.rect(surface, accent, (rect.x+12, rect.centery-3, 6, 6))
    draw_text(surface, label, rect.x+29 if align_left else rect.centerx,
              rect.centery, size, WHITE if enabled else MUTED, True,
              align="midleft" if align_left else "center")
    return rect


def meter(surface, rect, value, color=CYAN, label=None, max_value=100):
    rect = pygame.Rect(rect)
    if label:
        draw_text(surface, label, rect.x, rect.y-20, 12, MUTED, True, mono=True)
    pygame.draw.rect(surface, (7, 14, 29), rect)
    pygame.draw.rect(surface, LINE, rect, 1)
    filled = int((rect.width-2) * max(0, min(max_value, value)) / max_value)
    if filled:
        pygame.draw.rect(surface, color, (rect.x+1, rect.y+1, filled, rect.height-2))
    count = max(1, rect.width // 12)
    for i in range(1, count):
        xx = rect.x + i*rect.width//count
        pygame.draw.line(surface, BASE, (xx, rect.y), (xx, rect.bottom), 1)


def hud(surface, title, user_name="GUEST", score=0, rank="—"):
    pygame.draw.rect(surface, (7, 14, 29), (0, 0, W, 54))
    pygame.draw.line(surface, (0, 75, 97), (0, 53), (W, 53), 1)
    draw_text(surface, "◈  CYBERGUARD", 27, 14, 21, CYAN, True)
    draw_text(surface, "DIGITAL DEFENSE  /  NEXATECH SOC", 212, 19, 11, MUTED, True, mono=True)
    draw_text(surface, title.upper(), W//2, 20, 13, WHITE, True, mono=True, align="midtop")
    draw_text(surface, f"{score:03d}  /  RANK {rank}", 1005, 13, 12, GREEN, True, mono=True)
    draw_text(surface, user_name.upper()[:20], 1225, 20, 11, CYAN, True, mono=True, align="midright")


def background(surface, image=None, scanlines=True):
    surface.fill(VOID)
    if image:
        source = image
        scale = max(W/source.get_width(), H/source.get_height())
        scaled = pygame.transform.smoothscale(source, (int(source.get_width()*scale), int(source.get_height()*scale)))
        surface.blit(scaled, ((W-scaled.get_width())//2, (H-scaled.get_height())//2))
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        veil.fill((4, 10, 23, 172))
        surface.blit(veil, (0, 0))
    else:
        for x in range(0, W, 32):
            pygame.draw.line(surface, (10, 31, 48), (x, 0), (x, H), 1)
        for y in range(0, H, 32):
            pygame.draw.line(surface, (10, 31, 48), (0, y), (W, y), 1)
    for offset in range(12):
        x = (offset*173 + 43) % W
        y = (offset*97 + 76) % H
        pygame.draw.circle(surface, (0, 46, 66), (x, y), 1)
    if scanlines:
        for y in range(1, H, 4):
            pygame.draw.line(surface, (8, 14, 27), (0, y), (W, y), 1)
