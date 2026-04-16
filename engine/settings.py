# ============================================================
#  engine/settings.py
#  Constantes globais da engine — altere aqui para configurar
#  o jogo inteiro sem tocar nos módulos individuais.
# ============================================================

# --- Tile ---
TILE_SIZE: int = 32          # Tamanho do tile em pixels nativos

# --- Display ---
SCREEN_W: int = 480          # Largura da superfície nativa (px) → 15 tiles
SCREEN_H: int = 270          # Altura da superfície nativa (px)  → 8.4 tiles
SCALE: int = 2               # Multiplicador de escala inteira (sem blur)
                             # Janela padrão: 960 x 540

# --- Loop ---
FPS: int = 60

# --- Janela ---
WINDOW_TITLE: str = "PyGame Engine"

# --- Câmera ---
CAMERA_LERP: float = 0.10    # Suavização do follow (0=parado, 1=instantâneo)

# --- Áudio ---
AUDIO_FREQUENCY: int = 44100
AUDIO_SIZE: int = -16
AUDIO_CHANNELS: int = 2
AUDIO_BUFFER: int = 512

# --- Cores de debug/UI ---
COLOR_DEBUG_TEXT: tuple = (255, 255, 255)
COLOR_DEBUG_BG: tuple = (0, 0, 0)
