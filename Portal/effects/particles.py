import random
import numpy as np
import cv2

class Particle:
    def __init__(self, x, y, vx, vy, life, color, size):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = life
        self.color = color
        self.size = size

class ParticleSystem:
    def __init__(self, max_particles=500):
        self.particles = []
        self.max_particles = max_particles

    def add_particle(self, x, y, vx, vy, life, color, size):
        if len(self.particles) < self.max_particles:
            self.particles.append(Particle(x, y, vx, vy, life, color, size))

    def update(self):
        for p in self.particles:
            p.x += p.vx
            p.y += p.vy
            p.life -= 1
            # Add some drag or gravity if needed
            
        self.particles = [p for p in self.particles if p.life > 0]

    def draw(self, frame):
        # Draw on an overlay for additive blending if needed, or directly
        for p in self.particles:
            alpha = max(0, p.life / p.max_life)
            current_size = max(1, int(p.size * alpha))
            
            # Motion blur trail
            prev_x = int(p.x - p.vx * 3)
            prev_y = int(p.y - p.vy * 3)
            
            # Draw glowing trail
            cv2.line(frame, (prev_x, prev_y), (int(p.x), int(p.y)), p.color, current_size)
            # Draw bright head
            cv2.circle(frame, (int(p.x), int(p.y)), int(current_size * 0.7), (255, 255, 255), -1)
