"""
boot_screen.py — VOID.OS Boot / Loading Screen
================================================
Cinematic multi-phase startup sequence:
  Phase 0 — Glitch / static intro
  Phase 1 — Progress bar + rolling boot log messages
  Phase 2 — VOID logo hold + fade to desktop
"""

import pygame
import random
import math
import config
import utils


class BootScreen:
    """
    Drives the full boot animation.
    Returns True from update() when boot is complete.
    """

    def __init__(self, width: int, height: int):
        self.w  = width
        self.h  = height
        self.cx = width  // 2
        self.cy = height // 2

        # Fonts
        self.font_hero   = utils.get_font(config.FONT_HERO,  bold=True)
        self.font_title  = utils.get_font(config.FONT_TITLE, bold=True)
        self.font_large  = utils.get_font(config.FONT_LARGE, bold=True)
        self.font_med    = utils.get_font(config.FONT_MED)
        self.font_body   = utils.get_font(config.FONT_BODY)
        self.font_small  = utils.get_font(config.FONT_SMALL)
        self.font_tiny   = utils.get_font(config.FONT_TINY)

        # Phase tracking
        self.phase          = 0          # 0=glitch  1=loading  2=logo-hold
        self.phase_timer    = 0.0
        self.done           = False

        # Loading bar
        self.progress       = 0.0        # 0.0 → 1.0
        self.log_index      = 0          # which boot message to show next
        self.visible_logs   = []         # lines currently displayed

        # Glitch effect state
        self._glitch_slices: list = []
        self._glitch_timer  = 0.0
        self._next_glitch   = 0.0

        # Alpha for fade-out at end
        self.fade_alpha     = 0          # 0 = transparent overlay
        self._fading_out    = False

        # Scanline flicker accumulator
        self._scan_offset   = 0

    # ────────────────────────────────────────────────
    #  UPDATE
    # ────────────────────────────────────────────────

    def update(self, dt: float) -> bool:
        """
        Advance the boot animation by dt seconds.
        Returns True when the boot sequence is fully complete.
        """
        self.phase_timer += dt

        if self.phase == 0:
            self._update_glitch(dt)
            if self.phase_timer >= config.BOOT_GLITCH_DURATION:
                self.phase       = 1
                self.phase_timer = 0.0

        elif self.phase == 1:
            self._update_loading(dt)
            if self.phase_timer >= config.BOOT_BAR_DURATION:
                self.phase       = 2
                self.phase_timer = 0.0
                self.progress    = 1.0
                self.visible_logs = list(config.BOOT_MESSAGES)   # show all

        elif self.phase == 2:
            # Short logo hold then fade out
            if self.phase_timer >= config.BOOT_LOGO_HOLD:
                self._fading_out = True

            if self._fading_out:
                self.fade_alpha = min(
                    255,
                    int((self.phase_timer - config.BOOT_LOGO_HOLD) / 0.8 * 255)
                )
                if self.fade_alpha >= 255:
                    self.done = True

        return self.done

    def _update_glitch(self, dt: float) -> None:
        """Generate random horizontal glitch slices."""
        self._glitch_timer += dt
        if self._glitch_timer >= self._next_glitch:
            self._glitch_timer = 0.0
            self._next_glitch  = random.uniform(0.04, 0.15)
            # Create 3–8 random horizontal slices
            self._glitch_slices = []
            for _ in range(random.randint(3, 8)):
                y      = random.randint(0, self.h)
                h      = random.randint(2, 30)
                offset = random.randint(-60, 60)
                colour = random.choice([config.CYAN, config.GREEN, config.RED,
                                        config.WHITE])
                self._glitch_slices.append((y, h, offset, colour))

    def _update_loading(self, dt: float) -> None:
        """Advance the loading bar and drip-feed log lines."""
        t = self.phase_timer / config.BOOT_BAR_DURATION
        self.progress = utils.ease_in_out(t)

        # Unlock the next log message proportionally
        target_idx = int(self.progress * len(config.BOOT_MESSAGES))
        while self.log_index < target_idx and self.log_index < len(config.BOOT_MESSAGES):
            self.visible_logs.append(config.BOOT_MESSAGES[self.log_index])
            self.log_index += 1

    # ────────────────────────────────────────────────
    #  DRAW
    # ────────────────────────────────────────────────

    def draw(self, surface: pygame.Surface, time: float) -> None:
        """Render the current boot phase."""
        surface.fill(config.VOID_BLACK)

        if self.phase == 0:
            self._draw_glitch_phase(surface, time)
        elif self.phase == 1:
            self._draw_loading_phase(surface, time)
        elif self.phase == 2:
            self._draw_logo_phase(surface, time)

        # Always draw scanlines for that CRT feel
        utils.draw_scanlines(surface)
        utils.draw_noise(surface, intensity=3)

        # Fade-to-black overlay
        if self._fading_out and self.fade_alpha > 0:
            fade_surf = pygame.Surface((self.w, self.h))
            fade_surf.fill(config.BLACK)
            fade_surf.set_alpha(self.fade_alpha)
            surface.blit(fade_surf, (0, 0))

    # ── Phase 0: Glitch ───────────────────────────

    def _draw_glitch_phase(self, surface: pygame.Surface, time: float) -> None:
        """Flickering static and displaced lines."""
        # Background static / noise
        for _ in range(500):
            x = random.randint(0, self.w)
            y = random.randint(0, self.h)
            c = random.randint(0, 80)
            dot = pygame.Surface((2, 1), pygame.SRCALPHA)
            dot.fill((c, c, c, random.randint(20, 120)))
            surface.blit(dot, (x, y))

        # Glitch slices — displaced coloured bars
        for (gy, gh, goffset, gcol) in self._glitch_slices:
            slice_surf = pygame.Surface((self.w, gh), pygame.SRCALPHA)
            a = random.randint(40, 140)
            slice_surf.fill((*gcol[:3], a))
            surface.blit(slice_surf, (goffset, gy))

        # Central dim VOID text (barely visible through static)
        alpha = int(abs(math.sin(time * 6)) * 80)
        if alpha > 10:
            utils.draw_glow_text(
                surface, "V O I D", self.font_hero, config.CYAN_DIM,
                (self.cx, self.cy), glow_radius=4,
                glow_passes=2, alpha_base=alpha, anchor="center"
            )

        # Flickering hex junk text
        for i in range(6):
            y = random.randint(0, self.h)
            junk = "".join(random.choice("0123456789ABCDEF :/[]_") for _ in range(32))
            utils.draw_text(
                surface, junk, self.font_tiny,
                (random.randint(0, 40), random.randint(60, 120), random.randint(0, 60)),
                (random.randint(0, self.w // 2), y),
                alpha=random.randint(30, 100)
            )

    # ── Phase 1: Loading ──────────────────────────

    def _draw_loading_phase(self, surface: pygame.Surface, time: float) -> None:
        """Progress bar, boot log, and VOID branding."""

        # ── Large logo ──────────────────────────────
        utils.draw_glow_text(
            surface, "VOID", self.font_hero, config.CYAN,
            (self.cx, self.h * 0.22), glow_radius=20, glow_passes=5,
            alpha_base=180, anchor="center"
        )
        utils.draw_glow_text(
            surface, "O P E R A T I N G   S Y S T E M", self.font_small, config.CYAN_DIM,
            (self.cx, self.h * 0.22 + 70), glow_radius=4, glow_passes=2,
            alpha_base=100, anchor="center"
        )

        # ── Version + timestamp ─────────────────────
        ver_txt = f"v0.1-ALPHA  //  KERNEL 4.7.2  //  BUILD {int(time * 1000) % 99999:05d}"
        utils.draw_text(
            surface, ver_txt, self.font_tiny, config.CYAN_DARK,
            (self.cx, self.h * 0.22 + 90), anchor="center"
        )

        # ── Boot log window ─────────────────────────
        log_x   = self.w * 0.18
        log_y   = self.h * 0.40
        log_w   = self.w * 0.64
        log_h   = self.h * 0.28
        log_rect = pygame.Rect(log_x, log_y, log_w, log_h)

        # Log background
        log_bg = pygame.Surface((int(log_w), int(log_h)), pygame.SRCALPHA)
        log_bg.fill((0, 10, 6, 120))
        surface.blit(log_bg, (int(log_x), int(log_y)))
        utils.draw_corner_brackets(surface, log_rect, config.CYAN_DARK, size=10)
        pygame.draw.rect(surface, config.CYAN_DARK, log_rect, 1)

        # Log lines — show the most recent that fit
        max_lines = 10
        show_lines = self.visible_logs[-max_lines:]
        for i, line in enumerate(show_lines):
            a = 255 if i < len(show_lines) - 1 else utils.pulse_alpha(time, speed=4)
            col = config.GREEN if line.endswith("OK") else config.WHITE_DIM
            utils.draw_text(
                surface, line, self.font_tiny, col,
                (int(log_x + 10), int(log_y + 8 + i * 16)),
                alpha=a
            )

        # ── Progress bar ────────────────────────────
        bar_x = log_x
        bar_y = log_y + log_h + 14
        bar_w = log_w
        bar_h = 6
        bar_rect = pygame.Rect(int(bar_x), int(bar_y), int(bar_w), bar_h)
        utils.draw_progress_bar(surface, bar_rect, self.progress, config.CYAN)

        # Percentage label
        pct = f"{int(self.progress * 100):3d}%"
        utils.draw_glow_text(
            surface, pct, self.font_small, config.CYAN,
            (int(bar_x + bar_w + 10), int(bar_y - 2)),
            glow_radius=4, glow_passes=2, alpha_base=140
        )

        # ── Status row ──────────────────────────────
        status_y = bar_y + 22
        dots_count = int(time * 3) % 4
        status_txt = "LOADING" + "." * dots_count + " " * (3 - dots_count)
        utils.draw_text(
            surface, status_txt, self.font_tiny, config.CYAN_DIM,
            (int(bar_x), int(status_y))
        )
        utils.draw_text(
            surface, f"PID {random.randint(1000, 9999)}", self.font_tiny, config.DARK_GREY,
            (int(bar_x + bar_w), int(status_y)), anchor="topright"
        )

        # ── Decorative horizontal lines ─────────────
        for off in [0.38, 0.80]:
            y_line = int(self.h * off)
            line_surf = pygame.Surface((self.w, 1), pygame.SRCALPHA)
            for x in range(self.w):
                a_val = int(abs(math.sin(x * 0.01 + time * 0.5)) * 30)
                line_surf.set_at((x, 0), (*config.CYAN_DARK, a_val))
            surface.blit(line_surf, (0, y_line))

    # ── Phase 2: Logo hold ───────────────────────

    def _draw_logo_phase(self, surface: pygame.Surface, time: float) -> None:
        """Full-screen VOID logo before transition."""
        # Subtle breathing glow
        glow_r = 18 + int(math.sin(time * 2) * 4)
        utils.draw_glow_text(
            surface, "V O I D", self.font_hero, config.CYAN,
            (self.cx, self.cy - 30), glow_radius=glow_r, glow_passes=6,
            alpha_base=200, anchor="center"
        )
        utils.draw_glow_text(
            surface, "O P E R A T I N G   S Y S T E M", self.font_med, config.CYAN_DIM,
            (self.cx, self.cy + 50), glow_radius=8, glow_passes=3,
            alpha_base=120, anchor="center"
        )
        utils.draw_text(
            surface, "INITIALISATION COMPLETE", self.font_small, config.GREEN,
            (self.cx, self.cy + 90), anchor="center"
        )

        # Horizontal accent lines
        for offset in [-120, 120]:
            alpha_line = utils.pulse_alpha(time, speed=1.5, lo=20, hi=80)
            line_surf = pygame.Surface((400, 1), pygame.SRCALPHA)
            line_surf.fill((*config.CYAN_DARK, alpha_line))
            surface.blit(line_surf, (self.cx - 200, self.cy + offset))
