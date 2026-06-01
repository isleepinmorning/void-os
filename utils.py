"""
utils.py — VOID.OS Rendering Utilities
========================================
Helper functions for glow effects, noise overlays, typography,
scanlines, and other cinematic rendering primitives.
"""

import pygame
import random
import math
import config


# ─────────────────────────────────────────────────────────────
#  FONT CACHE  (load once, reuse everywhere)
# ─────────────────────────────────────────────────────────────

_font_cache: dict = {}

def get_font(size: int, bold: bool = False) -> pygame.font.Font:
    """Return a cached monospace font at the requested size."""
    key = (size, bold)
    if key not in _font_cache:
        # Try to load a system mono font; fall back to Pygame default
        try:
            _font_cache[key] = pygame.font.SysFont("Courier New", size, bold=bold)
        except Exception:
            _font_cache[key] = pygame.font.Font(None, size)
    return _font_cache[key]


# ─────────────────────────────────────────────────────────────
#  GLOW TEXT RENDERING
# ─────────────────────────────────────────────────────────────

def draw_glow_text(
    surface: pygame.Surface,
    text: str,
    font: pygame.font.Font,
    colour,
    pos: tuple,
    glow_radius: int = 8,
    glow_passes: int = 4,
    alpha_base: int = 200,
    anchor: str = "topleft",   # topleft | center | topright
) -> pygame.Rect:
    """
    Render text with a soft radial glow halo.

    Strategy: render the text multiple times at offsets with
    decreasing alpha to simulate a bloom/glow effect — no
    external libs needed.
    """

    # ── glow passes (blurred halos) ──────────────────────────
    for i in range(glow_passes, 0, -1):
        spread = (glow_radius * i) // glow_passes
        alpha  = alpha_base // (glow_passes - i + 2)
        glow_surf = font.render(text, True, colour)
        glow_surf.set_alpha(alpha)

        # draw at eight offsets to fake a radial blur
        for dx, dy in [(-spread, 0), (spread, 0), (0, -spread), (0, spread),
                       (-spread, -spread), (spread, spread),
                       (-spread, spread), (spread, -spread)]:
            r = _place(glow_surf, pos, anchor)
            surface.blit(glow_surf, (r.x + dx, r.y + dy))

    # ── sharp text on top ────────────────────────────────────
    text_surf = font.render(text, True, colour)
    rect = _place(text_surf, pos, anchor)
    surface.blit(text_surf, rect)
    return rect


def _place(surf: pygame.Surface, pos: tuple, anchor: str) -> pygame.Rect:
    """Position a surface rect according to anchor style."""
    r = surf.get_rect()
    if anchor == "center":
        r.center = pos
    elif anchor == "topright":
        r.topright = pos
    elif anchor == "midleft":
        r.midleft = pos
    elif anchor == "midbottom":
        r.midbottom = pos
    else:
        r.topleft = pos
    return r


# ─────────────────────────────────────────────────────────────
#  PLAIN COLOURED TEXT  (no glow)
# ─────────────────────────────────────────────────────────────

def draw_text(
    surface: pygame.Surface,
    text: str,
    font: pygame.font.Font,
    colour,
    pos: tuple,
    anchor: str = "topleft",
    alpha: int = 255,
) -> pygame.Rect:
    """Render plain antialiased text."""
    surf = font.render(text, True, colour)
    if alpha < 255:
        surf.set_alpha(alpha)
    rect = _place(surf, pos, anchor)
    surface.blit(surf, rect)
    return rect


# ─────────────────────────────────────────────────────────────
#  SCANLINE OVERLAY
# ─────────────────────────────────────────────────────────────

_scanline_cache: dict = {}

def draw_scanlines(surface: pygame.Surface) -> None:
    """
    Draw horizontal scanlines across the whole surface.
    The overlay is cached so it's created only once per resolution.
    """
    w, h = surface.get_size()
    key = (w, h)

    if key not in _scanline_cache:
        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        for y in range(0, h, config.SCANLINE_SPACING):
            pygame.draw.line(
                overlay, (0, 0, 0, config.SCANLINE_ALPHA), (0, y), (w, y)
            )
        _scanline_cache[key] = overlay

    surface.blit(_scanline_cache[key], (0, 0))


# ─────────────────────────────────────────────────────────────
#  FILM GRAIN / NOISE
# ─────────────────────────────────────────────────────────────

