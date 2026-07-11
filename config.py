# Configuration parameters for JARVIS Hologram Application

# Window settings
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
WINDOW_TITLE = "iseng iseng aja"
TARGET_FPS = 60

# Camera settings
CAMERA_INDEX = 0
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720

# Rendering settings
BACKGROUND_COLOR = (0.02, 0.02, 0.05, 1.0) # Deep dark space blue
HOLOGRAM_COLOR = (0.0, 0.8, 1.0, 0.8)       # Cyan/blue hologram
GLOW_COLOR = (0.0, 0.5, 1.0, 0.3)

# Gesture & Tracking settings
SMOOTHING_FACTOR = 0.25  # Lower value = smoother but more lag (EMA)
PINCH_THRESHOLD = 0.05   # Distance threshold for pinch gesture (normalized)
FIST_THRESHOLD = 0.08    # Distance threshold for fist gesture (fingers to palm)
PEACE_THRESHOLD = 0.1       # Peace gesture threshold
DEBOUNCE_COOLDOWN = 1.0  # Cooldown time in seconds for discrete gestures
