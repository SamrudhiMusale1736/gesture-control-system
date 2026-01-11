"""
Brightness Control Module
=========================
System brightness control using hand gestures.
Uses distance between thumb and index finger tips to control brightness.
"""

import math
import cv2
try:
    import screen_brightness_control as sbc
    BRIGHTNESS_AVAILABLE = True
except ImportError:
    BRIGHTNESS_AVAILABLE = False
    print("Warning: screen-brightness-control not available. Brightness control disabled.")


# Brightness control parameters
# Distance range: minimum and maximum pinch distance in pixels
# These values define the range where brightness control is active
MIN_DISTANCE = 30   # Minimum distance (pixels) - corresponds to minimum brightness
MAX_DISTANCE = 200  # Maximum distance (pixels) - corresponds to maximum brightness

# Smoothing factor: larger value = smoother (slower) brightness changes
# This prevents flickering when hand position varies slightly
BRIGHTNESS_SMOOTHING = 0.3  # 0.0 to 1.0, lower = more responsive, higher = smoother

# Distance change threshold: ignore insignificant pinch distance changes
# Thresholds prevent noise by ignoring tiny hand movements that don't represent
# intentional brightness adjustments
BRIGHTNESS_DISTANCE_THRESHOLD = 5.0  # Minimum pixel change in distance to trigger brightness update

# Current smoothed brightness value (persists across frames)
_current_brightness = 50.0  # Initialize to 50%
_previous_distance = None  # Track previous distance for threshold comparison


def calculate_distance(point1, point2):
    """
    Calculate Euclidean distance between two points.
    
    Args:
        point1: Dictionary with 'x' and 'y' keys
        point2: Dictionary with 'x' and 'y' keys
    
    Returns:
        float: Distance in pixels
    """
    dx = point1["x"] - point2["x"]
    dy = point1["y"] - point2["y"]
    return math.sqrt(dx**2 + dy**2)


def map_distance_to_brightness(distance):
    """
    Map pinch distance to brightness percentage (0-100).
    
    Uses linear interpolation to convert distance range to brightness range.
    Interpolation is used because brightness is a continuous control - we want
    smooth transitions between brightness levels, not discrete steps.
    
    Smaller distance → lower brightness (fingers closer together = darker)
    Larger distance → higher brightness (fingers farther apart = brighter)
    
    Args:
        distance: Distance in pixels between thumb and index tips
    
    Returns:
        float: Brightness percentage (0.0 to 100.0)
    """
    # Clamp distance to safe range to avoid extreme values
    # This ensures brightness stays within reasonable bounds
    clamped_distance = max(MIN_DISTANCE, min(distance, MAX_DISTANCE))
    
    # Linear interpolation: map [MIN_DISTANCE, MAX_DISTANCE] to [0, 100]
    # Formula: output = (input - in_min) * (out_max - out_min) / (in_max - in_min) + out_min
    brightness = ((clamped_distance - MIN_DISTANCE) * 100.0) / (MAX_DISTANCE - MIN_DISTANCE)
    
    return brightness


def handle_brightness(gesture, landmarks, frame, control_enabled):
    """
    Handle brightness control based on gesture and landmarks.
    
    Brightness control is activated only when gesture is "Open Palm" to avoid
    conflicts with mouse control (which uses "Index Finger Only").
    Also requires control_enabled flag to be True for safety.
    
    Args:
        gesture: Detected gesture string
        landmarks: List of landmark dictionaries
        frame: OpenCV frame for drawing brightness bar
        control_enabled: Boolean indicating if gesture control is enabled
    
    Returns:
        tuple: (brightness_active, brightness_percent, distance)
            - brightness_active: Boolean indicating if brightness control is active
            - brightness_percent: Current brightness percentage (0-100)
            - distance: Current distance between thumb and index tips
    """
    global _current_brightness, _previous_distance
    
    brightness_active = False
    brightness_percent = 50.0
    distance = 0.0
    
    # Safety gate: Only execute brightness control if gesture lock is enabled
    # Also requires "Open Palm" gesture to activate brightness control
    if gesture == "Open Palm" and BRIGHTNESS_AVAILABLE and control_enabled:
        # Get thumb tip (landmark ID 4) and index tip (landmark ID 8)
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        
        # Calculate Euclidean distance between thumb and index tips
        distance = calculate_distance(thumb_tip, index_tip)
        
        # Check if distance change is significant enough to update brightness
        # Thresholds prevent noise by ignoring insignificant pinch distance changes
        # This avoids flickering from tiny hand tremors or detection noise
        if _previous_distance is None:
            distance_change = BRIGHTNESS_DISTANCE_THRESHOLD + 1  # First frame, always update
        else:
            distance_change = abs(distance - _previous_distance)
        
        # Only update brightness if distance change exceeds threshold
        if distance_change >= BRIGHTNESS_DISTANCE_THRESHOLD:
            # Map distance to brightness percentage (0-100)
            target_brightness = map_distance_to_brightness(distance)
            
            # Apply smoothing to prevent flickering
            # Smoothing creates gradual transitions instead of instant changes
            # This makes brightness control feel natural and responsive
            _current_brightness = _current_brightness + (target_brightness - _current_brightness) * (1.0 - BRIGHTNESS_SMOOTHING)
            
            # Clamp brightness to valid range
            brightness_percent = max(0.0, min(100.0, _current_brightness))
            
            # Set system brightness
            try:
                sbc.set_brightness(int(brightness_percent))
            except Exception as e:
                # Silently handle errors (e.g., if brightness control fails)
                pass
            
            # Update previous distance for next threshold comparison
            _previous_distance = distance
        
        brightness_active = True
    else:
        # When not in brightness control mode, maintain current brightness
        # Don't reset it, so user's setting persists
        brightness_percent = _current_brightness
        # Reset previous distance when leaving brightness control mode
        _previous_distance = None
    
    return brightness_active, brightness_percent, distance


def draw_brightness_bar(frame, brightness_percent, distance, active):
    """
    Draw brightness control visual feedback on the frame.
    
    Args:
        frame: OpenCV frame to draw on
        brightness_percent: Current brightness percentage (0-100)
        distance: Current distance between thumb and index tips
        active: Boolean indicating if brightness control is active
    """
    if not active:
        return
    
    # Draw "Brightness Control Mode" text
    cv2.putText(
        frame,
        "Brightness Control Mode",
        (10, 190),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 200, 0),  # Orange color
        2
    )
    
    # Draw brightness percentage
    cv2.putText(
        frame,
        f"Brightness: {int(brightness_percent)}%",
        (10, 220),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 200, 0),
        2
    )
    
    # Draw vertical brightness bar
    # Position: right side of frame
    bar_x = frame.shape[1] - 40  # 40 pixels from right edge
    bar_y_start = 50
    bar_height = 300
    bar_width = 20
    
    # Background (dark)
    cv2.rectangle(
        frame,
        (bar_x, bar_y_start),
        (bar_x + bar_width, bar_y_start + bar_height),
        (50, 50, 50),
        -1
    )
    
    # Brightness level (bright)
    brightness_height = int((brightness_percent / 100.0) * bar_height)
    bar_y_end = bar_y_start + bar_height - brightness_height
    
    cv2.rectangle(
        frame,
        (bar_x, bar_y_end),
        (bar_x + bar_width, bar_y_start + bar_height),
        (255, 200, 0),  # Orange color
        -1
    )
    
    # Border
    cv2.rectangle(
        frame,
        (bar_x, bar_y_start),
        (bar_x + bar_width, bar_y_start + bar_height),
        (255, 255, 255),
        2
    )

