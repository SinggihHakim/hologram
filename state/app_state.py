from enum import Enum, auto
import time

class State(Enum):
    IDLE = auto()
    SCANNING = auto()
    SPAWNING = auto()     # Build-up animation state
    SPAWNED = auto()      # Interactive state
    DESTROYING = auto()   # Destroy/explode animation state

class AppState:
    def __init__(self):
        self.current_state = State.IDLE
        self.scanning_progress = 0.0  # 0.0 to 1.0
        self.scanning_start_time = None
        
        # Build-up / Destroy transition progress (0.0 to 1.0)
        self.transition_progress = 0.0
        self.transition_start_time = None
        
        # Model Catalog: 0 = GLOBE, 1 = PYRAMID, 2 = CYLINDER, 3 = TORUS
        self.hologram_index = 0
        self.model_names = ["EARTH_GLOBE_V1.0", "PYRAMID_ENERGY_V2.1", "REACTOR_CORE_V4.0", "TORUS_SINGULARITY_V3.3"]
        
        # Slide transition variables
        self.slide_progress = 1.0     # 1.0 = transition complete
        self.slide_direction = 0      # -1 = swipe left, 1 = swipe right
        self.prev_hologram_index = 0
        self.slide_start_time = None
        
        # Performance/FPS Tracking
        self.fps = 0.0
        self.last_fps_time = time.time()
        self.frame_count = 0
        
    def update(self, hand_detected, gesture_type=None):
        now = time.time()
        
        # Update slide transition progress
        if self.slide_progress < 1.0 and self.slide_start_time is not None:
            elapsed = now - self.slide_start_time
            self.slide_progress = min(1.0, elapsed / 0.5) # 0.5s slide transition
            
        # State Machine Transitions
        if self.current_state == State.IDLE:
            if hand_detected:
                self.current_state = State.SCANNING
                self.scanning_start_time = now
                self.scanning_progress = 0.0
                
        elif self.current_state == State.SCANNING:
            if not hand_detected:
                self.current_state = State.IDLE
                self.scanning_progress = 0.0
            else:
                elapsed = now - self.scanning_start_time
                self.scanning_progress = min(1.0, elapsed / 1.5) # 1.5s scanning
                
                # Check for spawn command (Peace) after scanning is complete
                if self.scanning_progress >= 1.0 and gesture_type == "PEACE":
                    self.current_state = State.SPAWNING
                    self.transition_start_time = now
                    self.transition_progress = 0.0
                    
        elif self.current_state == State.SPAWNING:
            # Build-up animation (1.0 second)
            elapsed = now - self.transition_start_time
            self.transition_progress = min(1.0, elapsed / 1.0)
            if self.transition_progress >= 1.0:
                self.current_state = State.SPAWNED
                
        elif self.current_state == State.SPAWNED:
            if not hand_detected:
                # Fallback to destroying if hand is lost
                self.current_state = State.DESTROYING
                self.transition_start_time = now
                self.transition_progress = 1.0
            elif gesture_type == "FIST":
                # Close gesture
                self.current_state = State.DESTROYING
                self.transition_start_time = now
                self.transition_progress = 1.0
            elif gesture_type in ["SWIPE_RIGHT", "THUMB_UP", "POINT"]:
                self.next_hologram()
            elif gesture_type in ["SWIPE_LEFT", "THUMB_DOWN"]:
                self.prev_hologram()
                
        elif self.current_state == State.DESTROYING:
            # Destroy animation (0.5 seconds)
            elapsed = now - self.transition_start_time
            self.transition_progress = max(0.0, 1.0 - (elapsed / 0.5))
            if self.transition_progress <= 0.0:
                self.current_state = State.IDLE
                
    def next_hologram(self):
        if self.slide_progress >= 1.0:
            self.prev_hologram_index = self.hologram_index
            self.hologram_index = (self.hologram_index + 1) % len(self.model_names)
            self.slide_direction = 1
            self.slide_progress = 0.0
            self.slide_start_time = time.time()
            
    def prev_hologram(self):
        if self.slide_progress >= 1.0:
            self.prev_hologram_index = self.hologram_index
            self.hologram_index = (self.hologram_index - 1) % len(self.model_names)
            self.slide_direction = -1
            self.slide_progress = 0.0
            self.slide_start_time = time.time()
            
    def update_fps(self):
        self.frame_count += 1
        now = time.time()
        elapsed = now - self.last_fps_time
        if elapsed >= 1.0:
            self.fps = self.frame_count / elapsed
            self.frame_count = 0
            self.last_fps_time = now
            
    def get_current_model_name(self):
        return self.model_names[self.hologram_index]
