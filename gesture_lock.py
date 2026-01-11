"""
Gesture Lock Module
===================
Safety mechanism to enable/disable gesture control.
Prevents accidental activation of mouse and brightness control.
"""

import time


# Gesture lock parameters
HOLD_DURATION = 2.0  # Seconds - gesture must be held continuously for this duration
# Hold duration is required to prevent accidental activation/deactivation
# A 2-second hold ensures intentional user action, improving safety

LOCK_TOGGLE_COOLDOWN = 1.0  # Seconds - cooldown after lock/unlock toggle
# Cooldown delays prevent rapid toggling between enabled/disabled states
# This ensures stable, predictable behavior and prevents accidental rapid-fire toggles


class GestureLock:
    """
    Manages gesture lock state and hold duration tracking.
    
    Safety mechanism: Control starts DISABLED by default to prevent accidental
    mouse movement or system changes when the application starts.
    """
    
    def __init__(self):
        """Initialize gesture lock with control disabled by default."""
        self.control_enabled = False  # Default state: DISABLED for safety
        
        # Track gesture hold duration
        self.current_gesture = None
        self.gesture_start_time = None
        
        # Track last toggle time to prevent rapid toggling
        self.last_toggle_time = 0.0
    
    def update(self, detected_gesture):
        """
        Update gesture lock state based on detected gesture.
        
        Gesture lock logic:
        - "Open Palm" held for HOLD_DURATION seconds → Enable control
        - "Fist" held for HOLD_DURATION seconds → Disable control
        - Other gestures → No change (maintains current state)
        
        Hold duration ensures safety by requiring intentional, sustained gestures
        rather than accidental brief gestures.
        
        Args:
            detected_gesture: Current detected gesture string
        
        Returns:
            bool: True if control state changed, False otherwise
        """
        current_time = time.time()
        state_changed = False
        
        # Check if gesture changed
        if detected_gesture != self.current_gesture:
            # New gesture detected - start tracking hold duration
            self.current_gesture = detected_gesture
            self.gesture_start_time = current_time
            return False
        
        # Gesture is being held - check if hold duration is met
        if self.gesture_start_time is not None:
            hold_duration = current_time - self.gesture_start_time
            
            # Check cooldown to prevent rapid toggling
            # Cooldown delays ensure actions cannot trigger repeatedly in consecutive frames
            time_since_last_toggle = current_time - self.last_toggle_time
            
            # Enable control: "Open Palm" held for required duration
            if detected_gesture == "Open Palm" and hold_duration >= HOLD_DURATION:
                if not self.control_enabled and time_since_last_toggle >= LOCK_TOGGLE_COOLDOWN:
                    self.control_enabled = True
                    state_changed = True
                    self.last_toggle_time = current_time
                    # Reset timer to prevent repeated toggles
                    self.gesture_start_time = None
            
            # Disable control: "Fist" held for required duration
            elif detected_gesture == "Fist" and hold_duration >= HOLD_DURATION:
                if self.control_enabled and time_since_last_toggle >= LOCK_TOGGLE_COOLDOWN:
                    self.control_enabled = False
                    state_changed = True
                    self.last_toggle_time = current_time
                    # Reset timer to prevent repeated toggles
                    self.gesture_start_time = None
        
        return state_changed
    
    def is_enabled(self):
        """
        Check if gesture control is currently enabled.
        
        Returns:
            bool: True if control is enabled, False otherwise
        """
        return self.control_enabled
    
    def get_status_text(self):
        """
        Get status text for display.
        
        Returns:
            str: "CONTROL ENABLED" or "CONTROL DISABLED"
        """
        return "CONTROL ENABLED" if self.control_enabled else "CONTROL DISABLED"
    
    def get_hold_progress(self, detected_gesture):
        """
        Get hold progress percentage for visual feedback.
        
        Args:
            detected_gesture: Current detected gesture
        
        Returns:
            float: Progress percentage (0.0 to 1.0), or None if not holding
        """
        if detected_gesture != self.current_gesture:
            return None
        
        if self.gesture_start_time is None:
            return None
        
        if detected_gesture not in ["Open Palm", "Fist"]:
            return None
        
        hold_duration = time.time() - self.gesture_start_time
        progress = min(hold_duration / HOLD_DURATION, 1.0)
        return progress

