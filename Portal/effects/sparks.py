import random
import numpy as np
from effects.particles import ParticleSystem

class SparkEffect:
    def __init__(self):
        self.particle_system = ParticleSystem(max_particles=300)
        
    def update(self, center, radius, open_progress, primary_color):
        if open_progress > 0.5:
            for _ in range(3):
                angle = random.uniform(0, 2 * np.pi)
                r = radius + random.uniform(-10, 10)
                px = center[0] + r * np.cos(angle)
                py = center[1] + r * np.sin(angle)
                
                vx = -np.sin(angle) * random.uniform(2, 5) + np.cos(angle) * random.uniform(-1, 2)
                vy = np.cos(angle) * random.uniform(2, 5) + np.sin(angle) * random.uniform(-1, 2)
                
                life = random.randint(10, 30)
                size = random.randint(2, 5)
                color = primary_color if random.random() > 0.3 else (255, 255, 255)
                self.particle_system.add_particle(px, py, vx, vy, life, color, size)
                
        self.particle_system.update()
        
    def draw(self, overlay):
        self.particle_system.draw(overlay)
