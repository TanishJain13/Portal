import cv2
import numpy as np

class PortalManager:
    def __init__(self):
        self.portal_a = None
        self.portal_b = None
        
    def reset(self):
        self.portal_a = None
        self.portal_b = None
        
    def update(self):
        if self.portal_a:
            self.portal_a.update()
        if self.portal_b:
            self.portal_b.update()
            
    def draw(self, frame):
        is_connected = (self.portal_a is not None and self.portal_b is not None)
        if self.portal_a:
            self.portal_a.draw(frame, is_connected)
        if self.portal_b:
            self.portal_b.draw(frame, is_connected)
            
        # Draw dimensional link if both are open
        if self.portal_a and self.portal_b:
            # Draw a subtle energy link between them
            p1 = self.portal_a.center
            p2 = self.portal_b.center
            dist = np.linalg.norm(np.array(p1) - np.array(p2))
            
            if dist > 0:
                overlay = np.zeros_like(frame)
                # A few sine waves connecting them
                num_points = 20
                pts = []
                for i in range(num_points + 1):
                    t = i / num_points
                    x = int(p1[0] + t * (p2[0] - p1[0]))
                    y = int(p1[1] + t * (p2[1] - p1[1]))
                    
                    # Add noise
                    offset = np.sin(t * np.pi * 4 + self.portal_a.angle_offset_1 * 0.1) * 15
                    
                    # Perpendicular vector
                    dx = p2[0] - p1[0]
                    dy = p2[1] - p1[1]
                    px, py = -dy / dist, dx / dist
                    
                    x += int(px * offset)
                    y += int(py * offset)
                    pts.append([x, y])
                    
                pts = np.array(pts, np.int32).reshape((-1, 1, 2))
                cv2.polylines(overlay, [pts], False, (100, 50, 200), 2)
                cv2.addWeighted(overlay, 0.5, frame, 1.0, 0, frame)

