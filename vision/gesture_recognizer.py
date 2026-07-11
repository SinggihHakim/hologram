import numpy as np
import time
from collections import deque
import config

class GestureRecognizer:
    def __init__(self):
        # Debouncing discrete events (spawn, close, next, prev)
        self.last_event_time = 0.0
        
        # History of wrist X positions for swipe detection: list of (timestamp, x_coord)
        self.wrist_history = deque(maxlen=25)
        
    def get_distance(self, p1, p2):
        return np.linalg.norm(p1 - p2)
        
    def detect_gesture(self, landmarks):
        if landmarks is None:
            return "NONE", {}
            
        now = time.time()
        wrist = landmarks[0]
        
        # Append to wrist history for swipe detection
        self.wrist_history.append((now, wrist[0]))
        
        # Check finger extensions
        index_extended = self.get_distance(landmarks[8], wrist) > self.get_distance(landmarks[6], wrist)
        middle_extended = self.get_distance(landmarks[12], wrist) > self.get_distance(landmarks[10], wrist)
        ring_extended = self.get_distance(landmarks[16], wrist) > self.get_distance(landmarks[14], wrist)
        pinky_extended = self.get_distance(landmarks[20], wrist) > self.get_distance(landmarks[18], wrist)
        
        # Thumb is extended if its tip is far from the index knuckle (landmark 5)
        thumb_extended = (self.get_distance(landmarks[4], landmarks[5]) > 0.1 and 
                          self.get_distance(landmarks[4], wrist) > self.get_distance(landmarks[2], wrist))
                          
        # Calculate pinch details
        pinch_dist = self.get_distance(landmarks[4], landmarks[8])
        is_pinching = pinch_dist < config.PINCH_THRESHOLD
        
        # Calculate hand scale / size (e.g. wrist to middle finger knuckle)
        hand_scale = self.get_distance(wrist, landmarks[9])
        
        # Calculate Hand Roll (rotation in image plane) using index MCP (5) to pinky MCP (17)
        dx = landmarks[17][0] - landmarks[5][0]
        dy = landmarks[17][1] - landmarks[5][1]
        roll_angle = np.arctan2(dy, dx) # In radians
        
        # Swipe detection (only trigger if cooldown has elapsed)
        swipe_gesture = "NONE"
        if now - self.last_event_time > config.DEBOUNCE_COOLDOWN:
            if len(self.wrist_history) >= 8:
                dt = self.wrist_history[-1][0] - self.wrist_history[0][0]
                dx_swipe = self.wrist_history[-1][1] - self.wrist_history[0][1]
                
                # Check for swipe over a short time window
                if 0.05 < dt < 0.45:
                    # If hand moves horizontally by more than 10% of screen width
                    if abs(dx_swipe) > 0.10:
                        if dx_swipe > 0:
                            # In webcam view, moving hand to the right increases X, which is SWIPE_RIGHT
                            swipe_gesture = "SWIPE_RIGHT"
                        else:
                            swipe_gesture = "SWIPE_LEFT"
                        self.last_event_time = now
                        self.wrist_history.clear()
        
        # Identify gestures
        gesture = "UNKNOWN"
        
        if swipe_gesture != "NONE":
            gesture = swipe_gesture
        elif now - self.last_event_time > config.DEBOUNCE_COOLDOWN and thumb_extended and not index_extended and not middle_extended and not ring_extended and not pinky_extended:
            # If thumb tip (4) is higher than index knuckle (5), it's Thumbs Up
            if landmarks[4][1] < landmarks[5][1]:
                gesture = "THUMB_UP"
            else:
                gesture = "THUMB_DOWN"
            self.last_event_time = now
        # Index pointing up (☝️) - Cycle Next Model (cooldown protected)
        elif now - self.last_event_time > config.DEBOUNCE_COOLDOWN and index_extended and not middle_extended and not ring_extended and not pinky_extended:
            gesture = "POINT"
            self.last_event_time = now
        # 1. Peace sign: Index and Middle extended, Ring and Pinky folded
        elif index_extended and middle_extended and not ring_extended and not pinky_extended:
            gesture = "PEACE"
        # 2. Fist: All four fingers folded
        elif not index_extended and not middle_extended and not ring_extended and not pinky_extended:
            # Prevent overlap: only register as fist if the thumb is not pointing up (thumbs up)
            if not thumb_extended or landmarks[4][1] > landmarks[5][1]:
                gesture = "FIST"
        # 3. Pinch: If thumb and index tip are touching, and other fingers aren't fully spread
        elif is_pinching:
            gesture = "PINCH"
        # 4. Open Palm: All fingers extended
        elif index_extended and middle_extended and ring_extended and pinky_extended:
            # Check if palm is static (wrist velocity is low) -> static palm to pause rotation
            gesture = "OPEN_PALM"
            
        extra_data = {
            "pinch_distance": pinch_dist,
            "hand_scale": hand_scale,
            "roll_angle": roll_angle,
            "wrist_pos": wrist.tolist(),
            "index_tip": landmarks[8].tolist(),
            "thumb_tip": landmarks[4].tolist(),
            "index_extended": index_extended,
            "middle_extended": middle_extended,
            "ring_extended": ring_extended,
            "pinky_extended": pinky_extended,
            "thumb_extended": thumb_extended
        }
        
        return gesture, extra_data
