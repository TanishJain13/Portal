import numpy as np
from utils.smoothing import PointSmoother

class Gestures:
    def __init__(self):
        # MediaPipe landmark indices
        self.WRIST = 0
        self.THUMB_TIP = 4
        self.INDEX_MCP = 5
        self.INDEX_TIP = 8
        self.MIDDLE_MCP = 9
        self.MIDDLE_TIP = 12
        self.RING_TIP = 16
        self.PINKY_TIP = 20

        self.midpoint_smoother = PointSmoother(alpha_slow=0.2, alpha_fast=0.6, speed_threshold=30.0)
        self.prev_angle = None
        self.accumulated_angle = 0.0

        # Holding gesture state
        self.holding_frames = 0
        self.pointing_target = None
        self.pointing_target_smoother = PointSmoother(alpha_slow=0.1, alpha_fast=0.5)
        
        # Reset gesture state
        self.fist_frames = 0

    def get_distance(self, p1, p2):
        return np.linalg.norm(np.array(p1) - np.array(p2))

    def is_finger_up(self, landmarks, tip_idx, mcp_idx, wrist):
        # A finger is up if the distance from wrist to tip is significantly greater than wrist to MCP
        dist_tip = self.get_distance(landmarks[tip_idx], wrist)
        dist_mcp = self.get_distance(landmarks[mcp_idx], wrist)
        # Also ensure the tip is further from the wrist than the MCP
        return dist_tip > dist_mcp * 1.2

    def analyze(self, landmarks):
        if not landmarks:
            self.prev_angle = None
            # Do not completely reset accumulated angle immediately to allow brief tracking loss
            return {"state": "NO_HAND"}

        wrist = landmarks[self.WRIST]
        
        # Check fingers
        index_up = self.is_finger_up(landmarks, self.INDEX_TIP, self.INDEX_MCP, wrist)
        middle_up = self.is_finger_up(landmarks, self.MIDDLE_TIP, self.MIDDLE_MCP, wrist)
        ring_up = self.is_finger_up(landmarks, self.RING_TIP, 13, wrist)
        pinky_up = self.is_finger_up(landmarks, self.PINKY_TIP, 17, wrist)

        # Check fist
        if not index_up and not middle_up and not ring_up and not pinky_up:
            self.fist_frames += 1
            if self.fist_frames > 30: # ~1 sec at 30 fps
                return {"state": "CLOSED_FIST"}
        else:
            self.fist_frames = 0

        # Check two finger rotation (index and middle up, others down)
        if index_up and middle_up and not ring_up and not pinky_up:
            idx_tip = np.array(landmarks[self.INDEX_TIP])
            mid_tip = np.array(landmarks[self.MIDDLE_TIP])
            
            # Midpoint of the two fingers
            midpoint = (idx_tip + mid_tip) / 2.0
            smoothed_midpoint = self.midpoint_smoother.update(midpoint)
            
            # Vector from wrist to smoothed midpoint
            vec = np.array(smoothed_midpoint) - np.array(wrist)
            angle = np.arctan2(vec[1], vec[0]) # in radians
            
            if self.prev_angle is not None:
                # Calculate angular difference
                diff = angle - self.prev_angle
                # Normalize difference to [-pi, pi]
                diff = (diff + np.pi) % (2 * np.pi) - np.pi
                
                # Accumulate if movement is significant but not a crazy jump
                if abs(diff) < 1.0: # avoid large jumps (e.g. tracking glitch)
                    self.accumulated_angle += diff
            
            self.prev_angle = angle
            
            # Reset pointing state
            self.holding_frames = 0
            self.pointing_target = None
            
            return {
                "state": "TWO_FINGER_ROTATION",
                "midpoint": smoothed_midpoint,
                "accumulated_angle_deg": np.degrees(self.accumulated_angle),
                "angle": angle
            }

        # Check open palm (all 4 fingers up, thumb optional)
        elif index_up and middle_up and ring_up and pinky_up:
            palm_center = np.array(landmarks[self.MIDDLE_MCP])
            smoothed_palm = self.pointing_target_smoother.update(palm_center)
            
            if self.pointing_target is None:
                self.pointing_target = smoothed_palm
                self.holding_frames = 1
            else:
                dist = self.get_distance(smoothed_palm, self.pointing_target)
                if dist < 80.0: # stable (even higher tolerance for palm)
                    self.holding_frames += 1
                else:
                    self.pointing_target = smoothed_palm
                    self.holding_frames = 1
                    
            self.prev_angle = None
            
            return {
                "state": "OPEN_PALM",
                "target": smoothed_palm,
                "holding_frames": self.holding_frames
            }

        # Check pointing (only index up)
        elif index_up and not middle_up and not ring_up and not pinky_up:
            idx_tip = np.array(landmarks[self.INDEX_TIP])
            smoothed_tip = self.pointing_target_smoother.update(idx_tip)
            
            if self.pointing_target is None:
                self.pointing_target = smoothed_tip
                self.holding_frames = 1
            else:
                dist = self.get_distance(smoothed_tip, self.pointing_target)
                if dist < 60.0: # stable (increased tolerance)
                    self.holding_frames += 1
                else:
                    self.pointing_target = smoothed_tip
                    self.holding_frames = 1
                    
            self.prev_angle = None
            
            return {
                "state": "POINTING",
                "target": smoothed_tip,
                "holding_frames": self.holding_frames
            }
            
        else:
            self.prev_angle = None
            self.holding_frames = 0
            self.pointing_target = None
            return {"state": "HAND_DETECTED"}

    def reset_rotation(self):
        self.accumulated_angle = 0.0
        self.prev_angle = None
        
    def reset_fist(self):
        self.fist_frames = 0

    def reset_pointing(self):
        self.holding_frames = 0
        self.pointing_target = None
