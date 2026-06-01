"""
ai_panel.py — VOID.OS AI Assistant Panel
==========================================
A floating holographic panel that displays rotating AI messages,
a pulsing "neural" visualisation ring, and a live status feed.
The panel slowly drifts and breathes to feel alive.
"""

import pygame
import math
import random
import config
import utils


class AIPanel:
    """
    The AXIOM AI assistant widget.
    Shows cryptic messages, a beating visualiser ring, and status.
    Draggable. Closeable.
    """

    def __init__(self, x: int, y: int, width: int = 320, height: int = 260):
        self.rect    = pygame.Rect(x, y, width, height)
        self.visible = True

        # Fonts
        self.font_large = utils.get_font(config.FONT_LARGE, bold=True)
        self.font_med   = utils.get_font(config.FONT_MED)
        self.font_body  = utils.get_font(config.FONT_BODY)
        self.font_small = utils.get_font(config.FONT_SMALL)
        self.font_tiny  = utils.get_font(config.FONT_TINY)

        self.tb_h = 28

        # Message rotation
        self._msg_idx     = 0
        self._display_msg = config.AI_MESSAGES[0]
        self._next_msg_t  = 4.0   # seconds until next message
        self._msg_timer   = 0.0
        self._msg_alpha   = 255   # for cross-fade
        self._msg_fading  = False

        # Neural ring
        self._ring_angle  = 0.0
        self._ring_nodes  = [random.uniform(0, 1) for _ in range(12)]
        self._ring_pulses = [0.0] * 12

        # Drag state
        self._dragging = False
        self._drag_off = (0, 0)

        # Close button
        self._close_rect = pygame.Rect(0, 0, 14, 14)
        self._close_hov  = 0.0

        # Fade in
        self.alpha    = 0
        self._opening = True

        # Status line ticker
        self._status_lines = [
            "NEURAL SYNC: 99.3%",
            "AXIOM DAEMON: ACTIVE",
            "OBSERVER NODES: 47/47",
            "ENCRYPTION: AES-4096",
            "VOID NET: CONNECTED",
        ]
        self._status_idx   = 0
        self._status_timer = 0.0

    # ─────────────────────────────────────────────
    #  UPDATE
    # ─────────────────────────────────────────────

    def update(self, dt: float, mouse_pos: tuple) -> None:
        if not self.visible:
            return

        # Fade in
        if self._opening:
            self.alpha = min(255, self.alpha + int(dt * 350))
            if self.alpha >= 255:
                self._opening = False

        # Message rotation with fade
        self._msg_timer += dt
        if not self._msg_fading and self._msg_timer >= self._next_msg_t:
            self._msg_fading = True
            self._msg_alpha  = 255

        if self._msg_fading:
            self._msg_alpha -= int(dt * 400)
            if self._msg_alpha <= 0:
                self._msg_idx     = (self._msg_idx + 1) % len(config.AI_MESSAGES)
                self._display_msg = config.AI_MESSAGES[self._msg_idx]
                self._msg_fading  = False
                self._msg_alpha   = 0
                self._msg_timer   = 0.0
                self._next_msg_t  = random.uniform(3.0, 6.0)
        elif self._msg_alpha < 255:
            self._msg_alpha = min(255, self._msg_alpha + int(dt * 300))

        # Neural ring animation
        self._ring_angle += dt * 30.0
        for i in range(12):
            self._ring_pulses[i] += dt * random.uniform(1.5, 3.0)
            if random.random() < dt * 0.5:
                self._ring_nodes[i] = random.uniform(0.3, 1.0)

        # Status ticker
        self._status_timer += dt
        if self._status_timer >= 2.2:
            self._status_timer = 0.0
            self._status_idx = (self._status_idx + 1) % len(self._status_lines)

        # Drag
        if self._dragging:
            mx, my = mouse_pos
            dx, dy = self._drag_off
            self.rect.x = mx - dx
            self.rect.y = my - dy

        # Close hover
        self._close_hov += (
            (1.0 if self._close_rect.collidepoint(mouse_pos) else 0.0)
            - self._close_hov
        ) * min(1.0, dt * 12)

    # ─────────────────────────────────────────────
    #  MOUSE EVENTS
    # ─────────────────────────────────────────────

    def on_mouse_down(self, pos: tuple) -> bool:
        if not self.visible:
            return False
        if self._close_rect.collidepoint(pos):
            self.visible = False
            return True
        title_bar = pygame.Rect(self.rect.x, self.rect.y,
                                self.rect.width, self.tb_h)
        if title_bar.collidepoint(pos):
            self._dragging = True
            self._drag_off = (pos[0] - self.rect.x, pos[1] - self.rect.y)
            return True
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

        w, h  = self.rect.width, self.rect.height
        win   = pygame.Surface((w, h), pygame.SRCALPHA)
        win.set_alpha(self.alpha)

        # ── Background ───────────────────────────
        bg = pygame.Surface((w, h), pygame.SRCALPHA)
        bg.fill((4, 6, 16, 215))
        win.blit(bg, (0, 0))

        # ── Title bar ────────────────────────────
        tb = pygame.Surface((w, self.tb_h), pygame.SRCALPHA)
        tb.fill((8, 10, 28, 240))
        win.blit(tb, (0, 0))

        title_font = utils.get_font(config.FONT_TINY, bold=True)
        utils.draw_text(win, "  AXIOM  //  AI ASSISTANT",
                        title_font, config.CYAN,
                        (w // 2, self.tb_h // 2), anchor="center")

        # Close button
        btn_size = 14
        close_x  = w - btn_size - 8
        btn_y    = (self.tb_h - btn_size) // 2
        self._close_rect = pygame.Rect(
            self.rect.x + close_x, self.rect.y + btn_y, btn_size, btn_size)
        close_col = utils.colour_lerp(config.PURPLE_DIM, config.PURPLE, self._close_hov)
        pygame.draw.rect(win, close_col,
                         (close_x, btn_y, btn_size, btn_size), border_radius=2)

        # ── Neural visualiser ring ───────────────
        ring_cx = w // 2
        ring_cy = self.tb_h + 80
        ring_r  = 55
        self._draw_neural_ring(win, ring_cx, ring_cy, ring_r, time)

        # AXIOM label in ring centre
        utils.draw_glow_text(win, "AXIOM", self.font_small, config.CYAN,
                             (ring_cx, ring_cy), glow_radius=6, glow_passes=3,
                             alpha_base=160, anchor="center")
        utils.draw_text(win, "AI CORE", self.font_tiny, config.CYAN_DARK,
                        (ring_cx, ring_cy + 16), anchor="center")

        # ── AI Message ───────────────────────────
        msg_y = self.tb_h + 148
        # Word wrap
        words     = self._display_msg.split()
        line1, line2 = [], []
        for w_word in words:
            test = " ".join(line1 + [w_word])
            if self.font_tiny.size(test)[0] < w - 20:
                line1.append(w_word)
            else:
                line2.append(w_word)

        for i, line_words in enumerate([line1, line2]):
            if line_words:
                utils.draw_text(win, " ".join(line_words),
                                self.font_tiny, config.WHITE_DIM,
                                (w // 2, msg_y + i * 16),
                                anchor="center", alpha=self._msg_alpha)

        # ── Divider ──────────────────────────────
        div_y = h - 44
        pygame.draw.line(win, config.CYAN_DARK, (8, div_y), (w - 8, div_y), 1)

        # ── Status ticker ────────────────────────
        status = self._status_lines[self._status_idx]
        pulse_a = utils.pulse_alpha(time, speed=3.0, lo=100, hi=220)
        utils.draw_text(win, f"▶  {status}", self.font_tiny, config.CYAN,
                        (w // 2, div_y + 8), anchor="center", alpha=pulse_a)

        # Timestamp
        import time as _t
        ts = _t.strftime("%H:%M:%S")
        utils.draw_text(win, ts, self.font_tiny, config.CYAN_DARK,
                        (w // 2, div_y + 24), anchor="center")

        # ── Border ───────────────────────────────
        glow_a = int(abs(math.sin(time * 0.7)) * 40 + 40)
        utils.draw_glow_rect(win, pygame.Rect(0, 0, w, h),
                             config.CYAN, width=1, glow_radius=8, alpha=glow_a)
        utils.draw_corner_brackets(win, pygame.Rect(0, 0, w, h),
                                   config.CYAN_DARK, size=10, width=1)

        surface.blit(win, self.rect.topleft)

    def _draw_neural_ring(self, surf: pygame.Surface,
                          cx: int, cy: int, r: int, time: float) -> None:
        """Draw an animated ring of connected nodes."""
        n     = 12
        nodes = []

        for i in range(n):
            angle   = math.radians(self._ring_angle + i * (360 / n))
            pulse   = 0.85 + math.sin(self._ring_pulses[i]) * 0.15
            nr      = r * pulse
            nx      = cx + int(math.cos(angle) * nr)
            ny      = cy + int(math.sin(angle) * nr)
            nodes.append((nx, ny, self._ring_nodes[i]))

        # Draw connections between adjacent nodes
        for i in range(n):
            ni = nodes[i]
            nj = nodes[(i + 1) % n]
            strength = (ni[2] + nj[2]) / 2
            a        = int(strength * 80)
            line_surf = pygame.Surface((surf.get_width(), surf.get_height()), pygame.SRCALPHA)
            pygame.draw.line(line_surf, (*config.CYAN_DARK, a),
                             (ni[0], ni[1]), (nj[0], nj[1]), 1)
            surf.blit(line_surf, (0, 0))

        # Draw cross connections (skip 2)
        for i in range(n):
            ni = nodes[i]
            nj = nodes[(i + 4) % n]
            a  = int(nodes[i][2] * 25)
            ls = pygame.Surface((surf.get_width(), surf.get_height()), pygame.SRCALPHA)
            pygame.draw.line(ls, (*config.CYAN_DARK, a),
                             (ni[0], ni[1]), (nj[0], nj[1]), 1)
            surf.blit(ls, (0, 0))

        # Draw nodes
        for nx, ny, strength in nodes:
            a        = int(strength * 200)
            node_r   = 2 if strength < 0.7 else 3
            ns       = pygame.Surface((node_r * 4, node_r * 4), pygame.SRCALPHA)
            glow_col = (*config.CYAN, a // 4)
            pygame.draw.circle(ns, glow_col, (node_r * 2, node_r * 2), node_r * 2)
            surf.blit(ns, (nx - node_r * 2, ny - node_r * 2))
            core_col = (*config.CYAN, a)
            cs = pygame.Surface((node_r * 2, node_r * 2), pygame.SRCALPHA)
            pygame.draw.circle(cs, core_col, (node_r, node_r), node_r)
            surf.blit(cs, (nx - node_r, ny - node_r))

        # Outer ring border
        ring_surf = pygame.Surface((r * 2 + 10, r * 2 + 10), pygame.SRCALPHA)
        a = int(abs(math.sin(time * 1.2)) * 40 + 20)
        pygame.draw.circle(ring_surf, (*config.CYAN_DARK, a),
                           (r + 5, r + 5), r, 1)
        surf.blit(ring_surf, (cx - r - 5, cy - r - 5))