def draw_noise(surface: pygame.Surface, intensity: int = 8) -> None:
    """
    Scatter random semi-transparent pixels to simulate film grain.
    intensity controls how many pixels are drawn each frame.
    """
    w, h = surface.get_size()
    for _ in range(intensity * 40):
        x = random.randint(0, w - 1)
        y = random.randint(0, h - 1)
        v = random.randint(0, 40)
        a = random.randint(10, 60)
        # Draw a single pixel using a tiny 1×1 surface with alpha
        dot = pygame.Surface((1, 1), pygame.SRCALPHA)
        dot.fill((v, v, v, a))
        surface.blit(dot, (x, y))


# ─────────────────────────────────────────────────────────────
#  GLOWING RECTANGLE  (panel borders)
# ─────────────────────────────────────────────────────────────

def draw_glow_rect(
    surface: pygame.Surface,
    rect: pygame.Rect,
    colour,
    width: int = 1,
    glow_radius: int = 6,
    alpha: int = 80,
) -> None:
    """Draw a rectangle with a glowing border."""
    # Outer glow layers
    for i in range(glow_radius, 0, -2):
        glow_surf = pygame.Surface(
            (rect.width + i * 2, rect.height + i * 2), pygame.SRCALPHA
        )
        glow_colour = (*colour[:3], alpha // (glow_radius // 2 - i // 2 + 1))
        pygame.draw.rect(
            glow_surf, glow_colour,
            (0, 0, rect.width + i * 2, rect.height + i * 2),
            1
        )
        surface.blit(glow_surf, (rect.x - i, rect.y - i))

    # Solid border on top
    pygame.draw.rect(surface, colour, rect, width)


# ─────────────────────────────────────────────────────────────
#  HORIZONTAL PROGRESS BAR
# ─────────────────────────────────────────────────────────────

def draw_progress_bar(
    surface: pygame.Surface,
    rect: pygame.Rect,
    progress: float,          # 0.0 – 1.0
    colour=None,
    bg_colour=None,
    glow: bool = True,
) -> None:
    """Draw a cinematic progress bar with optional glow."""
    if colour is None:
        colour = config.CYAN
    if bg_colour is None:
        bg_colour = config.DARK_GREY

    # Background track
    pygame.draw.rect(surface, bg_colour, rect)

    # Filled portion
    if progress > 0:
        fill_rect = pygame.Rect(rect.x, rect.y,
                                int(rect.width * min(progress, 1.0)),
                                rect.height)
        pygame.draw.rect(surface, colour, fill_rect)

        # Leading-edge bright highlight
        tip_x = fill_rect.right - 2
        tip_rect = pygame.Rect(tip_x, rect.y, 2, rect.height)
        pygame.draw.rect(surface, config.WHITE, tip_rect)

    # Border
    if glow:
        draw_glow_rect(surface, rect, colour, width=1, glow_radius=4, alpha=60)
    else:
        pygame.draw.rect(surface, colour, rect, 1)


# ─────────────────────────────────────────────────────────────
#  CORNER BRACKET DECORATION
# ─────────────────────────────────────────────────────────────

def draw_corner_brackets(
    surface: pygame.Surface,
    rect: pygame.Rect,
    colour,
    size: int = 12,
    width: int = 2,
) -> None:
    """Draw four corner L-brackets around a rect — a classic HUD look."""
    x, y, w, h = rect.x, rect.y, rect.width, rect.height
    corners = [
        [(x, y + size), (x, y), (x + size, y)],                         # TL
        [(x + w - size, y), (x + w, y), (x + w, y + size)],             # TR
        [(x, y + h - size), (x, y + h), (x + size, y + h)],             # BL
        [(x + w - size, y + h), (x + w, y + h), (x + w, y + h - size)], # BR
    ]
    for pts in corners:
        pygame.draw.lines(surface, colour, False, pts, width)


# ─────────────────────────────────────────────────────────────
#  LERP HELPERS
# ─────────────────────────────────────────────────────────────

def lerp(a: float, b: float, t: float) -> float:
    """Linear interpolate between a and b by t (0–1)."""
    return a + (b - a) * t


def ease_out(t: float) -> float:
    """Cubic ease-out: fast start, slow finish."""
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def ease_in_out(t: float) -> float:
    """Smooth step."""
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ─────────────────────────────────────────────────────────────
#  COLOUR UTILITIES
# ─────────────────────────────────────────────────────────────

def dim_colour(colour, factor: float):
    """Return colour scaled by factor (0.0–1.0)."""
    return tuple(int(c * factor) for c in colour[:3])


def colour_lerp(a, b, t: float):
    """Interpolate between two RGB colours."""
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def pulse_alpha(time: float, speed: float = 2.0, lo: int = 80, hi: int = 255) -> int:
    """Oscillate between lo and hi using a sine wave."""
    s = (math.sin(time * speed) + 1) / 2   # 0–1
    return int(lo + s * (hi - lo))
