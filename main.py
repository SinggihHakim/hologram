import pygame
import sys
import time
import cv2
import numpy as np

import config
from vision.camera import Camera
from vision.hand_tracker import HandTracker
from vision.gesture_recognizer import GestureRecognizer
from state.app_state import AppState, State
from render.renderer import Renderer
from audio.sfx_manager import SFXManager

def main():
    # Initialize components
    pygame.init()
    clock = pygame.time.Clock()
    
    app_state = AppState()
    camera = Camera()
    hand_tracker = HandTracker()
    gesture_recognizer = GestureRecognizer()
    renderer = Renderer()
    sfx_manager = SFXManager()
    
    # Start Camera thread
    camera.start()
    print("Camera capture started in background thread.")
    print("Application running... Present hand to webcam to start scanning.")
    
    running = True
    previous_state = State.IDLE
    gesture_type_last = "NONE"
    
    try:
        while running:
            # Track variables before updates
            slide_progress_before = app_state.slide_progress
            previous_gesture = gesture_type_last
            
            # 1. Event Handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_m:
                        sfx_manager.toggle_mute()
                        print(f"Audio muted: {sfx_manager.muted}")
                    elif event.key == pygame.K_RIGHT:
                        if app_state.current_state in [State.SPAWNED, State.SPAWNING]:
                            app_state.next_hologram()
                    elif event.key == pygame.K_LEFT:
                        if app_state.current_state in [State.SPAWNED, State.SPAWNING]:
                            app_state.prev_hologram()
            
            # 2. Camera Input
            ret, frame = camera.get_frame()
            if not ret or frame is None:
                clock.tick(config.TARGET_FPS)
                continue
                
            # 3. Hand Tracking
            hand_detected = hand_tracker.process_frame(frame)
            hands = hand_tracker.get_hands()
            
            # 4. Gesture Recognition & Interaction Mapping
            gesture_type = "NONE"
            extra_data = {}
            
            if hand_detected:
                # Prioritize Right hand for single-hand gestures, fallback to Left
                primary_label = "Right" if hands["Right"] is not None else ("Left" if hands["Left"] is not None else None)
                
                if primary_label:
                    primary_lms = hands[primary_label]
                    gesture_type, extra_data = gesture_recognizer.detect_gesture(primary_lms)
                
                # Build multi-hand telemetry data for HUD
                hands_info = []
                for label, lms in hands.items():
                    if lms is not None:
                        hands_info.append({
                            "label": label,
                            "wrist_pos": lms[0].tolist(),
                            "hand_scale": np.linalg.norm(lms[0] - lms[9])
                        })
                extra_data["hands"] = hands_info
                
                # Zoom/Scale Interaction mapping:
                if hands["Left"] is not None and hands["Right"] is not None:
                    # Two hands detected -> scale based on distance between wrists
                    wrist_l = hands["Left"][0]
                    wrist_r = hands["Right"][0]
                    two_hand_dist = np.linalg.norm(wrist_l - wrist_r)
                    
                    # Normalize distance (range 0.15 to 0.6) to scale (0.0 to 1.0)
                    mapped_scale = np.clip((two_hand_dist - 0.15) / 0.45, 0.0, 1.0)
                    extra_data["hand_scale"] = float(mapped_scale)
                    gesture_type = "TWO_HAND_SCALE"
                    
                elif gesture_type == "PINCH":
                    # Single hand pinch zoom -> map pinch distance (0.03 to 0.16) to scale (0.0 to 1.0)
                    pinch_d = extra_data.get("pinch_distance", 0.04)
                    mapped_scale = np.clip((pinch_d - 0.03) / 0.13, 0.0, 1.0)
                    extra_data["hand_scale"] = float(mapped_scale)
                    
                else:
                    # Default scale -> map hand size (distance wrist to middle knuckle) to scale
                    # Range: 0.08 (far) to 0.20 (close) mapped to 0.0 to 1.0
                    single_scale = extra_data.get("hand_scale", 0.14)
                    mapped_scale = np.clip((single_scale - 0.08) / 0.12, 0.0, 1.0)
                    extra_data["hand_scale"] = float(mapped_scale)
            
            # Trigger Zoom sound effect on initiation
            if gesture_type in ["PINCH", "TWO_HAND_SCALE"] and previous_gesture not in ["PINCH", "TWO_HAND_SCALE"]:
                sfx_manager.play_zoom()
                print("Interaction SFX triggered (zoom).")
                
            gesture_type_last = gesture_type
            
            # 5. State Machine Update
            app_state.update(hand_detected, gesture_type)
            app_state.update_fps()
            
            # Trigger switch sound effect on model change slide start
            if slide_progress_before >= 1.0 and app_state.slide_progress < 1.0:
                sfx_manager.play_switch()
                print("Interaction SFX triggered (model switch).")
            
            # Play Sound Effects on State Transitions
            if app_state.current_state != previous_state:
                if app_state.current_state == State.SPAWNING:
                    sfx_manager.play_spawn()
                    print("Hologram SPAWNING (build-up started).")
                elif app_state.current_state == State.DESTROYING:
                    sfx_manager.play_close()
                    print("Hologram DESTROYING (dissolve started).")
                elif app_state.current_state == State.SPAWNED:
                    print("Hologram SPAWNED (fully active).")
                elif app_state.current_state == State.IDLE:
                    print("Hologram CLOSED (system idle).")
                previous_state = app_state.current_state
                
            # 6. Render
            renderer.render(frame, app_state, hand_detected, gesture_type, extra_data)
            
            # Keep target frame rate
            clock.tick(config.TARGET_FPS)
            
    except Exception as e:
        print(f"Error in main loop: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
    finally:
        # Clean up
        print("Shutting down...")
        camera.release()
        renderer.close()
        pygame.quit()
        sys.exit()

if __name__ == '__main__':
    main()
