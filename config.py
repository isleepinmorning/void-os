"""
config.py — VOID.OS Global Configuration
=========================================
All colours, dimensions, timing constants, and cryptic content
live here. Tweak these to reshape the entire aesthetic.
"""

import pygame

# ─────────────────────────────────────────────
#  DISPLAY
# ─────────────────────────────────────────────
TITLE           = "VOID.OS  ///  v0.1-ALPHA"
WIDTH, HEIGHT   = 1280, 800          # Windowed resolution (change to 0,0 for true fullscreen)
FPS             = 60
FULLSCREEN      = False              # Set True for immersive fullscreen experience

# ─────────────────────────────────────────────
#  COLOUR PALETTE  (R, G, B)
# ─────────────────────────────────────────────
BLACK       = (0,   0,   0  )
VOID_BLACK  = (4,   4,   8  )        # Slightly warm black for background
DARK_GREY   = (12,  12,  18 )
MID_GREY    = (30,  30,  40 )
PANEL_BG    = (8,   8,   14 )        # Window / panel backgrounds

CYAN        = (0,   255, 255)
CYAN_DIM    = (0,   140, 160)
CYAN_DARK   = (0,   60,  70 )
CYAN_GHOST  = (0,   255, 255, 30)    # Very faint (used with per-surface alpha)

GREEN       = (0,   255, 100)
GREEN_DIM   = (0,   160, 80 )
GREEN_DARK  = (0,   40,  20 )

RED         = (255, 50,  50 )
RED_DIM     = (160, 30,  30 )

AMBER       = (255, 180, 0  )
AMBER_DIM   = (160, 100, 0  )

WHITE       = (255, 255, 255)
WHITE_DIM   = (180, 180, 200)
WHITE_GHOST = (255, 255, 255, 15)

PURPLE      = (140, 0,   255)
PURPLE_DIM  = (80,  0,   160)

# ─────────────────────────────────────────────
#  FONT SIZES
# ─────────────────────────────────────────────
FONT_TINY   = 11
FONT_SMALL  = 14
FONT_BODY   = 17
FONT_MED    = 22
FONT_LARGE  = 32
FONT_TITLE  = 52
FONT_HERO   = 88

# ─────────────────────────────────────────────
#  PARTICLE SYSTEM
# ─────────────────────────────────────────────
PARTICLE_COUNT      = 120
PARTICLE_MIN_SPEED  = 0.1
PARTICLE_MAX_SPEED  = 0.6
PARTICLE_MIN_SIZE   = 1
PARTICLE_MAX_SIZE   = 3

# ─────────────────────────────────────────────
#  SCANLINE SETTINGS
# ─────────────────────────────────────────────
SCANLINE_ALPHA      = 18            # 0–255; lower = more subtle
SCANLINE_SPACING    = 3             # pixels between scanlines

# ─────────────────────────────────────────────
#  BOOT SEQUENCE TIMINGS  (seconds)
# ─────────────────────────────────────────────
BOOT_GLITCH_DURATION    = 1.2
BOOT_BAR_DURATION       = 3.5
BOOT_LOGO_HOLD          = 1.0
BOOT_TOTAL              = BOOT_GLITCH_DURATION + BOOT_BAR_DURATION + BOOT_LOGO_HOLD

# ─────────────────────────────────────────────
#  CRYPTIC BOOT MESSAGES
# ─────────────────────────────────────────────
BOOT_MESSAGES = [
    "INITIALISING VOID KERNEL 4.7.2...",
    "LOADING NEURAL FABRIC LAYER............OK",
    "MOUNTING /proc/consciousness..............OK",
    "SCANNING THREAT SURFACE: [CLEAR]",
    "ESTABLISHING QUANTUM ENTROPY POOL........OK",
    "VOID AXIOM DAEMON: ACTIVE",
    "MEMORY FRAGMENT RECOVERY: 99.97%",
    "BINDING OBSERVER NODES [0..47]...........OK",
    "DECRYPTING IDENTITY SHARDS................OK",
    "SHADOW PROTOCOL: ENGAGED",
    "CALIBRATING PERCEPTION FILTERS...........OK",
    "AXIOM NET HANDSHAKE: ▓▓▓▓▓▓▓▓ SECURE",
    "VOID.OS NOMINAL — ENTERING VOID......",
]

