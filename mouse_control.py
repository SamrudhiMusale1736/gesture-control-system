"""
Mouse Control Module
===================
Mouse movement, click, and scroll functionality.
Handles gesture-gated mouse control based on detected gestures.
"""

import math
import time
import pyautogui
import numpy as np
from utils import clamp_coordinate, map_coordinates


# Mouse control parameters
FRAME_REDUCTION = 100  # Pixel margin inside camera frame to avoid edge jitter
SMOOTHING_FACTOR = 5.0  # Larger -> smoother (slower) cursor movement
PINCH_DISTANCE_THRESHOLD = 40  # Distance (pixels) below which a pinch is considered
CLICK_COOLDOWN = 0.5  # Cool-down between clicks (seconds)

# Movement threshold: ignore very small positional changes to reduce noise
# This prevents jitter from tiny hand tremors or detection noise
# Smoothening is required because hand tracking has inherent noise - small variations
# in landmark detection can cause cursor jitter without filtering
MIN_MOVEMENT_THRESHOLD = 2.0  # Minimum pixel movement in screen space to trigger cursor update

# Scrolling parameters
SCROLL_DEADZONE = 10  # Small movements inside this zone are ignored
SCROLL_SCALE = 1.5  # Converts camera-pixel delta into scroll units
SCROLL_SMOOTHING_FACTOR = 3.0  # Larger -> smoother (slower) response
SCROLL_COOLDOWN = 0.1  # Cooldown between scroll actions (seconds) - prevents rapid repeated triggers
# Cooldown delays are used to prevent actions from triggering repeatedly in consecutive frames
# This ensures stable, predictable behavior and prevents accidental rapid-fire actions

# Initialize pyautogui pause (set to zero for immediate moves)
pyautogui.PAUSE = 0


