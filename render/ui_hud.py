import pygame
import numpy as np
import time
from state.app_state import State

class UIHUD:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        
        # Draw canvas
        self.surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.glow_color = (0, 200, 255, 200)       # Cyan glow
        self.dim_cyan = (0, 150, 200, 100)
        self.success_color = (100, 255, 100, 255)
        self.warning_color = (255, 100, 0, 255)
        self.purple_color = (200, 100, 255, 255)
        self.trail = []                             # List of hand tracking trail particles
        
    def draw(self, app_state, hand_detected, gesture_type, extra_data):
        self.surface.fill((0, 0, 0, 0))
        
        # 1. Update and draw hand particle trails
        hands = extra_data.get("hands", [])
        for hand in hands:
            wx = int(hand["wrist_pos"][0] * self.width)
            wy = int(hand["wrist_pos"][1] * self.height)
            label = hand["label"]
            color = self.success_color if label == "Right" else self.purple_color
            
            # Spawn 2 trail particles per frame
            for _ in range(2):
                self.trail.append({
                    "pos": [wx + np.random.randint(-4, 5), wy + np.random.randint(-4, 5)],
                    "color": color,
                    "radius": np.random.randint(4, 9),
                    "life": 1.0
                })
                
        # Draw and age existing trail particles
        new_trail = []
        for p in self.trail:
            p["life"] -= 0.06  # Decay rate
            if p["life"] > 0:
                alpha = int(p["life"] * 180)
                col = (p["color"][0], p["color"][1], p["color"][2], alpha)
                rad = max(1, int(p["life"] * p["radius"]))
                pygame.draw.circle(self.surface, col, (int(p["pos"][0]), int(p["pos"][1])), rad)
                new_trail.append(p)
        self.trail = new_trail
        
        # 2. Draw HUD corners
        self._draw_hud_corners()
        
        # 3. Draw general system info (top left status indicator dot)
        self._draw_system_status(app_state, hand_detected)
        
        # 4. Draw State-specific screen details
        if app_state.current_state == State.IDLE:
            self._draw_idle_screen()
        elif app_state.current_state == State.SCANNING:
            self._draw_scanning_screen(app_state.scanning_progress)
        elif app_state.current_state in [State.SPAWNING, State.SPAWNED, State.DESTROYING]:
            self._draw_active_hologram_screen(app_state, gesture_type, extra_data)
            
        return self.surface
        
    def _draw_hud_corners(self):
        w, h = self.width, self.height
        pad = 20
        length = 40
        
        # Top-left corner
        pygame.draw.line(self.surface, self.dim_cyan, (pad, pad), (pad + length, pad), 2)
        pygame.draw.line(self.surface, self.dim_cyan, (pad, pad), (pad, pad + length), 2)
        
        # Top-right corner
        pygame.draw.line(self.surface, self.dim_cyan, (w - pad, pad), (w - pad - length, pad), 2)
        pygame.draw.line(self.surface, self.dim_cyan, (w - pad, pad), (w - pad, pad + length), 2)
        
        # Bottom-left corner
        pygame.draw.line(self.surface, self.dim_cyan, (pad, h - pad), (pad + length, h - pad), 2)
        pygame.draw.line(self.surface, self.dim_cyan, (pad, h - pad), (pad, h - pad - length), 2)
        
        # Bottom-right corner
        pygame.draw.line(self.surface, self.dim_cyan, (w - pad, h - pad), (w - pad - length, h - pad), 2)
        pygame.draw.line(self.surface, self.dim_cyan, (w - pad, h - pad), (w - pad, h - pad - length), 2)
        
    def _draw_system_status(self, app_state, hand_detected):
        # Only show a pulsing status dot on the top left
        status_color = self.success_color if hand_detected else self.warning_color
        
        # Draw target status ring & core dot
        pygame.draw.circle(self.surface, self.dim_cyan, (40, 40), 12, 1)
        pygame.draw.circle(self.surface, status_color, (40, 40), 6)
        
    def _draw_idle_screen(self):
        # Completely clean idle view (no sniper crosshair/reticle)
        pass
            
    def _draw_scanning_screen(self, progress):
        cx, cy = self.width // 2, self.height // 2
        
        # Progress bar (only clean progress bar, no pulsing targeting circle)
        bar_width = 300
        bar_height = 8
        bx = cx - bar_width // 2
        by = cy + 110
        
        pygame.draw.rect(self.surface, self.dim_cyan, (bx, by, bar_width, bar_height), 1)
        fill_width = int(bar_width * progress)
        if fill_width > 0:
            pygame.draw.rect(self.surface, self.glow_color, (bx + 2, by + 2, fill_width - 4, bar_height - 4))
        
    def _draw_active_hologram_screen(self, app_state, gesture_type, extra_data):
        # Clean view: Right-side box and sniper crosshair completely removed!
        
        # Floating Tracking Anchors (Draws for both hands if detected)
        hands = extra_data.get("hands", [])
        
        # Draw connecting line if 2 hands are tracked (two-hand distance scale link)
        if len(hands) == 2:
            p1_x = int(hands[0]["wrist_pos"][0] * self.width)
            p1_y = int(hands[0]["wrist_pos"][1] * self.height)
            p2_x = int(hands[1]["wrist_pos"][0] * self.width)
            p2_y = int(hands[1]["wrist_pos"][1] * self.height)
            
            # Draw connecting dotted line
            pygame.draw.line(self.surface, self.purple_color, (p1_x, p1_y), (p2_x, p2_y), 1)
            
        for hand in hands:
            wx = int(hand["wrist_pos"][0] * self.width)
            wy = int(hand["wrist_pos"][1] * self.height)
            label = hand["label"]
            
            color = self.success_color if label == "Right" else self.purple_color
            
            # Reticle Target
            pygame.draw.circle(self.surface, color, (wx, wy), 12, 1)
            pygame.draw.circle(self.surface, color, (wx, wy), 2)
            pygame.draw.line(self.surface, color, (wx - 18, wy), (wx - 14, wy), 1)
            pygame.draw.line(self.surface, color, (wx + 14, wy), (wx + 18, wy), 1)
            pygame.draw.line(self.surface, color, (wx, wy - 18), (wx, wy - 14), 1)
            pygame.draw.line(self.surface, color, (wx, wy + 14), (wx, wy + 18), 1)
