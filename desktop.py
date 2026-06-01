"""
desktop.py — VOID.OS Desktop Environment
==========================================
The main desktop layer: animated background grid, taskbar,
system stat panels, clock, and holographic decorations.
All elements pulse, flicker, and breathe to feel alive.
"""

import pygame
import math
import random
import time as _time
import config
import utils


class Desktop:
    """
    Renders the persistent desktop layer that sits behind all windows.
    Includes: animated grid, taskbar, clock, CPU/MEM stats, corner HUD.
    """

    def __init__(self, width: int, height: int):
        self.w  = width
        self.h  = height
        self.cx = width  // 2
        self.cy = height // 2

        # Fonts
        self.font_hero  = utils.get_font(config.FONT_HERO,  bold=True)
        self.font_large = utils.get_font(config.FONT_LARGE, bold=True)
        self.font_med   = utils.get_font(config.FONT_MED,   bold=True)
        self.font_body  = utils.get_font(config.FONT_BODY)
        self.font_small = utils.get_font(config.FONT_SMALL)
        self.font_tiny  = utils.get_font(config.FONT_TINY)

        # Fake system stats that drift slowly
        self._cpu   = 38.0
        self._mem   = 44.0
        self._net   = 12.0
        self._disk  = 62.0
        self._stat_timer = 0.0

        # Grid animation
        self._grid_offset = 0.0

        # Taskbar button hover states  {label: hover_t (0–1)}
        self._taskbar_buttons = ["TERMINAL", "MONITOR", "AXIOM", "FILES", "NETWORK"]
        self._tb_hover: dict  = {k: 0.0 for k in self._taskbar_buttons}

        # Corner decoration rotation
        self._corner_angle = 0.0

        # Fade-in on first show
        self.alpha   = 0
        self._fading = True

    # ─────────────────────────────────────────────
    #  UPDATE
    # ─────────────────────────────────────────────

    def update(self, dt: float, mouse_pos: tuple) -> None:
        """Advance all animated desktop elements."""

        # Fade-in
        if self._fading:
            self.alpha = min(255, self.alpha + int(dt * 300))
            if self.alpha >= 255:
                self._fading = False

        # Animate grid scroll
        self._grid_offset += dt * 12.0
        if self._grid_offset > 40:
            self._grid_offset -= 40

        # Corner spinner
        self._corner_angle += dt * 25.0

        # Drift fake stats every 1.5 s
        self._stat_timer += dt
        if self._stat_timer >= 1.5:
            self._stat_timer = 0.0
            self._cpu  = max(5,  min(95,  self._cpu  + random.uniform(-5, 5)))
            self._mem  = max(20, min(85,  self._mem  + random.uniform(-2, 2)))
            self._net  = max(1,  min(99,  self._net  + random.uniform(-8, 8)))
            self._disk = max(50, min(80,  self._disk + random.uniform(-0.2, 0.2)))

        # Update taskbar button hover
        tb_rects = self._get_taskbar_rects()
        for label, rect in zip(self._taskbar_buttons, tb_rects):
            hovering = rect.collidepoint(mouse_pos)
            target   = 1.0 if hovering else 0.0
            self._tb_hover[label] += (target - self._tb_hover[label]) * min(1.0, dt * 10)

    # ─────────────────────────────────────────────
    #  DRAW
    # ─────────────────────────────────────────────

    def draw(self, surface: pygame.Surface, time: float) -> None:
        """Render the full desktop layer."""
        # Base background
        surface.fill(config.VOID_BLACK)

        self._draw_grid(surface, time)
        self._draw_corner_hud(surface, time)
        self._draw_stat_panels(surface, time)
        self._draw_clock(surface, time)
        self._draw_taskbar(surface, time)
        self._draw_watermark(surface, time)

        # Fade-in overlay
        if self._fading or self.alpha < 255:
            fade = pygame.Surface((self.w, self.h))
            fade.fill(config.BLACK)
            fade.set_alpha(255 - self.alpha)
            surface.blit(fade, (0, 0))

    # ── Animated perspective grid ─────────────────

    def _draw_grid(self, surface: pygame.Surface, time: float) -> None:
        """Scrolling faint grid for depth/cyberpunk atmosphere."""
        grid_surf = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        spacing = 40
        base_alpha = 12

        # Vertical lines
        for x in range(0, self.w + spacing, spacing):
            a = base_alpha + int(math.sin(x * 0.05 + time * 0.3) * 4)
            pygame.draw.line(grid_surf, (*config.CYAN_DARK, max(0, a)),
                             (x, 0), (x, self.h))

        # Horizontal lines — scrolling slowly downward
        offset = int(self._grid_offset) % spacing
        for y in range(-spacing + offset, self.h + spacing, spacing):
            dist_from_center = abs(y - self.h // 2)
            a = max(0, base_alpha - int(dist_from_center * 0.02))
            pygame.draw.line(grid_surf, (*config.CYAN_DARK, a),
                             (0, y), (self.w, y))

        surface.blit(grid_surf, (0, 0))

        # Central focal glow — subtle radial gradient feel
        glow = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        for r in range(300, 0, -50):
            a = max(0, 6 - (300 - r) // 50)
            pygame.draw.circle(glow, (*config.CYAN_DARK, a),
                               (self.cx, self.cy), r)
        surface.blit(glow, (0, 0))

    # ── Corner HUD decorations ────────────────────

    def _draw_corner_hud(self, surface: pygame.Surface, time: float) -> None:
        """Rotating bracket decorations in all four corners."""
        size   = 60
        margin = 20
        colour = config.CYAN_DARK
        corners = [
            (margin,          margin),
            (self.w - margin, margin),
            (margin,          self.h - margin),
            (self.w - margin, self.h - margin),
        ]
        for cx, cy in corners:
            # Rotating ring
            ring_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            angle_r = math.radians(self._corner_angle)
            for i in range(4):
                a_off = i * math.pi / 2 + angle_r
                x1 = size + int(math.cos(a_off) * size * 0.6)
                y1 = size + int(math.sin(a_off) * size * 0.6)
                x2 = size + int(math.cos(a_off + 0.4) * size * 0.6)
                y2 = size + int(math.sin(a_off + 0.4) * size * 0.6)
                pygame.draw.line(ring_surf, (*colour, 60), (x1, y1), (x2, y2), 1)
            surface.blit(ring_surf, (cx - size, cy - size))

            # Static L-brackets
            b = 14
            th = 2
            pygame.draw.lines(surface, colour, False,
                               [(cx - b, cy), (cx, cy), (cx, cy - b)], th)

    # ── System stat panels ────────────────────────

    def _draw_stat_panels(self, surface: pygame.Surface, time: float) -> None:
        """Four compact stat bars in the top-right corner."""
        panel_x = self.w - 220
        panel_y = 20
        panel_w = 200
        panel_h = 130

        bg = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        bg.fill((4, 8, 12, 180))
        surface.blit(bg, (panel_x, panel_y))

        rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)
        utils.draw_corner_brackets(surface, rect, config.CYAN_DARK, size=8)
        pygame.draw.rect(surface, config.CYAN_DARK, rect, 1)

        stats = [
            ("CPU",  self._cpu,  config.CYAN),
            ("MEM",  self._mem,  config.GREEN),
            ("NET",  self._net,  config.AMBER),
            ("DISK", self._disk, config.PURPLE_DIM),
        ]

        header_y = panel_y + 8
        utils.draw_text(surface, "SYS MONITOR", self.font_tiny, config.CYAN_DIM,
                        (panel_x + panel_w // 2, header_y), anchor="center")
        pygame.draw.line(surface, config.CYAN_DARK,
                         (panel_x + 8, header_y + 14),
                         (panel_x + panel_w - 8, header_y + 14), 1)

        for i, (label, val, col) in enumerate(stats):
            row_y = panel_y + 30 + i * 24
            utils.draw_text(surface, label, self.font_tiny, col,
                            (panel_x + 8, row_y + 3))
            bar_rect = pygame.Rect(panel_x + 38, row_y + 5, 110, 7)
            utils.draw_progress_bar(surface, bar_rect, val / 100.0, col,
                                    glow=False)
            utils.draw_text(surface, f"{val:4.1f}%", self.font_tiny, col,
                            (panel_x + panel_w - 8, row_y + 3), anchor="topright")

    # ── Clock panel ───────────────────────────────

    def _draw_clock(self, surface: pygame.Surface, time: float) -> None:
        """Real-time clock in top-left with date and uptime."""
        now      = _time.localtime()
        hh       = f"{now.tm_hour:02d}"
        mm       = f"{now.tm_min:02d}"
        ss       = f"{now.tm_sec:02d}"
        # Colon blink
        sep      = ":" if int(time * 2) % 2 == 0 else " "
        time_str = f"{hh}{sep}{mm}{sep}{ss}"
        date_str = f"{now.tm_year}-{now.tm_mon:02d}-{now.tm_mday:02d}"
        uptime   = f"UPTIME  {int(time // 3600):02d}:{int((time % 3600) // 60):02d}:{int(time % 60):02d}"

        cx = 20
        cy = 20
        utils.draw_glow_text(surface, time_str, self.font_large, config.CYAN,
                             (cx, cy), glow_radius=8, glow_passes=3,
                             alpha_base=150)
        utils.draw_text(surface, date_str, self.font_tiny, config.CYAN_DIM,
                        (cx, cy + 40))
        utils.draw_text(surface, uptime, self.font_tiny, config.CYAN_DARK,
                        (cx, cy + 56))

    # ── Taskbar ───────────────────────────────────

    def _get_taskbar_rects(self) -> list:
        """Return Rect for each taskbar button (consistent across update+draw)."""
        tb_h      = 36
        tb_y      = self.h - tb_h - 6
        btn_w     = 110
        total_w   = len(self._taskbar_buttons) * (btn_w + 8) - 8
        start_x   = self.cx - total_w // 2
        rects = []
        for i in range(len(self._taskbar_buttons)):
            x = start_x + i * (btn_w + 8)
            rects.append(pygame.Rect(x, tb_y, btn_w, tb_h))
        return rects

    def _draw_taskbar(self, surface: pygame.Surface, time: float) -> None:
        """Bottom-centered taskbar with glowing hover buttons."""
        tb_h  = 36
        tb_y  = self.h - tb_h - 6
        rects = self._get_taskbar_rects()

        # Background strip
        strip = pygame.Surface((self.w, tb_h + 12), pygame.SRCALPHA)
        strip.fill((4, 8, 12, 160))
        surface.blit(strip, (0, tb_y - 6))
        pygame.draw.line(surface, config.CYAN_DARK,
                         (0, tb_y - 6), (self.w, tb_y - 6), 1)

        for label, rect in zip(self._taskbar_buttons, rects):
            hov = self._tb_hover[label]

            # Filled background darkens on hover
            bg_col = utils.colour_lerp(config.DARK_GREY, config.CYAN_DARK, hov)
            bg_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            bg_surf.fill((*bg_col, 180))
            surface.blit(bg_surf, rect.topleft)

            # Border glow on hover
            border_col = utils.colour_lerp(config.CYAN_DARK, config.CYAN, hov)
            utils.draw_glow_rect(surface, rect, border_col, width=1,
                                 glow_radius=int(4 + hov * 6), alpha=int(40 + hov * 80))

            # Label text
            txt_col = utils.colour_lerp(config.CYAN_DIM, config.CYAN, hov)
            utils.draw_text(surface, label, self.font_tiny, txt_col,
                            rect.center, anchor="center")

            # Active dot indicator
            dot_col = utils.colour_lerp(config.CYAN_DARK, config.GREEN, hov)
            dot_y   = rect.bottom - 4
            dot_surf = pygame.Surface((6, 3), pygame.SRCALPHA)
            dot_surf.fill((*dot_col, int(80 + hov * 175)))
            surface.blit(dot_surf, (rect.centerx - 3, dot_y))

    # ── Subtle watermark ──────────────────────────

    def _draw_watermark(self, surface: pygame.Surface, time: float) -> None:
        """Very faint VOID.OS watermark in bottom-left."""
        a = int(math.sin(time * 0.3) * 8 + 18)
        utils.draw_text(surface, "VOID.OS  //  v0.1-ALPHA  //  AXIOM NET",
                        self.font_tiny, config.CYAN,
                        (8, self.h - 18), alpha=a)

    # ── Public: taskbar button clicked? ──────────

    def get_clicked_button(self, mouse_pos: tuple) -> str | None:
        """Return the label of a clicked taskbar button, or None."""
        rects = self._get_taskbar_rects()
        for label, rect in zip(self._taskbar_buttons, rects):
            if rect.collidepoint(mouse_pos):
                return label
        return None
