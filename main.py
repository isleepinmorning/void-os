"""
VOID.OS — Cinematic Futuristic Operating System Simulator
==========================================================
A mysterious AI operating system experience built with Python & Pygame.
Designed to feel like something from a sci-fi film.

Author:  VOID Systems Division
Version: 0.1-ALPHA
"""

import pygame
import sys
from void_os import VOIDSystem

def main():
    """Entry point — initialise Pygame and launch VOID.OS"""
    pygame.init()
    pygame.mixer.init()

    # Create the main VOID system and run it
    system = VOIDSystem()
    system.run()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