class MouseController:
    """Manages mouse control state and operations."""
    
    def __init__(self):
        """Initialize mouse controller with default state."""
        screen_width, screen_height = pyautogui.size()
        self.prev_x = screen_width / 2
        self.prev_y = screen_height / 2
        self.last_click_time = 0.0
        
        # Scroll state
        self.scroll_ref_y = None
        self.smoothed_scroll = 0.0
        self.scroll_sent_accum = 0.0
        self.prev_index_y_cam = None
        self.last_scroll_time = 0.0  # Track last scroll action time for cooldown
        
        # Frame averaging for mouse position (reduces jitter)
        # Store recent positions for averaging
        self.position_history = []
        self.position_history_size = 3  # Average over last 3 frames
    
    def handle_mouse(self, gesture, landmarks, frame_width, frame_height, screen_width, screen_height, control_enabled):
        """
        Handle mouse control based on gesture and landmarks.
        
        Mouse control is gated by control_enabled flag for safety.
        This prevents accidental mouse movement when gesture lock is disabled.
        
        Args:
            gesture: Detected gesture string
            landmarks: List of landmark dictionaries
            frame_width: Camera frame width
            frame_height: Camera frame height
            screen_width: Screen width
            screen_height: Screen height
            control_enabled: Boolean indicating if gesture control is enabled
        
        Returns:
            tuple: (mouse_status_text, click_detected, scroll_mode_active)
                - mouse_status_text: Status string to display
                - click_detected: Boolean indicating if click occurred
                - scroll_mode_active: Boolean indicating if scroll mode is active
        """
        mouse_status_text = "Mouse Control OFF"
        click_detected = False
        scroll_mode_active = False
        
        # Safety gate: Only execute mouse control if gesture lock is enabled
        if not control_enabled:
            return mouse_status_text, click_detected, scroll_mode_active
        
        # Mouse movement: only when gesture is "Index Finger Only"
        if gesture == "Index Finger Only":
            index_tip = landmarks[8]
            cam_x = index_tip["x"]
            cam_y = index_tip["y"]
            
            # Clamp camera coordinates to active region
            cam_x_clamped = clamp_coordinate(cam_x, FRAME_REDUCTION, frame_width - FRAME_REDUCTION)
            cam_y_clamped = clamp_coordinate(cam_y, FRAME_REDUCTION, frame_height - FRAME_REDUCTION)
            
            # Map camera coordinates to screen coordinates
            screen_x = map_coordinates(
                cam_x_clamped,
                FRAME_REDUCTION, frame_width - FRAME_REDUCTION,
                0, screen_width
            )
            screen_y = map_coordinates(
                cam_y_clamped,
                FRAME_REDUCTION, frame_height - FRAME_REDUCTION,
                0, screen_height
            )
            
            # Frame averaging: reduce jitter by averaging recent positions
            # Add current position to history
            self.position_history.append((screen_x, screen_y))
            if len(self.position_history) > self.position_history_size:
                self.position_history.pop(0)
            
            # Calculate averaged position
            avg_x = sum(pos[0] for pos in self.position_history) / len(self.position_history)
            avg_y = sum(pos[1] for pos in self.position_history) / len(self.position_history)
            
            # Smoothing: move cursor gradually from previous position
            # This interpolation creates fluid motion instead of jerky jumps
            cur_x = self.prev_x + (avg_x - self.prev_x) / SMOOTHING_FACTOR
            cur_y = self.prev_y + (avg_y - self.prev_y) / SMOOTHING_FACTOR
            
            # Calculate movement distance to check threshold
            # Thresholds prevent noise by ignoring insignificant movements
            movement_distance = math.sqrt((cur_x - self.prev_x)**2 + (cur_y - self.prev_y)**2)
            
            # Only move cursor if movement exceeds threshold
            # This prevents jitter from tiny hand tremors or detection noise
            if movement_distance >= MIN_MOVEMENT_THRESHOLD:
                try:
                    pyautogui.moveTo(int(cur_x), int(cur_y))
                    # Update previous position only if movement was significant
                    self.prev_x, self.prev_y = cur_x, cur_y
                except Exception:
                    pass
            
            mouse_status_text = "Mouse Control ON"
        else:
            # Reset position history when leaving mouse control mode
            self.position_history = []
        
        # Pinch (Click) Detection
        # Use hysteresis to prevent rapid toggling between pinch and non-pinch states
        # Hysteresis adds stability by requiring different thresholds for entering/exiting pinch
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        pinch_dist = math.hypot(thumb_tip["x"] - index_tip["x"], thumb_tip["y"] - index_tip["y"])
        
        # Hysteresis: different thresholds for entering vs exiting pinch state
        # This prevents rapid toggling when distance hovers near threshold
        PINCH_THRESHOLD_ENTER = PINCH_DISTANCE_THRESHOLD  # Enter pinch state
        PINCH_THRESHOLD_EXIT = PINCH_DISTANCE_THRESHOLD + 10  # Exit pinch state (higher threshold)
        
        # Track pinch state to apply hysteresis
        if not hasattr(self, 'is_pinched'):
            self.is_pinched = False
        
        # Check pinch state with hysteresis
        if not self.is_pinched and pinch_dist < PINCH_THRESHOLD_ENTER:
            self.is_pinched = True
        elif self.is_pinched and pinch_dist > PINCH_THRESHOLD_EXIT:
            self.is_pinched = False
        
        # Trigger click only when entering pinch state (not while maintaining it)
        if self.is_pinched and pinch_dist < PINCH_THRESHOLD_ENTER:
            # Pinch detected: trigger mouse click if cooldown elapsed
            # Cooldown delays prevent repeated triggers in consecutive frames
            if (time.time() - self.last_click_time) > CLICK_COOLDOWN:
                try:
                    pyautogui.click()
                    click_detected = True
                except Exception:
                    pass
                self.last_click_time = time.time()
        
        # Two-Finger Scroll Logic
        if gesture == "Two Fingers":
            scroll_mode_active = True
            cam_index_y = index_tip["y"]
            
            # If entering scroll mode, capture a reference Y position
            if self.scroll_ref_y is None:
                self.scroll_ref_y = cam_index_y
                self.smoothed_scroll = 0.0
                self.scroll_sent_accum = 0.0
            
            # Movement relative to reference
            delta = cam_index_y - self.scroll_ref_y
            
            # Dead zone: ignore small movements
            # Thresholds prevent noise by ignoring insignificant hand movements
            if abs(delta) <= SCROLL_DEADZONE:
                target_scroll = 0.0
            else:
                # Scale the delta (negative: moving hand up scrolls up)
                target_scroll = -delta * SCROLL_SCALE
            
            # Smooth the scroll target using interpolation
            # Smoothening creates fluid scroll motion instead of jerky jumps
            self.smoothed_scroll += (target_scroll - self.smoothed_scroll) / SCROLL_SMOOTHING_FACTOR
            
            # Compute integer scroll amount to send
            scroll_to_send = int(self.smoothed_scroll - self.scroll_sent_accum)
            
            # Apply cooldown to prevent rapid repeated scroll triggers
            # Cooldown delays ensure actions cannot trigger repeatedly in consecutive frames
            current_time = time.time()
            if scroll_to_send != 0 and (current_time - self.last_scroll_time) >= SCROLL_COOLDOWN:
                try:
                    pyautogui.scroll(scroll_to_send)
                    self.scroll_sent_accum += scroll_to_send
                    self.last_scroll_time = current_time
                except Exception:
                    pass
            
            self.prev_index_y_cam = cam_index_y
        else:
            # Reset scroll state when leaving scroll mode
            self.scroll_ref_y = None
            self.smoothed_scroll = 0.0
            self.scroll_sent_accum = 0.0
            self.prev_index_y_cam = None
        
        return mouse_status_text, click_detected, scroll_mode_active

