import cv2
import numpy as np

class VortexEffect:
    def __init__(self):
        pass
        
    def draw(self, frame, center, radius, is_connected=False, time_offset=0):
        if not is_connected:
            # Layer 2: Void (dark center)
            cv2.circle(frame, center, radius - 5, (0, 0, 0), -1)
            
            # Inner swirling energy
            pts = []
            for i in range(0, radius - 10, 3):
                a = np.radians(i * 12 + time_offset * 3)
                r = radius - 10 - i
                x = int(center[0] + r * np.cos(a))
                y = int(center[1] + r * np.sin(a))
                pts.append([x, y])
                
            if pts:
                pts = np.array(pts, np.int32).reshape((-1, 1, 2))
                cv2.polylines(frame, [pts], False, (150, 50, 255), 2)
