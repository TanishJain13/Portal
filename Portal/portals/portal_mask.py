import cv2
import numpy as np

def apply_circular_mask(image, center, radius):
    """
    Applies a circular mask to the image.
    """
    mask = np.zeros(image.shape[:2], dtype=np.uint8)
    cv2.circle(mask, center, radius, 255, -1)
    return cv2.bitwise_and(image, image, mask=mask)
