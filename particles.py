"""
particles.py — VOID.OS Ambient Particle System
================================================
Floating particles that drift slowly across the screen to create
a sense of depth and atmosphere. Each particle is a small glowing
dot with its own colour, speed, direction, and lifespan.
"""

import pygame
import random
import math
import config


class Particle:
    """
    A single floating ambient particle.

    Each particle has:
    - A position (x, y) that drifts slowly
    - A velocity (vx, vy) for directional movement
    - A size (radius in pixels)
    - A colour chosen from VOID's palette
    - A lifespan so particles fade in and out gracefully
    """

    # Colour palette for particles — mostly cool/neon tones
    COLOURS = [
        config.CYAN,
        config.CYAN_DIM,
        config.GREEN,
        config.GREEN_DIM,
        (0, 200, 120),
        (0, 180, 200),
        (60, 100, 200),
        (100, 60, 200),
    ]

    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self._reset(spawn=True)

    def _reset(self, spawn: bool = False) -> None:
        """Initialise (or re-initialise) the particle at a random position."""
        # Spawn anywhere on screen initially; respawn from edges later
        if spawn:
            self.x = random.uniform(0, self.w)
            self.y = random.uniform(0, self.h)
        else:
            # Respawn from a random edge to keep particles flowing
            edge = random.choice(["top", "bottom", "left", "right"])
            if edge == "top":
                self.x, self.y = random.uniform(0, self.w), -5
            elif edge == "bottom":
                self.x, self.y = random.uniform(0, self.w), self.h + 5
            elif edge == "left":
                self.x, self.y = -5, random.uniform(0, self.h)
            else:
                self.x, self.y = self.w + 5, random.uniform(0, self.h)

        # Slow drift velocity
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(config.PARTICLE_MIN_SPEED, config.PARTICLE_MAX_SPEED)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed

        self.size   = random.randint(config.PARTICLE_MIN_SIZE, config.PARTICLE_MAX_SIZE)
        self.colour = random.choice(self.COLOURS)

        # Life: 0.0 → 1.0 → 0.0  (fade in, hold, fade out)
        self.life       = 0.0
        self.life_speed = random.uniform(0.002, 0.008)   # how fast it fades in
        self.max_alpha  = random.randint(40, 160)
        self._fading    = False

    def update(self) -> None:
        """Move the particle and advance its lifecycle."""
        self.x += self.vx
        self.y += self.vy

        # Subtle sine wobble for organic feel
        self.x += math.sin(self.life * 8) * 0.1

        if not self._fading:
            self.life = min(1.0, self.life + self.life_speed)
            if self.life >= 1.0:
                self._fading = True
        else:
            self.life = max(0.0, self.life - self.life_speed * 0.5)
            if self.life <= 0.0:
                self._reset(spawn=False)

    def draw(self, surface: pygame.Surface) -> None:
        """Render the particle as a glowing dot."""
        alpha  = int(self.life * self.max_alpha)
        if alpha <= 0:
            return

        ix, iy = int(self.x), int(self.y)

        # Outer glow (larger, transparent)
        glow_size = self.size * 3
        glow_surf = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
        glow_colour = (*self.colour[:3], alpha // 4)
        pygame.draw.circle(glow_surf, glow_colour, (glow_size, glow_size), glow_size)
        surface.blit(glow_surf, (ix - glow_size, iy - glow_size))

        # Core dot
        if self.size <= 1:
            dot = pygame.Surface((2, 2), pygame.SRCALPHA)
            dot.fill((*self.colour[:3], alpha))
            surface.blit(dot, (ix - 1, iy - 1))
        else:
            core_surf = pygame.Surface(
                (self.size * 2 + 1, self.size * 2 + 1), pygame.SRCALPHA
            )
            pygame.draw.circle(
                core_surf, (*self.colour[:3], alpha),
                (self.size, self.size), self.size
            )
            surface.blit(core_surf, (ix - self.size, iy - self.size))


class ParticleSystem:
    """
    Manages a pool of Particle instances.
    Call update() + draw() each frame.
    """

    def __init__(self, width: int, height: int, count: int = None):
        n = count or config.PARTICLE_COUNT
        self.particles = [Particle(width, height) for _ in range(n)]

    def update(self) -> None:
        for p in self.particles:
            p.update()

    def draw(self, surface: pygame.Surface) -> None:
        for p in self.particles:
            p.draw(surface)
