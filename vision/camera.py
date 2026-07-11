import cv2
import threading
import time
import config

class Camera:
    def __init__(self, camera_index=config.CAMERA_INDEX):
        self.cap = cv2.VideoCapture(camera_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)
        
        # Read a dummy frame to initialize
        self.ret, self.frame = self.cap.read()
        
        self.running = False
        self.lock = threading.Lock()
        
    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._update_loop, daemon=True)
        self.thread.start()
        
    def _update_loop(self):
        while self.running:
            ret, frame = self.cap.read()
            if ret:
                with self.lock:
                    # Flip frame horizontally to act like a mirror
                    self.frame = cv2.flip(frame, 1)
                    self.ret = ret
            # Sleep slightly to avoid hogging CPU
            time.sleep(0.01)
            
    def get_frame(self):
        with self.lock:
            if self.frame is not None:
                return self.ret, self.frame.copy()
            return self.ret, None
            
    def release(self):
        self.running = False
        if hasattr(self, 'thread'):
            self.thread.join(timeout=1.0)
        self.cap.release()
