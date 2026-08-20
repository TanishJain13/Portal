import cv2
import mediapipe as mp
import numpy as np

class HandTracker:
    def __init__(self, static_image_mode=False, max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.7):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=static_image_mode,
            max_num_hands=max_num_hands,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        self.mp_draw = mp.solutions.drawing_utils

    def process(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        return results

    def get_landmarks(self, results, frame_width, frame_height):
        # Returns a list of landmarks in pixel coordinates for the first hand found
        if results.multi_hand_landmarks:
            hand_lms = results.multi_hand_landmarks[0]
            landmarks = []
            for lm in hand_lms.landmark:
                cx, cy = int(lm.x * frame_width), int(lm.y * frame_height)
                landmarks.append((cx, cy))
            return landmarks
        return None

    def draw_landmarks(self, frame, results):
        if results.multi_hand_landmarks:
            for hand_lms in results.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(frame, hand_lms, self.mp_hands.HAND_CONNECTIONS)
