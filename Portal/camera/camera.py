import cv2
import time

class Camera:
    def __init__(self, camera_index=0, width=1280, height=720, fps=30):
        self.cap = cv2.VideoCapture(camera_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self.cap.set(cv2.CAP_PROP_FPS, fps)
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.fps = int(self.cap.get(cv2.CAP_PROP_FPS))
        
        if not self.cap.isOpened():
            raise RuntimeError(f"Could not open camera {camera_index}")

    def read(self):
        ret, frame = self.cap.read()
        if not ret:
            return None
        # Flip frame horizontally for a selfie-view display
        frame = cv2.flip(frame, 1)
        return frame

    def release(self):
        self.cap.release()
