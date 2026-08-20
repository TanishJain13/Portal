import cv2
import numpy as np

class FireEffect:
    def __init__(self, primary_color, secondary_color):
        self.primary_color = primary_color
        self.secondary_color = secondary_color
        
    def draw(self, overlay, center, radius, angle_offset_1, angle_offset_2):
        # Outer thick flame
        self._draw_flame_ring(overlay, center, radius, angle_offset_1, self.secondary_color, 6, 4)
        # Inner thin intense flame
        self._draw_flame_ring(overlay, center, radius - 5, angle_offset_2, self.primary_color, 3, 7)
        # Core white-hot flame
        self._draw_flame_ring(overlay, center, radius - 10, angle_offset_1 * 1.5, (255, 255, 255), 1, 5)
        
    def _draw_flame_ring(self, img, center, radius, angle_offset, color, thickness, waves):
        pts = []
        for i in range(0, 360, 5):
            a = np.radians(i)
            # Smooth rippling using combined sine waves
            wave1 = np.sin(a * waves + np.radians(angle_offset) * 2) * 8
            wave2 = np.cos(a * (waves * 1.5) - np.radians(angle_offset) * 3) * 5
            r = radius + wave1 + wave2
            x = int(center[0] + r * np.cos(a))
            y = int(center[1] + r * np.sin(a))
            pts.append([x, y])
        pts = np.array(pts, np.int32).reshape((-1, 1, 2))
        cv2.polylines(img, [pts], True, color, thickness)
