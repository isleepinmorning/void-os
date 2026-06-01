"""
monitor_window.py — VOID.OS System Monitor Window
===================================================
A draggable window showing animated CPU / MEM / NET
waveform graphs, process table, and temperature gauges.
"""

import pygame
import math
import random
import config
import utils


class MonitorWindow:
    """Live system monitor with waveform graphs and fake process table."""

    def __init__(self, x: int, y: int, width: int = 480, height: int = 360):
        self.rect    = pygame.Rect(x, y, width, height)
        self.visible = True

        self.font_tiny  = utils.get_font(config.FONT_TINY)
        self.font_small = utils.get_font(config.FONT_SMALL)
        self.font_med   = utils.get_font(config.FONT_MED, bold=True)

        self.tb_h = 28

        # Waveform history buffers (last N samples)
        self._buf_len = 80
        self._cpu_buf  = [random.uniform(20, 60) for _ in range(self._buf_len)]
        self._mem_buf  = [random.uniform(35, 55) for _ in range(self._buf_len)]
        self._net_buf  = [random.uniform(0, 30)  for _ in range(self._buf_len)]
        self._sample_t = 0.0
        self._sample_interval = 0.12

        # Fake process table
        self._processes = self._gen_processes()
        self._proc_timer = 0.0

        # Drag / close
        self._dragging  = False
        self._drag_off  = (0, 0)
        self._close_rect = pygame.Rect(0, 0, 14, 14)
        self._close_hov  = 0.0

        # Temp gauges (fake)
        self._temps = {"CPU": 41.0, "GPU": 55.0, "SYS": 38.0}
        self._temp_t = 0.0

        # Fade in
        self.alpha    = 0
        self._opening = True

    def _gen_processes(self) -> list:
        names = ["void_kernel", "axiom_daemon", "netprobe", "shadow_route",
                 "entropy_pool", "observer[0]", "observer[1]", "crypto_srv",
                 "memscanner", "grid_sync"]
        procs = []
        for name in names:
            procs.append({
                "pid":  random.randint(100, 9999),
                "name": name,
                "cpu":  random.uniform(0.1, 18.0),
                "mem":  random.uniform(10, 400),
            })
        return sorted(procs, key=lambda p: -p["cpu"])

    # ─────────────────────────────────────────────
    #  UPDATE
    # ─────────────────────────────────────────────

    def update(self, dt: float, mouse_pos: tuple) -> None:
        if not self.visible:
            return

        if self._opening:
            self.alpha = min(255, self.alpha + int(dt * 400))
            if self.alpha >= 255:
                self._opening = False

        # Sample new data
        self._sample_t += dt
        if self._sample_t >= self._sample_interval:
            self._sample_t = 0.0
            self._cpu_buf.append(max(5, min(95,
                self._cpu_buf[-1] + random.uniform(-6, 6))))
            self._mem_buf.append(max(20, min(85,
                self._mem_buf[-1] + random.uniform(-2, 2))))
            self._net_buf.append(max(0, min(100,
                self._net_buf[-1] + random.uniform(-10, 10))))
            if len(self._cpu_buf) > self._buf_len:
                self._cpu_buf.pop(0)
                self._mem_buf.pop(0)
                self._net_buf.pop(0)

        # Update fake process CPU drift
        self._proc_timer += dt
        if self._proc_timer >= 1.0:
            self._proc_timer = 0.0
            for p in self._processes:
                p["cpu"] = max(0.0, min(99.0, p["cpu"] + random.uniform(-2, 2)))
            self._processes.sort(key=lambda p: -p["cpu"])

        # Update fake temps
        self._temp_t += dt
        if self._temp_t >= 0.8:
            self._temp_t = 0.0
            for k in self._temps:
                self._temps[k] = max(30, min(85,
                    self._temps[k] + random.uniform(-0.5, 0.5)))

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
        tb = pygame.Rect(self.rect.x, self.rect.y,
                         self.rect.width, self.tb_h)
        if tb.collidepoint(pos):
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

        w, h = self.rect.width, self.rect.height
        win  = pygame.Surface((w, h), pygame.SRCALPHA)
        win.set_alpha(self.alpha)

        # Background
        bg = pygame.Surface((w, h), pygame.SRCALPHA)
        bg.fill((4, 8, 6, 220))
        win.blit(bg, (0, 0))

        # Title bar
        tb = pygame.Surface((w, self.tb_h), pygame.SRCALPHA)
        tb.fill((6, 14, 10, 240))
        win.blit(tb, (0, 0))

        tf = utils.get_font(config.FONT_TINY, bold=True)
        utils.draw_text(win, "  SYS MONITOR  //  VOID DIAGNOSTICS",
                        tf, config.GREEN,
                        (w // 2, self.tb_h // 2), anchor="center")

        # Close button
        btn_size = 14
        cx_b = w - btn_size - 8
        by_b = (self.tb_h - btn_size) // 2
        self._close_rect = pygame.Rect(
            self.rect.x + cx_b, self.rect.y + by_b, btn_size, btn_size)
        pygame.draw.rect(win,
            utils.colour_lerp(config.RED_DIM, config.RED, self._close_hov),
            (cx_b, by_b, btn_size, btn_size), border_radius=2)

        # Layout constants
        pad    = 10
        body_y = self.tb_h + pad
        col_w  = (w - pad * 3) // 2      # two columns

        # ── Left column: waveform graphs ─────────
        graph_h = 55
        graphs  = [
            ("CPU %",  self._cpu_buf,  config.CYAN),
            ("MEM %",  self._mem_buf,  config.GREEN),
            ("NET %",  self._net_buf,  config.AMBER),
        ]
        for i, (label, buf, col) in enumerate(graphs):
            gy = body_y + i * (graph_h + 10)
            self._draw_waveform(win, pad, gy, col_w, graph_h,
                                buf, col, label, time)

        # ── Right column: processes + temps ──────
        rx = pad * 2 + col_w
        self._draw_processes(win, rx, body_y, col_w, 200)
        self._draw_temps(win, rx, body_y + 210, col_w, time)

        # ── Border ───────────────────────────────
        utils.draw_glow_rect(win, pygame.Rect(0, 0, w, h),
                             config.GREEN_DIM, width=1, glow_radius=6, alpha=50)
        utils.draw_corner_brackets(win, pygame.Rect(0, 0, w, h),
                                   config.GREEN_DARK, size=10, width=1)

        surface.blit(win, self.rect.topleft)

    def _draw_waveform(self, surf, x, y, w, h,
                       buf, colour, label, time) -> None:
        """Draw a filled waveform graph."""
        # Background
        bg = pygame.Surface((w, h), pygame.SRCALPHA)
        bg.fill((0, 10, 6, 140))
        surf.blit(bg, (x, y))
        pygame.draw.rect(surf, config.DARK_GREY,
                         (x, y, w, h), 1)

        if len(buf) < 2:
            return

        # Scale points
        max_val = 100.0
        pts = []
        for i, v in enumerate(buf):
            px = x + int(i * (w - 1) / (len(buf) - 1))
            py = y + h - int((v / max_val) * (h - 4)) - 2
            pts.append((px, py))

        # Filled area
        if len(pts) >= 2:
            fill_pts = [pts[0]] + pts + [(pts[-1][0], y + h), (pts[0][0], y + h)]
            fill_surf = pygame.Surface((w + x * 2, h + y * 2), pygame.SRCALPHA)
            try:
                adj = [(p[0] - x, p[1] - y) for p in fill_pts]
                col_fill = (*colour[:3], 25)
                pygame.draw.polygon(fill_surf, col_fill, adj)
                surf.blit(fill_surf, (x, y))
            except Exception:
                pass

            # Line
            pygame.draw.lines(surf, colour, False, pts, 1)

            # Leading dot
            last = pts[-1]
            dot = pygame.Surface((6, 6), pygame.SRCALPHA)
            pygame.draw.circle(dot, (*colour, 220), (3, 3), 3)
            surf.blit(dot, (last[0] - 3, last[1] - 3))

        # Label + current value
        cur_val = buf[-1] if buf else 0
        utils.draw_text(surf, label, self.font_tiny, colour, (x + 4, y + 3))
        utils.draw_text(surf, f"{cur_val:.1f}%", self.font_tiny, colour,
                        (x + w - 4, y + 3), anchor="topright")

    def _draw_processes(self, surf, x, y, w, h) -> None:
        """Fake process table."""
        utils.draw_text(surf, "PROCESSES", self.font_tiny,
                        config.CYAN_DIM, (x, y))
        pygame.draw.line(surf, config.CYAN_DARK,
                         (x, y + 14), (x + w, y + 14), 1)

        headers = ["PID", "NAME", "CPU%", "MEM"]
        col_xs  = [x, x + 36, x + w - 70, x + w - 32]
        for i, hdr in enumerate(headers):
            utils.draw_text(surf, hdr, self.font_tiny, config.CYAN_DARK,
                            (col_xs[i], y + 17))

        for row, proc in enumerate(self._processes[:9]):
            ry = y + 30 + row * 18
            if ry + 14 > y + h:
                break
            bright = row == 0   # highlight top process
            col    = config.GREEN if bright else config.WHITE_DIM
            utils.draw_text(surf, str(proc["pid"]),  self.font_tiny, col, (col_xs[0], ry))
            utils.draw_text(surf, proc["name"][:10], self.font_tiny, col, (col_xs[1], ry))
            utils.draw_text(surf, f'{proc["cpu"]:.1f}', self.font_tiny, col, (col_xs[2], ry))
            utils.draw_text(surf, f'{proc["mem"]:.0f}M', self.font_tiny, col, (col_xs[3], ry))

    def _draw_temps(self, surf, x, y, w, time) -> None:
        """Temperature gauges."""
        utils.draw_text(surf, "TEMPERATURES", self.font_tiny,
                        config.AMBER, (x, y))
        pygame.draw.line(surf, config.AMBER_DIM,
                         (x, y + 14), (x + w, y + 14), 1)

        for i, (label, temp) in enumerate(self._temps.items()):
            ty   = y + 20 + i * 26
            col  = config.GREEN if temp < 50 else \
                   config.AMBER if temp < 70 else config.RED
            utils.draw_text(surf, label, self.font_tiny, col, (x, ty + 4))
            bar  = pygame.Rect(x + 34, ty + 6, w - 60, 8)
            utils.draw_progress_bar(surf, bar, temp / 100.0, col, glow=False)
            utils.draw_text(surf, f"{temp:.0f}°C", self.font_tiny, col,
                            (x + w, ty + 4), anchor="topright")
