import numpy as np

class PointSmoother:
    def __init__(self, alpha_slow=0.1, alpha_fast=0.5, speed_threshold=50.0):
        self.alpha_slow = alpha_slow
        self.alpha_fast = alpha_fast
        self.speed_threshold = speed_threshold
        self.current_point = None

    def update(self, new_point):
        if new_point is None:
            return self.current_point
            
        new_point = np.array(new_point, dtype=float)
        if self.current_point is None:
            self.current_point = new_point
            return tuple(self.current_point)

        # Calculate speed (distance from previous point)
        dist = np.linalg.norm(new_point - self.current_point)
        
        # Adaptive smoothing factor based on speed
        # Fast movement -> higher alpha (more responsive)
        # Slow movement -> lower alpha (more stable)
        if dist > self.speed_threshold:
            alpha = self.alpha_fast
        else:
            alpha = self.alpha_slow + (self.alpha_fast - self.alpha_slow) * (dist / self.speed_threshold)
            
        self.current_point = alpha * new_point + (1 - alpha) * self.current_point
        return tuple(self.current_point)

class AngleSmoother:
    def __init__(self, alpha=0.3):
        self.alpha = alpha
        self.current_angle = None

    def update(self, new_angle):
        if new_angle is None:
            return self.current_angle
            
        if self.current_angle is None:
            self.current_angle = new_angle
            return self.current_angle

        # Handle wraparound at -pi/pi or 0/360 depending on input (assume radians for now)
        # Difference should be between -pi and pi
        diff = (new_angle - self.current_angle + np.pi) % (2 * np.pi) - np.pi
        self.current_angle += self.alpha * diff
        return self.current_angle
