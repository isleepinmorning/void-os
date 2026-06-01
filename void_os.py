"""
void_os.py — VOID.OS Main System Orchestrator
===============================================
This is the heart of VOID.OS. It:
  1. Creates the Pygame window
  2. Runs the boot sequence
  3. Transitions to the desktop
  4. Manages all windows, particles, cursor, and events
  5. Keeps the main game loop ticking at a steady FPS

Think of this as the "kernel" of the simulation.
"""

import pygame
import sys
import math
import time as _time

import config
import utils
from boot_screen    import BootScreen
from desktop        import Desktop
from particles      import ParticleSystem
from terminal       import TerminalWindow
from ai_panel       import AIPanel
from monitor_window import MonitorWindow
from cursor         import VoidCursor


# ─────────────────────────────────────────────────────────────
#  STATE CONSTANTS
# ─────────────────────────────────────────────────────────────
STATE_BOOT    = "boot"
STATE_DESKTOP = "desktop"


class VOIDSystem:
    """
    Top-level system class.
    Instantiate once, then call run() to start the simulation.
    """

    def __init__(self):
        # ── Window setup ─────────────────────────
        if config.FULLSCREEN:
            flags        = pygame.FULLSCREEN | pygame.HWSURFACE | pygame.DOUBLEBUF
            self.screen  = pygame.display.set_mode((0, 0), flags)
            info         = pygame.display.Info()
            self.W, self.H = info.current_w, info.current_h
        else:
            self.W, self.H = config.WIDTH, config.HEIGHT
            self.screen    = pygame.display.set_mode(
                (self.W, self.H), pygame.RESIZABLE)

        pygame.display.set_caption(config.TITLE)

        # ── Clock ────────────────────────────────
        self.clock       = pygame.time.Clock()
        self.state       = STATE_BOOT
        self.run_time    = 0.0          # seconds since launch
        self.desk_time   = 0.0          # seconds since desktop opened

        # ── Subsystems ───────────────────────────
        self.boot        = BootScreen(self.W, self.H)
        self.desktop     = Desktop(self.W, self.H)
        self.particles   = ParticleSystem(self.W, self.H)
        self.cursor      = VoidCursor()

        # Windows (created on desktop entry)
        self.terminal    = None
        self.ai_panel    = None
        self.monitor     = None

        # Notification banner
        self._notif_msg    = ""
        self._notif_timer  = 0.0
        self._notif_alpha  = 0

    # ─────────────────────────────────────────────
    #  MAIN LOOP
    # ─────────────────────────────────────────────

    def run(self) -> None:
        """Start the main event / render loop."""
        while True:
            dt = self.clock.tick(config.FPS) / 1000.0
            dt = min(dt, 0.05)     # clamp to prevent spiral-of-death

            self.run_time += dt
            events = pygame.event.get()

            for event in events:
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN:
                    self._on_key(event)
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self._on_click(event.pos, event.button)
                if event.type == pygame.MOUSEBUTTONUP:
                    self._on_mouse_up()

            mouse_pos = pygame.mouse.get_pos()
            self._update(dt, mouse_pos)
            self._draw(mouse_pos)

            pygame.display.flip()

    # ─────────────────────────────────────────────
    #  UPDATE
    # ─────────────────────────────────────────────

    def _update(self, dt: float, mouse_pos: tuple) -> None:
        if self.state == STATE_BOOT:
            done = self.boot.update(dt)
            if done:
                self._enter_desktop()

        elif self.state == STATE_DESKTOP:
            self.desk_time += dt
            self.desktop.update(dt, mouse_pos)
            self.particles.update()

            if self.terminal:
                self.terminal.update(dt, mouse_pos)
            if self.ai_panel:
                self.ai_panel.update(dt, mouse_pos)
            if self.monitor:
                self.monitor.update(dt, mouse_pos)

            # Notification fade
            if self._notif_timer > 0:
                self._notif_timer -= dt
                if self._notif_timer > 0.5:
                    self._notif_alpha = min(220, self._notif_alpha + int(dt * 500))
                else:
                    self._notif_alpha = max(0, self._notif_alpha - int(dt * 400))

            # Check if hovering over anything interactive
            hovering = self._is_hovering(mouse_pos)
            self.cursor.update(dt, mouse_pos, hovering)

    def _is_hovering(self, pos: tuple) -> bool:
        """Return True if the cursor is over any interactive element."""
        btn = self.desktop.get_clicked_button(pos)
        if btn:
            return True
        for win in [self.terminal, self.ai_panel, self.monitor]:
            if win and win.visible and win.rect.collidepoint(pos):
                return True
        return False

    # ─────────────────────────────────────────────
    #  DRAW
    # ─────────────────────────────────────────────

    def _draw(self, mouse_pos: tuple) -> None:
        t = self.run_time

        if self.state == STATE_BOOT:
            self.boot.draw(self.screen, t)

        elif self.state == STATE_DESKTOP:
            # 1. Desktop base (background + grid + taskbar)
            self.desktop.draw(self.screen, t)

            # 2. Particles (atmospheric background)
            self.particles.draw(self.screen)

            # 3. Windows (ordered back → front)
            if self.monitor:
                self.monitor.draw(self.screen, t)
            if self.terminal:
                self.terminal.draw(self.screen, t)
            if self.ai_panel:
                self.ai_panel.draw(self.screen, t)

            # 4. Global overlays
            utils.draw_scanlines(self.screen)
            utils.draw_noise(self.screen, intensity=2)

            # 5. Notification banner
            if self._notif_alpha > 0:
                self._draw_notification(self.screen, t)

            # 6. Custom cursor (always on top)
            self.cursor.draw(self.screen, t)

    def _draw_notification(self, surface: pygame.Surface, time: float) -> None:
        """Toast notification at the top-centre of the screen."""
        font  = utils.get_font(config.FONT_SMALL)
        tw, _ = font.size(self._notif_msg)
        pad   = 16
        nw    = tw + pad * 2
        nh    = 32
        nx    = self.W // 2 - nw // 2
        ny    = 12

        notif = pygame.Surface((nw, nh), pygame.SRCALPHA)
        notif.fill((4, 20, 14, 200))
        border_col = (*config.GREEN, self._notif_alpha)
        pygame.draw.rect(notif, border_col, (0, 0, nw, nh), 1)
        utils.draw_text(notif, self._notif_msg, font, config.GREEN,
                        (nw // 2, nh // 2), anchor="center",
                        alpha=self._notif_alpha)
        notif.set_alpha(self._notif_alpha)
        surface.blit(notif, (nx, ny))

    # ─────────────────────────────────────────────
    #  EVENTS
    # ─────────────────────────────────────────────

    def _on_key(self, event: pygame.event.Event) -> None:
        if event.key == pygame.K_ESCAPE:
            pygame.quit()
            sys.exit()
        if event.key == pygame.K_F11:
            # Toggle fullscreen
            pygame.display.toggle_fullscreen()
        if self.state == STATE_DESKTOP:
            if event.key == pygame.K_t:
                self._open_terminal()
            if event.key == pygame.K_a:
                self._open_ai_panel()
            if event.key == pygame.K_m:
                self._open_monitor()

    def _on_click(self, pos: tuple, button: int) -> None:
        if self.state != STATE_DESKTOP:
            return

        # Pass to windows first (front → back)
        for win in [self.ai_panel, self.terminal, self.monitor]:
            if win and win.on_mouse_down(pos):
                return

        # Taskbar buttons
        label = self.desktop.get_clicked_button(pos)
        if label:
            self._handle_taskbar(label)

    def _on_mouse_up(self) -> None:
        for win in [self.terminal, self.ai_panel, self.monitor]:
            if win:
                win.on_mouse_up()

    # ─────────────────────────────────────────────
    #  STATE TRANSITIONS
    # ─────────────────────────────────────────────

    def _enter_desktop(self) -> None:
        """Transition from boot to desktop and open default windows."""
        self.state = STATE_DESKTOP

        # Spawn default windows
        margin = 20
        self.terminal = TerminalWindow(
            margin, self.H // 2 - 170, 560, 340)
        self.ai_panel = AIPanel(
            self.W - 340 - margin, self.H // 2 - 130, 320, 260)
        self.monitor  = MonitorWindow(
            self.W // 2 - 240, margin + 50, 480, 360)

        self._notify("VOID.OS READY  //  WELCOME BACK, OPERATOR")

    # ─────────────────────────────────────────────
    #  TASKBAR ACTIONS
    # ─────────────────────────────────────────────

    def _handle_taskbar(self, label: str) -> None:
        actions = {
            "TERMINAL": self._open_terminal,
            "MONITOR":  self._open_monitor,
            "AXIOM":    self._open_ai_panel,
            "FILES":    lambda: self._notify("FILES  //  ACCESS DENIED — ENCRYPTED"),
            "NETWORK":  lambda: self._notify("NETWORK  //  SHADOW ROUTE ACTIVE  //  ENCRYPTED"),
        }
        if label in actions:
            actions[label]()

    def _open_terminal(self) -> None:
        if self.terminal and self.terminal.visible:
            self._notify("TERMINAL ALREADY RUNNING")
        else:
            margin = 20
            self.terminal = TerminalWindow(
                margin, self.H // 2 - 170, 560, 340)
            self._notify("TERMINAL OPENED")

    def _open_ai_panel(self) -> None:
        if self.ai_panel and self.ai_panel.visible:
            self._notify("AXIOM AI ALREADY ACTIVE")
        else:
            margin = 20
            self.ai_panel = AIPanel(
                self.W - 340 - margin, self.H // 2 - 130, 320, 260)
            self._notify("AXIOM AI PANEL OPENED")

    def _open_monitor(self) -> None:
        if self.monitor and self.monitor.visible:
            self._notify("MONITOR ALREADY ACTIVE")
        else:
            margin = 20
            self.monitor = MonitorWindow(
                self.W // 2 - 240, margin + 50, 480, 360)
            self._notify("SYSTEM MONITOR OPENED")

    # ─────────────────────────────────────────────
    #  HELPERS
    # ─────────────────────────────────────────────

    def _notify(self, msg: str, duration: float = 2.5) -> None:
        """Show a brief notification banner."""
        self._notif_msg   = msg
        self._notif_timer = duration
        self._notif_alpha = 0
