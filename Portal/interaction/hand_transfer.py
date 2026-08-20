import cv2
import numpy as np
import copy
from portals.portal_transform import transform_point
from portals.portal_mask import apply_circular_mask

class HandTransfer:
    def __init__(self, mp_draw, mp_hands):
        self.mp_draw = mp_draw
        self.mp_hands = mp_hands

    def draw_phantom_hand(self, frame, hand_landmarks, frame_width, frame_height, from_portal, to_portal):
        """
        Draws the hand transformed from `from_portal` to `to_portal`.
        Uses a mask to only show the part of the hand that is inside the portal.
        """
        # Create a deep copy of landmarks to modify them
        phantom_lms = copy.deepcopy(hand_landmarks)
        
        inside_portal = False
        
        # Transform landmarks
        for lm in phantom_lms.landmark:
            # Convert to screen coords
            cx, cy = int(lm.x * frame_width), int(lm.y * frame_height)
            
            # Check if at least one point is inside from_portal
            dist = np.linalg.norm(np.array([cx, cy]) - np.array(from_portal.center))
            if dist <= from_portal.radius:
                inside_portal = True
                
            # Transform to to_portal
            tx, ty = transform_point((cx, cy), from_portal, to_portal)
            
            # Convert back to normalized coordinates
            lm.x = tx / frame_width
            lm.y = ty / frame_height
            
        if not inside_portal:
            return
            
        # We need to render the phantom hand on a separate canvas
        canvas = np.zeros_like(frame)
        
        # Draw the hand on the canvas
        # Draw base hand silhouette and connections
        # We can just use mediapipe draw with a custom style if we want, or do custom drawing
        
        # Custom drawing for phantom effect
        self.mp_draw.draw_landmarks(
            canvas, 
            phantom_lms, 
            self.mp_hands.HAND_CONNECTIONS,
            self.mp_draw.DrawingSpec(color=(255, 200, 100), thickness=2, circle_radius=3),
            self.mp_draw.DrawingSpec(color=(255, 255, 200), thickness=2, circle_radius=2)
        )
        
        # Apply circular mask at to_portal
        masked_canvas = apply_circular_mask(canvas, to_portal.center, to_portal.radius)
        
        # Add the masked hand to the frame using additive blending
        cv2.addWeighted(masked_canvas, 1.0, frame, 1.0, 0, frame)

