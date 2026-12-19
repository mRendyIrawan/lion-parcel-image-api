import cv2
import numpy as np


def calculate_blur_score(image_bytes: bytes) -> float:
    """
    Calculate image sharpness using the variance of the Laplacian.
    Lower scores generally indicate blurrier images.
    """
    image_array = np.frombuffer(image_bytes, dtype=np.uint8)

    image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("Unable to decode image")

    grayscale = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    laplacian = cv2.Laplacian(grayscale, cv2.CV_64F)

    return float(laplacian.var())


def is_blurry(image_bytes: bytes, threshold: float = 100.0) -> bool:
    """
    Determine whether an image is blurry.

    The threshold is provisional and must be calibrated
    against the supplied assessment dataset.
    """
    score = calculate_blur_score(image_bytes)

    return score < threshold