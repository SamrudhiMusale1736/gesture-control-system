"""
Gesture Recognition Module
==========================
Gesture detection based on finger states.
Maps finger configurations to gesture names.
"""


def detect_gesture(finger_states, finger_count):
    """
    Detect gesture based on finger states and count.
    
    Args:
        finger_states: List of booleans [thumb, index, middle, ring, pinky] (True = UP)
        finger_count: Integer count of fingers raised (0-5)
    
    Returns:
        str: Detected gesture name
    """
    # fingers list order: [thumb, index, middle, ring, pinky]
    fingers = finger_states
    
    detected_gesture = ""
    
    # All five fingers UP -> Open Palm
    if finger_count == 5 and all(fingers):
        detected_gesture = "Open Palm"
    
    # All five fingers DOWN -> Fist
    elif finger_count == 0 and not any(fingers):
        detected_gesture = "Fist"
    
    # Index finger only -> Index Finger Only
    elif fingers[1] and not (fingers[0] or fingers[2] or fingers[3] or fingers[4]):
        detected_gesture = "Index Finger Only"
    
    # Two fingers: Index + Middle
    elif fingers[1] and fingers[2] and not (fingers[0] or fingers[3] or fingers[4]):
        detected_gesture = "Two Fingers"
    
    # Fallback: show count (e.g., "3 Fingers") for other combinations
    else:
        detected_gesture = f"{finger_count} Fingers"
    
    return detected_gesture

