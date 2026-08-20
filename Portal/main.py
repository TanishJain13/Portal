import cv2
import numpy as np
import time
from camera.camera import Camera
from tracking.hand_tracker import HandTracker
from tracking.gestures import Gestures
from portals.portal import Portal
from portals.portal_manager import PortalManager
from interaction.hand_transfer import HandTransfer
from interaction.pixel_transfer import PixelTransfer

def main():
    camera = Camera(fps=30)
    tracker = HandTracker()
    gestures = Gestures()
    portal_manager = PortalManager()
    hand_transfer = HandTransfer(tracker.mp_draw, tracker.mp_hands)
    pixel_transfer = PixelTransfer()

    state = "IDLE"
    debug_mode = False
    
    while True:
        frame = camera.read()
        if frame is None:
            break
            
        # Create a clean frame for the final output
        final_frame = frame.copy()
        
        results = tracker.process(frame)
        landmarks = tracker.get_landmarks(results, camera.width, camera.height)
        
        gesture_info = gestures.analyze(landmarks)
        gesture_state = gesture_info.get("state")

        # -------------------------
        # STATE MACHINE LOGIC
        # -------------------------
        if gesture_state == "CLOSED_FIST":
            state = "IDLE"
            portal_manager.reset()
            gestures.reset_rotation()

        if state == "IDLE":
            if gesture_state == "OPEN_PALM":
                target = gesture_info["target"]
                frames = gesture_info["holding_frames"]
                
                # Draw charging visual feedback
                cv2.circle(final_frame, (int(target[0]), int(target[1])), 20, (200, 200, 200), 2)
                progress = min(1.0, frames / 21.0) # 0.7 sec * 30 fps
                cv2.circle(final_frame, (int(target[0]), int(target[1])), int(20 * progress), (0, 165, 255), -1)
                               
                if frames >= 21: # ~0.7 seconds
                    portal_manager.portal_a = Portal((int(target[0]), int(target[1])), 100, is_portal_b=False)
                    state = "PORTAL_A_OPEN"
                    gestures.reset_pointing()
                    
        elif state == "PORTAL_A_OPEN":
            if gesture_state == "OPEN_PALM":
                target = gesture_info["target"]
                frames = gesture_info["holding_frames"]
                
                # Prevent opening Portal B exactly where Portal A is
                dist_to_a = np.linalg.norm(np.array(target) - np.array(portal_manager.portal_a.center))
                if dist_to_a > 100: # Ensure it's not right on top of Portal A
                    # Draw targeting feedback
                    cv2.circle(final_frame, (int(target[0]), int(target[1])), 20, (200, 200, 200), 2)
                    progress = min(1.0, frames / 21.0) # 0.7 sec * 30 fps
                    cv2.circle(final_frame, (int(target[0]), int(target[1])), int(20 * progress), (255, 150, 0), -1)
                    
                    if frames >= 21: # ~0.7 seconds
                        portal_manager.portal_b = Portal((int(target[0]), int(target[1])), 100, is_portal_b=True)
                        state = "BOTH_PORTALS_OPEN"
                        gestures.reset_pointing()
                    
        # -------------------------
        # PIXEL TRANSFER
        # -------------------------
        if state == "BOTH_PORTALS_OPEN":
            pixel_transfer.transfer_portals(frame, final_frame, portal_manager.portal_a, portal_manager.portal_b)

        # -------------------------
        # RENDERING PORTALS
        # -------------------------
        portal_manager.update()
        portal_manager.draw(final_frame)

        if state == "BOTH_PORTALS_OPEN":
            # Hand Transfer Logic
            if results.multi_hand_landmarks:
                for hand_lms in results.multi_hand_landmarks:
                    # Check portal A -> B
                    hand_transfer.draw_phantom_hand(final_frame, hand_lms, camera.width, camera.height, portal_manager.portal_a, portal_manager.portal_b)
                    # Check portal B -> A
                    hand_transfer.draw_phantom_hand(final_frame, hand_lms, camera.width, camera.height, portal_manager.portal_b, portal_manager.portal_a)
        
        # UI
        cv2.putText(final_frame, "RIFT", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
        cv2.putText(final_frame, "Open a doorway between two points.", (30, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
        
        if state == "IDLE":
            cv2.putText(final_frame, "Show open palm & Hold", (30, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        elif state == "PORTAL_A_OPEN":
            cv2.putText(final_frame, "Show open palm elsewhere & Hold", (30, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        elif state == "BOTH_PORTALS_OPEN":
            cv2.putText(final_frame, "Try putting your hand through it.", (30, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            
        if debug_mode:
            cv2.putText(final_frame, f"State: {state}", (10, camera.height - 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)
            cv2.putText(final_frame, f"Gesture: {gesture_state}", (10, camera.height - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)
            tracker.draw_landmarks(final_frame, results)

        cv2.imshow("RIFT", final_frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == 27: # ESC
            break
        elif key == ord('d'):
            debug_mode = not debug_mode
        elif key == ord('s'):
            timestamp = int(time.time())
            cv2.imwrite(f"rift_capture_{timestamp}.png", final_frame)
            print(f"Saved rift_capture_{timestamp}.png")

    camera.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
