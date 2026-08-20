import cv2
import numpy as np
from effects.fire import FireEffect
from effects.sparks import SparkEffect
from effects.vortex import VortexEffect
from effects.distortion import DistortionEffect

class Portal:
    def __init__(self, center, radius, is_portal_b=False):
        self.center = center
        self.radius = radius
        self.is_portal_b = is_portal_b
        
        if is_portal_b:
            self.primary_color = (255, 150, 0)
            self.secondary_color = (255, 200, 0)
        else:
            self.primary_color = (0, 100, 255)
            self.secondary_color = (0, 165, 255)

        self.angle_offset_1 = 0.0
        self.angle_offset_2 = 0.0
        self.open_progress = 0.0
        
        self.fire_effect = FireEffect(self.primary_color, self.secondary_color)
        self.spark_effect = SparkEffect()
        self.vortex_effect = VortexEffect()
        self.distortion_effect = DistortionEffect()
        
    def update(self):
        self.angle_offset_1 += 2.0
        self.angle_offset_2 -= 3.0
        
        if self.open_progress < 1.0:
            self.open_progress += 0.05
            self.open_progress = min(1.0, self.open_progress)
            
        self.spark_effect.update(self.center, self.radius, self.open_progress, self.primary_color)

    def draw(self, frame, is_connected=False):
        current_radius = int(self.radius * self.open_progress)
        
        if current_radius <= 0:
            return
            
        overlay = np.zeros_like(frame)
        
        self.distortion_effect.draw(overlay, self.center, current_radius, self.primary_color, self.secondary_color)
        self.vortex_effect.draw(frame, self.center, current_radius, is_connected, self.angle_offset_1)
        self.fire_effect.draw(overlay, self.center, current_radius, self.angle_offset_1, self.angle_offset_2)
        self.spark_effect.draw(overlay)
        
        # Cinematic Bloom
        bloom = cv2.GaussianBlur(overlay, (21, 21), 0)
        cv2.addWeighted(bloom, 0.8, overlay, 1.0, 0, overlay)
        
        cv2.addWeighted(overlay, 1.0, frame, 1.0, 0, frame)
