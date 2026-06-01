# VOID.OS — Cinematic Futuristic Operating System Simulator
### Built with Python & Pygame

---

```
██╗   ██╗ ██████╗ ██╗██████╗       ██████╗ ███████╗
██║   ██║██╔═══██╗██║██╔══██╗     ██╔═══██╗██╔════╝
██║   ██║██║   ██║██║██║  ██║     ██║   ██║███████╗
╚██╗ ██╔╝██║   ██║██║██║  ██║     ██║   ██║╚════██║
 ╚████╔╝ ╚██████╔╝██║██████╔╝     ╚██████╔╝███████║
  ╚═══╝   ╚═════╝ ╚═╝╚═════╝       ╚═════╝ ╚══════╝
                         v0.1-ALPHA // AXIOM NET
```

---

## What is VOID.OS?

VOID.OS is a **cinematic fake operating system** — a fully immersive
sci-fi UI experience that runs in Python using Pygame. It feels like
the hacker interface from a cyberpunk film.

---

## Features

| Feature | Description |
|---|---|
| **Boot Sequence** | 3-phase cinematic startup with glitch, loading bar, and logo hold |
| **Animated Desktop** | Scrolling grid, holographic corner HUDs, real-time clock |
| **Particle System** | 120 floating ambient particles with glow and trail effects |
| **Terminal Window** | Typewriter-replay terminal with live system log feed |
| **AI Panel (AXIOM)** | Rotating neural ring, cryptic message rotation |
| **System Monitor** | Live waveform graphs, fake process table, temperature gauges |
| **Custom Cursor** | Crosshair with rotating ring, motion trail, hover pulse |
| **Scanlines + Grain** | CRT scanline overlay and per-frame film noise |
| **Taskbar** | Animated hover buttons that open/close windows |
| **Notifications** | Toast banners for system events |

---

## Setup

### 1. Install Python
Download from https://python.org — version 3.10 or newer recommended.

### 2. Install Pygame
```bash
pip install pygame
```

### 3. Run VOID.OS
```bash
cd VOID_OS
python main.py
```

---

## Controls

| Key / Action | Effect |
|---|---|
| `ESC` | Quit VOID.OS |
| `F11` | Toggle fullscreen |
| `T` | Open / reopen Terminal window |
| `A` | Open / reopen AXIOM AI panel |
| `M` | Open / reopen System Monitor |
| **Click taskbar** | Open corresponding window |
| **Drag title bar** | Move any window |
| **Click [X]** | Close a window |
| **Click [_]** | Minimise Terminal |

---

## File Structure

```
VOID_OS/
├── main.py             ← Entry point — run this
├── void_os.py          ← Main system orchestrator / game loop
├── config.py           ← All colours, constants, cryptic text content
├── utils.py            ← Rendering helpers: glow, scanlines, noise, fonts
├── boot_screen.py      ← 3-phase boot animation
├── desktop.py          ← Desktop layer: grid, clock, taskbar, stat panels
├── particles.py        ← Ambient floating particle system
├── terminal.py         ← Draggable terminal window
├── ai_panel.py         ← AXIOM AI assistant panel
├── monitor_window.py   ← System monitor with waveform graphs
├── cursor.py           ← Custom crosshair cursor with trail
└── README.md           ← This file
```

---

## Customisation Tips

### Change colours
Edit `config.py` → the COLOUR PALETTE section.
Every colour is defined once and referenced everywhere.

### Add more AI messages
Edit `config.py` → `AI_MESSAGES` list.
They rotate automatically with a cross-fade.

### Add more terminal commands
Edit `config.py` → `TERMINAL_HISTORY` list.
Format: `("prompt", "command text")`

### Make it fullscreen
Edit `config.py` → Set `FULLSCREEN = True`

### Change particle count / speed
Edit `config.py` → PARTICLE SYSTEM section.

---

## Performance Tips

- If you get low FPS, reduce `PARTICLE_COUNT` in `config.py`
- Reduce `intensity` in `draw_noise()` calls in `void_os.py`
- Run at a lower resolution by editing `WIDTH, HEIGHT` in `config.py`

---

*"VOID SEES EVERYTHING."*

— AXIOM AI CORE, v0.1-ALPHA
