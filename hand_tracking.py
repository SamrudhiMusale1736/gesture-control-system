"""
Hand Tracking Module
====================
MediaPipe hand detection and landmark extraction.
Handles MediaPipe initialization, hand detection, and landmark coordinate conversion.
"""

import cv2
import mediapipe as mp


def initialize_mediapipe():
    """
    Initialize MediaPipe Hands solution.
    
    Returns:
        tuple: (mp_hands, mp_drawing, mp_drawing_styles, hands)
            - mp_hands: MediaPipe hands module
            - mp_drawing: MediaPipe drawing utilities
            - mp_drawing_styles: MediaPipe drawing styles
            - hands: MediaPipe Hands instance
    """
    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils
    mp_drawing_styles = mp.solutions.drawing_styles
    
    hands = mp_hands.Hands(
        model_complexity=1,
        max_num_hands=1,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.5,
    )
    
    return mp_hands, mp_drawing, mp_drawing_styles, hands


def get_hand_landmarks(frame_rgb, hands, frame_width, frame_height):
    """
    Process frame and extract hand landmarks.
    
    Args:
        frame_rgb: RGB frame (numpy array)
        hands: MediaPipe Hands instance
        frame_width: Frame width in pixels
        frame_height: Frame height in pixels
    
    Returns:
        tuple: (landmarks, hand_label, hand_landmarks_obj)
            - landmarks: List of dictionaries with 'id', 'x', 'y' keys
            - hand_label: String "Left" or "Right" or None
            - hand_landmarks_obj: MediaPipe hand landmarks object (for drawing)
    """
    # Run hand landmark detection
    results = hands.process(frame_rgb)
    
    landmarks = None
    hand_label = None
    hand_landmarks_obj = None
    
    # If a hand is detected, extract landmarks
    if results.multi_hand_landmarks:
        # Get handedness information
        for hand_idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
            # Get handedness (LEFT or RIGHT) for this hand
            if results.multi_handedness:
                hand_label = results.multi_handedness[hand_idx].classification[0].label
            
            # Extract and store all 21 hand landmarks
            landmarks = []
            
            # Iterate through all 21 landmarks (IDs 0-20)
            for landmark_id, landmark in enumerate(hand_landmarks.landmark):
                # Convert normalized coordinates to pixel coordinates
                # Normalized x: 0.0 (left) to 1.0 (right) -> Pixel x: 0 to frame_width
                # Normalized y: 0.0 (top) to 1.0 (bottom) -> Pixel y: 0 to frame_height
                pixel_x = int(landmark.x * frame_width)
                pixel_y = int(landmark.y * frame_height)
                
                # Store landmark data in structured format
                landmark_data = {
                    "id": landmark_id,
                    "x": pixel_x,
                    "y": pixel_y
                }
                landmarks.append(landmark_data)
            
            hand_landmarks_obj = hand_landmarks
            break  # Only process first hand
    
    return landmarks, hand_label, hand_landmarks_obj

