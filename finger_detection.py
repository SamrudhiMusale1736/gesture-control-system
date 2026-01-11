"""
Finger Detection Module
========================
Angle-based finger state detection.
Determines which fingers are UP or DOWN using angle calculations between landmark triplets.
"""

from utils import calculate_angle


# Angle threshold for finger detection (degrees)
# Fingers with angle > ANGLE_THRESHOLD are considered UP
ANGLE_THRESHOLD = 160.0


def get_finger_states(landmarks):
    """
    Detect finger states (UP/DOWN) using angle-based calculation.
    
    Args:
        landmarks: List of dictionaries with 'id', 'x', 'y' keys (21 landmarks)
    
    Returns:
        tuple: (fingers, finger_count, finger_angles)
            - fingers: List of booleans [thumb, index, middle, ring, pinky] (True = UP)
            - finger_count: Integer count of fingers raised (0-5)
            - finger_angles: Dictionary with angle values for each finger
    """
    # Landmark triplets for each finger (base joint, middle joint, tip):
    # Thumb: landmarks 2, 3, 4 (MCP, IP, Tip)
    # Index: landmarks 5, 6, 8 (MCP, PIP, Tip)
    # Middle: landmarks 9, 10, 12 (MCP, PIP, Tip)
    # Ring: landmarks 13, 14, 16 (MCP, PIP, Tip)
    # Pinky: landmarks 17, 18, 20 (MCP, PIP, Tip)
    
    # Thumb detection using angle (landmarks 2, 3, 4)
    thumb_angle = calculate_angle(landmarks[2], landmarks[3], landmarks[4])
    thumb_up = thumb_angle > ANGLE_THRESHOLD
    
    # Index finger detection using angle (landmarks 5, 6, 8)
    index_angle = calculate_angle(landmarks[5], landmarks[6], landmarks[8])
    index_up = index_angle > ANGLE_THRESHOLD
    
    # Middle finger detection using angle (landmarks 9, 10, 12)
    middle_angle = calculate_angle(landmarks[9], landmarks[10], landmarks[12])
    middle_up = middle_angle > ANGLE_THRESHOLD
    
    # Ring finger detection using angle (landmarks 13, 14, 16)
    ring_angle = calculate_angle(landmarks[13], landmarks[14], landmarks[16])
    ring_up = ring_angle > ANGLE_THRESHOLD
    
    # Pinky finger detection using angle (landmarks 17, 18, 20)
    pinky_angle = calculate_angle(landmarks[17], landmarks[18], landmarks[20])
    pinky_up = pinky_angle > ANGLE_THRESHOLD
    
    # Store finger states in a list (True = up, False = down)
    # Order: [thumb, index, middle, ring, pinky]
    fingers = [thumb_up, index_up, middle_up, ring_up, pinky_up]
    
    # Count total number of fingers raised (0 to 5)
    finger_count = fingers.count(True)
    
    # Store angles for visualization/debugging
    finger_angles = {
        "thumb": thumb_angle,
        "index": index_angle,
        "middle": middle_angle,
        "ring": ring_angle,
        "pinky": pinky_angle
    }
    
    return fingers, finger_count, finger_angles

