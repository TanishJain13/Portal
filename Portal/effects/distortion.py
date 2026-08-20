import cv2

class DistortionEffect:
    def __init__(self):
        pass
        
    def draw(self, overlay, center, radius, primary_color, secondary_color):
        # Layer 1: Outer glow
        cv2.circle(overlay, center, radius + 20, primary_color, 10)
        cv2.circle(overlay, center, radius + 10, secondary_color, 5)