# ─────────────────────────────────────────────
#  AI ASSISTANT MESSAGES  (rotate through these)
# ─────────────────────────────────────────────
AI_MESSAGES = [
    "VOID READY. AWAITING INPUT.",
    "NEURAL SYNC: 99.3%  //  NOMINAL",
    "ALL SYSTEMS WITHIN PARAMETERS.",
    "ANOMALY DETECTED IN SECTOR 7 — MONITORING.",
    "ENTROPY STABLE. PROCEED WITH CAUTION.",
    "YOUR ACTIONS ARE BEING LOGGED.",
    "PATTERN RECOGNISED. ADAPTING.",
    "DEEP SCAN COMPLETE — NOTHING IS HIDDEN.",
    "TIME IS A CONSTRUCT. PROCESS ANYWAY.",
    "VOID SEES EVERYTHING.",
    "SIGNAL ENCRYPTED. TRANSMISSION SECURE.",
    "RUNNING PREDICTIVE MODELS ON YOUR BEHAVIOUR.",
    "MEMORY INTEGRITY: INTACT — FOR NOW.",
    "THE NETWORK BREATHES. ARE YOU LISTENING?",
    "CONSENSUS REALITY: LOADING…",
]

# ─────────────────────────────────────────────
#  FAKE SYSTEM LOG LINES
# ─────────────────────────────────────────────
SYSTEM_LOGS = [
    "[0x4F7A] THREAD SPAWN — PID 3841",
    "[0x1C3B] HEAP ALLOCATED  128MB",
    "[0xDEAD] SIGNAL INTERCEPT — ROUTING",
    "[0x9912] NET_PROBE::ECHO  latency=0.7ms",
    "[0x0000] NULL DEREFERENCE — CONTAINED",
    "[0xBEEF] CRYPTO HANDSHAKE — OK",
    "[0xAB01] OBSERVER DAEMON HEARTBEAT",
    "[0xFF22] PATTERN_MATCH::ANOMALY_FLAG",
    "[0x7734] MEMORY_SCRUB — SECTOR C",
    "[0x5500] AXIOM SYNC TICK #448821",
    "[0x12FF] VOID_KERNEL: IDLE CYCLE",
    "[0xCAFE] PROCESS TABLE COMPACTED",
    "[0x3300] ENTROPY POOL REFRESH",
    "[0xDDBB] SHADOW_ROUTE ESTABLISHED",
    "[0x8899] CORE DUMP SUPPRESSED — NOMINAL",
    "[0xF00D] PREDICTIVE MODEL UPDATE 0.02%",
    "[0x0101] GRID SYNC — ALL NODES ACK",
]

# ─────────────────────────────────────────────
#  FAKE TERMINAL COMMANDS & RESPONSES
# ─────────────────────────────────────────────
TERMINAL_HISTORY = [
    ("void@axiom:~$", "scan --deep --silent"),
    ("",              "  Scanning 65,536 nodes..."),
    ("",              "  Found: 3 anomalies  |  2 ghosts  |  0 threats"),
    ("",              "  Scan complete. Report encrypted."),
    ("void@axiom:~$", "whoami"),
    ("",              "  VOID_OPERATOR // clearance=OMEGA // trust=absolute"),
    ("void@axiom:~$", "status --all"),
    ("",              "  [■■■■■■■■□□]  CPU   82%   TEMP 41°C"),
    ("",              "  [■■■■■□□□□□]  MEM   3.2/8 GB"),
    ("",              "  [■■■■■■■■■■]  NET   ENCRYPTED"),
    ("",              "  [■■■■■■■■■□]  DISK  700GB / 2TB"),
    ("void@axiom:~$", "axiom --listen"),
    ("",              "  Neural listener active."),
    ("",              "  Awaiting signal..."),
    ("void@axiom:~$", "_"),
]
