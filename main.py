"""
Gesture Control Project - Main Entry Point
===========================================
Main loop that orchestrates webcam capture, hand tracking, gesture recognition,
and system control. Handles display and user interaction.
"""

import cv2
import sys
import pyautogui
from hand_tracking import initialize_mediapipe, get_hand_landmarks
from finger_detection import get_finger_states
from gesture_recognition import detect_gesture
from mouse_control import MouseController
from brightness_control import handle_brightness, draw_brightness_bar
from gesture_lock import GestureLock


def initialize_camera():
    """
    Initialize and configure the webcam.
    
    Returns:
        cv2.VideoCapture: Camera object if successful, None otherwise
    """
    # Open the default camera (camera index 0)
    camera = cv2.VideoCapture(0)
    
    # Check if camera opened successfully
    if not camera.isOpened():
        print("Error: Could not open camera.")
        print("Please make sure:")
        print("  - Your webcam is connected")
        print("  - No other application is using the camera")
        print("  - Camera drivers are installed correctly")
        return None
    
    # Set camera properties for better performance
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    camera.set(cv2.CAP_PROP_FPS, 30)
    
    return camera


def draw_landmark_ids(frame, landmarks):
    """
    Draw landmark ID numbers on the frame.
    
    Args:
        frame: OpenCV frame to draw on
        landmarks: List of landmark dictionaries
    """
    for landmark in landmarks:
        cv2.putText(
            frame,
            str(landmark["id"]),
            (landmark["x"] + 5, landmark["y"] - 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.3,
            (0, 255, 0),  # Green color
            1
        )


def draw_angle_values(frame, landmarks, finger_angles):
    """
    Draw angle values near fingertips.
    
    Args:
        frame: OpenCV frame to draw on
        landmarks: List of landmark dictionaries
        finger_angles: Dictionary with angle values for each finger
    """
    finger_tips = [
        (landmarks[4], finger_angles["thumb"]),   # Thumb tip
        (landmarks[8], finger_angles["index"]),   # Index tip
        (landmarks[12], finger_angles["middle"]),  # Middle tip
        (landmarks[16], finger_angles["ring"]),    # Ring tip
        (landmarks[20], finger_angles["pinky"])   # Pinky tip
    ]
    
    for tip, angle in finger_tips:
        cv2.putText(
            frame,
            f"{int(angle)}°",
            (tip["x"] + 10, tip["y"] - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            (255, 255, 0),  # Yellow color
            1
        )


def main():
    """
    Main function to capture and display webcam feed.
    Orchestrates all modules and handles display.
    """
    print("Initializing camera...")
    camera = initialize_camera()
    
    if camera is None:
        sys.exit(1)
    
    print("Camera initialized successfully!")
    print("Press 'q' key to quit the application.")
    
    # Initialize MediaPipe
    mp_hands, mp_drawing, mp_drawing_styles, hands = initialize_mediapipe()
    
    # Initialize mouse controller
    mouse_controller = MouseController()
    
    # Initialize gesture lock (safety mechanism)
    gesture_lock = GestureLock()
    
    # Get screen size for mouse control
    screen_width, screen_height = pyautogui.size()
    
    # Main loop
    with hands:
        while True:
            # Read frame from camera
            ret, frame = camera.read()
            
            if not ret:
                print("Error: Failed to capture frame from camera.")
                break
            
            # Flip frame horizontally for mirror effect
            flipped_frame = cv2.flip(frame, 1)
            
            # Convert BGR to RGB for MediaPipe
            frame_rgb = cv2.cvtColor(flipped_frame, cv2.COLOR_BGR2RGB)
            
            # Get frame dimensions
            frame_height, frame_width = flipped_frame.shape[:2]
            
            # Get hand landmarks
            landmarks, hand_label, hand_landmarks_obj = get_hand_landmarks(
                frame_rgb, hands, frame_width, frame_height
            )
            
            # Process hand if detected
            if landmarks is not None:
                # Draw landmark IDs
                draw_landmark_ids(flipped_frame, landmarks)
                
                # Get finger states
                finger_states, finger_count, finger_angles = get_finger_states(landmarks)
                
                # Display finger count
                cv2.putText(
                    flipped_frame,
                    f"Fingers: {finger_count}",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.0,
                    (255, 255, 255),
                    2
                )
                
                # Draw angle values
                draw_angle_values(flipped_frame, landmarks, finger_angles)
                
                # Detect gesture
                detected_gesture = detect_gesture(finger_states, finger_count)
                
                # Update gesture lock (safety mechanism)
                # Tracks hold duration and enables/disables control based on gestures
                gesture_lock.update(detected_gesture)
                control_enabled = gesture_lock.is_enabled()
                
                # Display gesture
                cv2.putText(
                    flipped_frame,
                    f"Gesture: {detected_gesture}",
                    (10, 70),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (0, 255, 255),
                    2
                )
                
                # Display control status (ENABLED/DISABLED)
                # This provides clear visual feedback about system state
                status_text = gesture_lock.get_status_text()
                status_color = (0, 255, 0) if control_enabled else (0, 0, 255)  # Green if enabled, red if disabled
                cv2.putText(
                    flipped_frame,
                    status_text,
                    (10, 250),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.0,
                    status_color,
                    2
                )
                
                # Display hold progress for lock/unlock gestures
                hold_progress = gesture_lock.get_hold_progress(detected_gesture)
                if hold_progress is not None and hold_progress < 1.0:
                    # Draw progress bar
                    bar_width = 200
                    bar_height = 20
                    bar_x = 10
                    bar_y = 280
                    
                    # Background
                    cv2.rectangle(
                        flipped_frame,
                        (bar_x, bar_y),
                        (bar_x + bar_width, bar_y + bar_height),
                        (50, 50, 50),
                        -1
                    )
                    
                    # Progress
                    progress_width = int(bar_width * hold_progress)
                    cv2.rectangle(
                        flipped_frame,
                        (bar_x, bar_y),
                        (bar_x + progress_width, bar_y + bar_height),
                        (0, 255, 255),
                        -1
                    )
                    
                    # Border
                    cv2.rectangle(
                        flipped_frame,
                        (bar_x, bar_y),
                        (bar_x + bar_width, bar_y + bar_height),
                        (255, 255, 255),
                        2
                    )
                
                # Handle mouse control (gated by control_enabled)
                mouse_status_text, click_detected, scroll_mode_active = mouse_controller.handle_mouse(
                    detected_gesture, landmarks, frame_width, frame_height,
                    screen_width, screen_height, control_enabled
                )
                
                # Display mouse control status
                cv2.putText(
                    flipped_frame,
                    mouse_status_text,
                    (10, 110),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 200, 0) if mouse_status_text.endswith("ON") else (0, 0, 200),
                    2
                )
                
                # Display click feedback
                if click_detected:
                    cv2.putText(
                        flipped_frame,
                        "Click",
                        (10, 150),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.9,
                        (0, 0, 255),
                        2
                    )
                
                # Display scroll mode feedback
                if scroll_mode_active:
                    cv2.putText(
                        flipped_frame,
                        "Scroll Mode",
                        (10, 150),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.9,
                        (255, 128, 0),
                        2
                    )
                
                # Handle brightness control (gated by control_enabled)
                brightness_active, brightness_percent, brightness_distance = handle_brightness(
                    detected_gesture, landmarks, flipped_frame, control_enabled
                )
                
                # Draw brightness control visual feedback
                draw_brightness_bar(flipped_frame, brightness_percent, brightness_distance, brightness_active)
                
                # Draw MediaPipe landmarks and connections
                mp_drawing.draw_landmarks(
                    flipped_frame,
                    hand_landmarks_obj,
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing_styles.get_default_hand_landmarks_style(),
                    mp_drawing_styles.get_default_hand_connections_style(),
                )
            
            # Display frame
            cv2.imshow("Gesture Control", flipped_frame)
            
            # Check for quit key
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("Quit key pressed. Exiting...")
                break
    
    # Clean up
    print("Cleaning up resources...")
    camera.release()
    cv2.destroyAllWindows()
    print("Application closed successfully.")


# Entry point
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted by user. Exiting...")
        cv2.destroyAllWindows()
        sys.exit(0)
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        cv2.destroyAllWindows()
        sys.exit(1)
