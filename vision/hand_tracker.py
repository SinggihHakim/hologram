import cv2
import mediapipe as mp
import numpy as np
import config

class HandTracker:
    def __init__(self, max_num_hands=2, min_detection_confidence=0.7, min_tracking_confidence=0.7):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_num_hands,
            model_complexity=1,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        self.mp_draw = mp.solutions.drawing_utils
        
        # Smoothed and raw landmarks keyed by handedness ("Left" / "Right")
        self.smoothed_hands = {"Left": None, "Right": None}
        self.raw_hands = {"Left": None, "Right": None}
        
    def process_frame(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        hand_detected = False
        
        # Reset tracking data for this frame
        current_detected_handedness = set()
        
        if results.multi_hand_landmarks and results.multi_handedness:
            hand_detected = True
            
            for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
                # MediaPipe handedness label is from the perspective of the camera feed,
                # e.g., Left / Right
                label = handedness.classification[0].label
                current_detected_handedness.add(label)
                
                # Extract landmark coordinates as np array (shape: 21, 3)
                current_landmarks = np.array([[lm.x, lm.y, lm.z] for lm in hand_landmarks.landmark])
                self.raw_hands[label] = current_landmarks
                
                # Apply EMA smoothing
                if self.smoothed_hands[label] is None:
                    self.smoothed_hands[label] = current_landmarks
                else:
                    alpha = config.SMOOTHING_FACTOR
                    self.smoothed_hands[label] = alpha * current_landmarks + (1 - alpha) * self.smoothed_hands[label]
        
        # Reset hands that are no longer detected
        for label in ["Left", "Right"]:
            if label not in current_detected_handedness:
                self.smoothed_hands[label] = None
                self.raw_hands[label] = None
                
        return hand_detected
        
    def get_hands(self):
        """Returns the dictionary of smoothed hand landmarks."""
        return self.smoothed_hands
        
    def get_landmarks(self):
        """Returns the first detected hand's landmarks (for backwards compatibility)."""
        for label in ["Right", "Left"]: # Prioritize right hand for single-hand gestures
            if self.smoothed_hands[label] is not None:
                return self.smoothed_hands[label]
        return None

    def get_raw_landmarks(self):
        """Returns the first detected raw hand's landmarks."""
        for label in ["Right", "Left"]:
            if self.raw_hands[label] is not None:
                return self.raw_hands[label]
        return None
