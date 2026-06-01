"""
cursor.py — VOID.OS Custom Cursor
===================================
Replaces the system cursor with a futuristic crosshair that
leaves a fading motion trail behind it.
"""

import pygame
import math
import config
import utils


class VoidCursor:
    """
    Custom crosshair cursor with:
    - Outer rotating ring
    - Inner crosshair lines
    - Motion trail (last N positions)
    - Hover pulse when over interactive elements
    """

    TRAIL_LEN = 14      # number of ghost positions to keep

    def __init__(self):
        pygame.mouse.set_visible(False)   # hide the OS cursor

        self._trail: list[tuple[int, int]] = []
        self._angle  = 0.0
        self._pulse  = 0.0              # 0–1 hover pulse

    def update(self, dt: float, pos: tuple, hovering: bool = False) -> None:
        """Advance cursor animations and record trail."""
        self._angle += dt * 60.0        # degrees per second

        # Pulse
        target_pulse = 1.0 if hovering else 0.0
        self._pulse += (target_pulse - self._pulse) * min(1.0, dt * 8)

        # Trail
        self._trail.append(pos)
        if len(self._trail) > self.TRAIL_LEN:
            self._trail.pop(0)

    def draw(self, surface: pygame.Surface, time: float) -> None:
        """Render the cursor at its current position."""
        if not self._trail:
            return

        cx, cy = self._trail[-1]

        # ── Motion trail ─────────────────────────
        for i, (tx, ty) in enumerate(self._trail[:-1]):
            a = int((i / self.TRAIL_LEN) * 50)
            r = 1
            dot = pygame.Surface((r * 2 + 1, r * 2 + 1), pygame.SRCALPHA)
            dot.fill((*config.CYAN, a))
            surface.blit(dot, (tx - r, ty - r))

        # ── Outer rotating ring ───────────────────
        ring_r   = 14 + int(self._pulse * 4)
        ring_a   = int(100 + self._pulse * 80)
        ring_col = utils.colour_lerp(config.CYAN_DIM, config.CYAN, self._pulse)

        # Draw ring as arc segments (4 quarter-arcs with gaps)
        for seg in range(4):
            base_angle = self._angle + seg * 90
            pts = []
            for deg in range(10, 80):
                a_rad = math.radians(base_angle + deg)
                px    = cx + int(math.cos(a_rad) * ring_r)
                py    = cy + int(math.sin(a_rad) * ring_r)
                pts.append((px, py))
            if len(pts) > 1:
                arc_surf = pygame.Surface(
                    (surface.get_width(), surface.get_height()), pygame.SRCALPHA)
                pygame.draw.lines(arc_surf, (*ring_col, ring_a), False, pts, 1)
                surface.blit(arc_surf, (0, 0))

        # ── Inner crosshair ───────────────────────
        cross_size = 6
        gap        = 3
        cross_col  = (*config.CYAN, 200 + int(self._pulse * 55))

        lines = [
            ((cx - cross_size - gap, cy), (cx - gap, cy)),   # left
            ((cx + gap, cy), (cx + cross_size + gap, cy)),   # right
            ((cx, cy - cross_size - gap), (cx, cy - gap)),   # up
            ((cx, cy + gap), (cx, cy + cross_size + gap)),   # down
        ]
        cross_surf = pygame.Surface(
            (surface.get_width(), surface.get_height()), pygame.SRCALPHA)
        for p1, p2 in lines:
            pygame.draw.line(cross_surf, cross_col, p1, p2, 1)
        surface.blit(cross_surf, (0, 0))

        # Centre dot
        dot_r   = 2 if self._pulse < 0.5 else 3
        dot_col = utils.colour_lerp(config.CYAN, config.WHITE, self._pulse)
        dot_surf = pygame.Surface((dot_r * 2 + 1, dot_r * 2 + 1), pygame.SRCALPHA)
        pygame.draw.circle(dot_surf, (*dot_col, 220), (dot_r, dot_r), dot_r)
        surface.blit(dot_surf, (cx - dot_r, cy - dot_r))
