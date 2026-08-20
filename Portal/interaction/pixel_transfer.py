import cv2
import numpy as np

class PixelTransfer:
    def __init__(self):
        pass
        
    def transfer_portals(self, frame, final_frame, portal_a, portal_b):
        """
        Takes pixels from portal A and draws them inside portal B, and vice versa.
        """
        # We need a pristine copy of the frame to sample from, 
        # so A->B doesn't sample pixels that were already pasted by B->A.
        # But we already receive 'frame' which is the untouched camera frame, 
        # and 'final_frame' which is being drawn on.
        
        # Helper to transfer from src to dst
        self._transfer(frame, final_frame, portal_a, portal_b)
        self._transfer(frame, final_frame, portal_b, portal_a)

    def _transfer(self, source_frame, target_frame, src_portal, dst_portal):
        # Calculate bounding boxes
        r_src = src_portal.radius
        r_dst = dst_portal.radius
        
        # For simplicity, handle case where radii are equal (they are both 100 in our app)
        if r_src != r_dst:
            # We would need to resize the patch. We can add this if needed.
            pass
            
        r = r_src # Assume equal radius for now
        
        h, w = source_frame.shape[:2]
        
        # Source boundaries
        sx1 = src_portal.center[0] - r
        sy1 = src_portal.center[1] - r
        sx2 = src_portal.center[0] + r
        sy2 = src_portal.center[1] + r
        
        # Destination boundaries
        dx1 = dst_portal.center[0] - r
        dy1 = dst_portal.center[1] - r
        dx2 = dst_portal.center[0] + r
        dy2 = dst_portal.center[1] + r
        
        # Boundary checks (if portal is partially off-screen)
        # To handle this easily without complex math, we can pad the source frame
        # Or just compute the valid intersection.
        # Given this is a fun effect, padding the source frame is easiest.
        padded_source = cv2.copyMakeBorder(source_frame, r, r, r, r, cv2.BORDER_CONSTANT, value=(0,0,0))
        
        # The coordinates in padded source are shifted by +r
        psx1 = sx1 + r
        psy1 = sy1 + r
        psx2 = sx2 + r
        psy2 = sy2 + r
        
        # Extract the square patch from padded source
        patch = padded_source[psy1:psy2, psx1:psx2]
        
        # Resize if radii are different
        if r_src != r_dst:
            patch = cv2.resize(patch, (r_dst*2, r_dst*2))
            r = r_dst
            
        # Create a circular mask for the patch
        patch_mask = np.zeros((r*2, r*2), dtype=np.uint8)
        cv2.circle(patch_mask, (r, r), r, 255, -1)
        
        # Vectorized blending into target_frame
        ty1, ty2 = dy1, dy2
        tx1, tx2 = dx1, dx2
        
        # valid range in target_frame:
        vy1, vy2 = max(0, ty1), min(h, ty2)
        vx1, vx2 = max(0, tx1), min(w, tx2)
        
        if vy1 >= vy2 or vx1 >= vx2:
            return # completely off screen
            
        # corresponding range in patch:
        py1 = vy1 - ty1
        py2 = py1 + (vy2 - vy1)
        px1 = vx1 - tx1
        px2 = px1 + (vx2 - vx1)
        
        valid_patch = patch[py1:py2, px1:px2]
        valid_mask = (patch_mask[py1:py2, px1:px2] > 0)
        
        target_view = target_frame[vy1:vy2, vx1:vx2]
        
        # Use np.copyto to apply the circular mask efficiently
        # We need to expand valid_mask to 3 channels to match the color image
        valid_mask_3d = np.repeat(valid_mask[:, :, np.newaxis], 3, axis=2)
        np.copyto(target_view, valid_patch, where=valid_mask_3d)

