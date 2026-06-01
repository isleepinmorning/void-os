"""
terminal.py — VOID.OS Fake Terminal Window
============================================
A draggable terminal window with:
  - Typewriter-effect command replay
  - Scrolling system log feed
  - Blinking cursor
  - Close / minimise buttons
  - Glow border and corner brackets
"""

import pygame
import random
import time as _time
import config
import utils


class TerminalWindow:
    """
    Floating terminal window.
    Drag by clicking the title bar.
    Close with the [X] button.
    """

    # How fast each character types itself (chars per second)
    TYPE_SPEED = 28

    def __init__(self, x: int, y: int, width: int = 560, height: int = 340):
        self.rect   = pygame.Rect(x, y, width, height)
        self.visible = True
        self.minimised = False

        # Fonts
        self.font_body  = utils.get_font(config.FONT_BODY)
        self.font_small = utils.get_font(config.FONT_SMALL)
        self.font_tiny  = utils.get_font(config.FONT_TINY)

        # Title bar height
        self.tb_h = 28

        # Drag state
        self._dragging  = False
        self._drag_off  = (0, 0)

        # Terminal content
        self._lines: list[tuple[str, str, tuple]] = []
        # Each line = (prefix, text, colour)

        # Replay the scripted history with typewriter effect
        self._history_idx  = 0
        self._current_line = ""
        self._type_buf     = ""      # chars still to type
        self._type_timer   = 0.0
        self._line_pause   = 0.0    # pause between lines

        # Live scrolling log at the bottom
        self._log_lines: list[str] = []
        self._log_timer = 0.0
        self._log_interval = 1.8

        # Cursor blink
        self._cursor_visible = True
        self._cursor_timer   = 0.0

        # Close / minimise button rects (updated in draw)
        self._close_rect = pygame.Rect(0, 0, 14, 14)
        self._min_rect   = pygame.Rect(0, 0, 14, 14)

        # Hover state for buttons
        self._close_hov = 0.0
        self._min_hov   = 0.0

        # Window alpha (for smooth open/close)
        self.alpha = 0
        self._opening = True

    # ─────────────────────────────────────────────
    #  UPDATE
    # ─────────────────────────────────────────────

    def update(self, dt: float, mouse_pos: tuple) -> None:
        if not self.visible:
            return

        # Open fade-in
        if self._opening:
            self.alpha = min(255, self.alpha + int(dt * 400))
            if self.alpha >= 255:
                self._opening = False

        if self.minimised:
            return

        # Cursor blink
        self._cursor_timer += dt
        if self._cursor_timer >= 0.5:
            self._cursor_timer   = 0.0
            self._cursor_visible = not self._cursor_visible

        # Typewriter replay
        self._update_typewriter(dt)

        # Rolling log feed
        self._log_timer += dt
        if self._log_timer >= self._log_interval:
            self._log_timer = 0.0
            self._log_interval = random.uniform(0.8, 2.5)
            self._log_lines.append(random.choice(config.SYSTEM_LOGS))
            if len(self._log_lines) > 5:
                self._log_lines.pop(0)

        # Drag
        if self._dragging:
            mx, my = mouse_pos
            dx, dy = self._drag_off
            self.rect.x = mx - dx
            self.rect.y = my - dy

        # Button hover
        self._close_hov += (
            (1.0 if self._close_rect.collidepoint(mouse_pos) else 0.0)
            - self._close_hov
        ) * min(1.0, dt * 12)
        self._min_hov += (
            (1.0 if self._min_rect.collidepoint(mouse_pos) else 0.0)
            - self._min_hov
        ) * min(1.0, dt * 12)

    def _update_typewriter(self, dt: float) -> None:
        """Drip-feed characters from the scripted terminal history."""
        # Pause between lines
        if self._line_pause > 0:
            self._line_pause -= dt
            return

        if self._type_buf:
            # Type next character
            self._type_timer += dt
            chars_due = int(self._type_timer * self.TYPE_SPEED)
            if chars_due > 0:
                self._type_timer -= chars_due / self.TYPE_SPEED
                for _ in range(chars_due):
                    if self._type_buf:
                        self._current_line += self._type_buf[0]
                        self._type_buf = self._type_buf[1:]
            return

        # Commit current line and advance to next
        if self._current_line or self._history_idx > 0:
            # commit
            pass

        if self._history_idx < len(config.TERMINAL_HISTORY):
            prefix, text = config.TERMINAL_HISTORY[self._history_idx]
            self._history_idx += 1

            # Determine colour
            if prefix:
                col = config.GREEN
            elif text.startswith("  ["):
                col = config.CYAN_DIM
            elif "%" in text or "GB" in text:
                col = config.AMBER
            else:
                col = config.WHITE_DIM

            # Commit previous line first
            if self._current_line is not None and self._history_idx > 1:
                pass   # already handled below

            self._lines.append((prefix, self._current_line, config.WHITE_DIM))
            self._current_line = ""
            self._type_buf     = text
            self._line_col     = col
            self._line_prefix  = prefix
            self._line_pause   = random.uniform(0.05, 0.3) if prefix else 0.0
        else:
            # Done — just keep blinking cursor
            pass

    # ─────────────────────────────────────────────
    #  MOUSE EVENTS
    # ─────────────────────────────────────────────

    def on_mouse_down(self, pos: tuple) -> bool:
        """Returns True if this window consumed the click."""
        if not self.visible:
            return False

        # Close button
        if self._close_rect.collidepoint(pos):
            self.visible = False
            return True

        # Minimise button
        if self._min_rect.collidepoint(pos):
            self.minimised = not self.minimised
            return True

        # Title bar drag
        title_bar = pygame.Rect(self.rect.x, self.rect.y, self.rect.width, self.tb_h)
        if title_bar.collidepoint(pos):
            self._dragging = True
            self._drag_off = (pos[0] - self.rect.x, pos[1] - self.rect.y)
            return True

        # Body (consume but don't drag)
        if self.rect.collidepoint(pos):
            return True

        return False

    def on_mouse_up(self) -> None:
        self._dragging = False

    # ─────────────────────────────────────────────
    #  DRAW
    # ─────────────────────────────────────────────

    def draw(self, surface: pygame.Surface, time: float) -> None:
        if not self.visible:
            return

        win_surf = pygame.Surface(
            (self.rect.width, self.rect.height if not self.minimised else self.tb_h),
            pygame.SRCALPHA
        )
        win_surf.set_alpha(self.alpha)

        w = self.rect.width
        h = self.rect.height if not self.minimised else self.tb_h

        # ── Window background ────────────────────
        bg = pygame.Surface((w, h), pygame.SRCALPHA)
        bg.fill((4, 10, 8, 220))
        win_surf.blit(bg, (0, 0))

        # ── Title bar ────────────────────────────
        tb_surf = pygame.Surface((w, self.tb_h), pygame.SRCALPHA)
        tb_surf.fill((8, 20, 14, 240))
        win_surf.blit(tb_surf, (0, 0))

        # Title text
        title_font = utils.get_font(config.FONT_TINY, bold=True)
        utils.draw_text(win_surf, "  VOID TERMINAL  //  axiom@void:~",
                        title_font, config.GREEN,
                        (w // 2, self.tb_h // 2), anchor="center")

        # Close / minimise buttons
        btn_size = 14
        close_x  = w - btn_size - 8
        min_x    = close_x - btn_size - 6
        btn_y    = (self.tb_h - btn_size) // 2

        # Store absolute rects for hit-testing
        self._close_rect = pygame.Rect(
            self.rect.x + close_x, self.rect.y + btn_y, btn_size, btn_size)
        self._min_rect   = pygame.Rect(
            self.rect.x + min_x,   self.rect.y + btn_y, btn_size, btn_size)

        # Draw buttons onto win_surf (local coords)
        close_col = utils.colour_lerp(config.RED_DIM, config.RED, self._close_hov)
        min_col   = utils.colour_lerp(config.AMBER_DIM, config.AMBER, self._min_hov)
        pygame.draw.rect(win_surf, close_col,
                         (close_x, btn_y, btn_size, btn_size), border_radius=2)
        pygame.draw.rect(win_surf, min_col,
                         (min_x,   btn_y, btn_size, btn_size), border_radius=2)

        if not self.minimised:
            self._draw_body(win_surf, time, w, h)

        # ── Border ───────────────────────────────
        border_col = utils.colour_lerp(config.CYAN_DARK, config.GREEN_DIM,
                                       abs(math.sin(time * 0.5)) * 0.3)
        utils.draw_glow_rect(win_surf,
                             pygame.Rect(0, 0, w, h),
                             border_col, width=1, glow_radius=6, alpha=60)
        utils.draw_corner_brackets(win_surf,
                                   pygame.Rect(0, 0, w, h),
                                   config.GREEN_DIM, size=10, width=1)

        surface.blit(win_surf, self.rect.topleft)

    def _draw_body(self, surf: pygame.Surface, time: float,
                   w: int, h: int) -> None:
        """Draw terminal content inside the window."""
        body_y    = self.tb_h + 6
        body_h    = h - self.tb_h - 70   # leave room for log section
        line_h    = 16
        max_lines = body_h // line_h

        # Show the most recent committed lines + current typing line
        committed = self._lines[-(max_lines - 1):]
        for i, (prefix, text, col) in enumerate(committed):
            y = body_y + i * line_h
            if prefix:
                utils.draw_text(surf, prefix, self.font_tiny, config.GREEN, (10, y))
                utils.draw_text(surf, text,   self.font_tiny, col, (10 + 145, y))
            else:
                utils.draw_text(surf, text,   self.font_tiny, col, (14, y))

        # Current typing line
        cur_y = body_y + len(committed) * line_h
        if hasattr(self, '_line_prefix') and self._line_prefix:
            utils.draw_text(surf, self._line_prefix, self.font_tiny,
                            config.GREEN, (10, cur_y))
            utils.draw_text(surf, self._current_line, self.font_tiny,
                            config.WHITE_DIM, (10 + 145, cur_y))
            # Cursor after current text
            cx = 10 + 145 + self.font_tiny.size(self._current_line)[0]
            if self._cursor_visible:
                pygame.draw.rect(surf, config.GREEN, (cx, cur_y + 1, 8, 13))
        else:
            utils.draw_text(surf, self._current_line, self.font_tiny,
                            config.WHITE_DIM, (14, cur_y))
            cx = 14 + self.font_tiny.size(self._current_line)[0]
            if self._cursor_visible:
                pygame.draw.rect(surf, config.GREEN, (cx, cur_y + 1, 8, 13))

        # ── Divider + live log ──────────────────
        log_y = h - 68
        pygame.draw.line(surf, config.CYAN_DARK, (8, log_y), (w - 8, log_y), 1)
        utils.draw_text(surf, "LIVE SYS LOG", self.font_tiny, config.CYAN_DARK,
                        (10, log_y + 4))

        for i, log in enumerate(self._log_lines):
            a = 100 + i * 30
            utils.draw_text(surf, log, self.font_tiny, config.CYAN_DIM,
                            (10, log_y + 18 + i * 13), alpha=min(255, a))


# ── need math for colour_lerp in draw ────────────
import math
