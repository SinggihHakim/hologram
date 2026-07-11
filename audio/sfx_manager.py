import os
import pygame
import numpy as np

class SFXManager:
    def __init__(self):
        self.muted = False
        self.enabled = True
        
        # Initialize pygame mixer safely
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1)
        except Exception as e:
            print(f"Warning: Audio device initialization failed ({e}). SFX disabled.")
            self.enabled = False
            return
            
        self.sound_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'sounds')
        
        # Prepare Sound objects
        self.sounds = {
            "spawn": None,
            "close": None,
            "switch": None,
            "zoom": None
        }
        
        self._load_or_generate_sounds()
        
    def _load_or_generate_sounds(self):
        if not self.enabled:
            return
            
        # Try loading local files, fallback to programmatic generation
        sound_configs = {
            "spawn": ("spawn.wav", self._generate_spawn_sfx),
            "close": ("close.wav", self._generate_close_sfx),
            "switch": ("switch.wav", self._generate_switch_sfx),
            "zoom": ("zoom.wav", self._generate_zoom_sfx)
        }
        
        for name, (filename, generator_func) in sound_configs.items():
            filepath = os.path.join(self.sound_dir, filename)
            if os.path.exists(filepath):
                try:
                    self.sounds[name] = pygame.mixer.Sound(filepath)
                    print(f"Loaded audio asset: {filename}")
                    continue
                except Exception as e:
                    print(f"Warning: Failed to load {filename} ({e}). Generating fallback.")
            
            # Fallback generator
            try:
                self.sounds[name] = generator_func()
            except Exception as e:
                print(f"Error generating fallback SFX for {name}: {e}")
                
    def _generate_spawn_sfx(self):
        """Generates a sci-fi pitch sweep upward whoosh."""
        sample_rate = 22050
        duration = 0.7
        t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
        
        # Exponential pitch sweep from 100 Hz to 900 Hz
        freqs = 100.0 * (900.0 / 100.0) ** (t / duration)
        phases = 2.0 * np.pi * np.cumsum(freqs) / sample_rate
        signal = np.sin(phases)
        
        # Smooth volume envelope (fade in and quick fade out)
        envelope = np.sin(np.pi * t / duration)
        samples = (signal * envelope * 0.7 * 32767).astype(np.int16)
        
        return pygame.mixer.Sound(buffer=samples)
        
    def _generate_close_sfx(self):
        """Generates a high-tech hiss/dissolve sweep downward mixed with white noise."""
        sample_rate = 22050
        duration = 0.5
        t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
        
        # Downward pitch sweep
        freqs = 1200.0 * (60.0 / 1200.0) ** (t / duration)
        phases = 2.0 * np.pi * np.cumsum(freqs) / sample_rate
        signal = np.sin(phases)
        
        # White noise
        noise = np.random.uniform(-1.0, 1.0, len(t))
        mixed = 0.4 * signal + 0.6 * noise
        
        # Exponential decay envelope
        envelope = np.exp(-6.0 * t)
        samples = (mixed * envelope * 0.7 * 32767).astype(np.int16)
        
        return pygame.mixer.Sound(buffer=samples)
        
    def _generate_switch_sfx(self):
        """Generates a quick sci-fi click/beep (downward pitch click)."""
        sample_rate = 22050
        duration = 0.1
        t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
        
        freqs = 850.0 * (400.0 / 850.0) ** (t / duration)
        phases = 2.0 * np.pi * np.cumsum(freqs) / sample_rate
        signal = np.sin(phases)
        
        envelope = np.exp(-15.0 * t)
        samples = (signal * envelope * 0.6 * 32767).astype(np.int16)
        
        return pygame.mixer.Sound(buffer=samples)
        
    def _generate_zoom_sfx(self):
        """Generates a short rising chirp indicating scale interaction activation."""
        sample_rate = 22050
        duration = 0.15
        t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
        
        freqs = 300.0 * (650.0 / 300.0) ** (t / duration)
        phases = 2.0 * np.pi * np.cumsum(freqs) / sample_rate
        signal = np.sin(phases)
        
        envelope = np.exp(-10.0 * t)
        samples = (signal * envelope * 0.5 * 32767).astype(np.int16)
        
        return pygame.mixer.Sound(buffer=samples)
        
    def play_spawn(self):
        if self.enabled and not self.muted and self.sounds["spawn"]:
            self.sounds["spawn"].play()
            
    def play_close(self):
        if self.enabled and not self.muted and self.sounds["close"]:
            self.sounds["close"].play()
            
    def play_switch(self):
        if self.enabled and not self.muted and self.sounds["switch"]:
            self.sounds["switch"].play()
            
    def play_zoom(self):
        if self.enabled and not self.muted and self.sounds["zoom"]:
            self.sounds["zoom"].play()
            
    def toggle_mute(self):
        self.muted = not self.muted
