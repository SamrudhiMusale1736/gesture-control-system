# Gesture Control System

A computer vision-based system for controlling computer functions using hand gestures, implemented in Python with OpenCV and MediaPipe.

## Project Description

The Gesture Control System is an innovative human-computer interaction application that enables users to control their computer through hand gestures captured via a webcam. The system utilizes advanced computer vision techniques to detect hand landmarks, recognize gestures, and translate them into system commands such as mouse movement, clicking, scrolling, and brightness adjustment. This project demonstrates the practical application of machine learning and computer vision in creating intuitive, touchless interfaces.

## Features

The system implements the following features:

- **Hand Tracking**: Real-time hand detection and landmark extraction using MediaPipe
- **Angle-Based Finger Detection**: Robust finger state detection using geometric angle calculations
- **Gesture Recognition**: Recognition of multiple hand gestures (Open Palm, Fist, Index Finger, Two Fingers)
- **Mouse Movement Control**: Precise cursor movement controlled by index finger position
- **Mouse Click**: Pinch gesture detection for left-click functionality
- **Smooth Scrolling**: Two-finger gesture for vertical scrolling with deadzone and smoothing
- **Brightness Control**: System brightness adjustment using thumb-index finger distance
- **Safety Mechanism**: Gesture lock system to prevent accidental activation
- **Optimization**: Frame averaging, thresholds, and cooldown delays for smooth operation

## Technologies Used

- **Python 3.7+**: Core programming language
- **OpenCV**: Computer vision library for webcam capture and image processing
- **MediaPipe**: Google's framework for hand landmark detection
- **NumPy**: Numerical operations and coordinate interpolation
- **PyAutoGUI**: Cross-platform mouse and keyboard automation
- **screen-brightness-control**: Windows system brightness control
- **time**: Module for timing and cooldown management

## Project File Structure

```
gesture_control/
├── main.py                  # Main application loop and orchestration
├── hand_tracking.py         # MediaPipe initialization and landmark extraction
├── finger_detection.py      # Angle-based finger state detection
├── gesture_recognition.py   # Gesture classification logic
├── mouse_control.py         # Mouse movement, click, and scroll functionality
├── gesture_lock.py          # Safety mechanism for enabling/disabling control
├── brightness_control.py    # System brightness control using pinch distance
├── utils.py                 # Utility functions (angle calculation, coordinate mapping)
├── requirements.txt         # Python package dependencies
└── README.md               # Project documentation
```

### File Descriptions

- **main.py**: Orchestrates the entire system, handles webcam capture, coordinates all modules, and manages visual display
- **hand_tracking.py**: Initializes MediaPipe Hands solution and extracts 21 hand landmarks with pixel coordinate conversion
- **finger_detection.py**: Determines finger UP/DOWN states using angle calculations between landmark triplets
- **gesture_recognition.py**: Maps finger configurations to gesture names (Open Palm, Fist, Index Finger Only, Two Fingers)
- **mouse_control.py**: Implements mouse cursor movement, click detection via pinch, and smooth scrolling with two-finger gesture
- **gesture_lock.py**: Manages control enable/disable state with hold duration tracking for safety
- **brightness_control.py**: Controls system brightness by mapping thumb-index distance to brightness percentage
- **utils.py**: Provides reusable utility functions including angle calculation and coordinate interpolation

## How the System Works

The system operates through the following workflow:

1. **Webcam Input**: The system captures live video frames from the default webcam at 640x480 resolution
2. **Frame Preprocessing**: Frames are flipped horizontally for mirror effect and converted from BGR to RGB for MediaPipe processing
3. **Hand Landmark Detection**: MediaPipe Hands processes each frame to detect hand presence and extract 21 landmark coordinates
4. **Coordinate Conversion**: Normalized landmark coordinates (0.0-1.0) are converted to pixel coordinates using frame dimensions
5. **Finger Detection**: Angle calculations between landmark triplets determine which fingers are extended (UP) or bent (DOWN)
6. **Gesture Recognition**: Finger states are analyzed to classify the current gesture using predefined rules
7. **Safety Check**: Gesture lock mechanism verifies if control is enabled before executing system actions
8. **System Actions**: Based on detected gesture and control state, the system executes:
   - Mouse cursor movement (Index Finger gesture)
   - Mouse click (Pinch gesture)
   - Scrolling (Two Fingers gesture)
   - Brightness adjustment (Open Palm gesture with pinch distance)
9. **Visual Feedback**: Real-time display shows detected gestures, control status, finger count, and system state
10. **Optimization**: Frame averaging, movement thresholds, and cooldown delays ensure smooth, stable operation

## Gestures and Their Functions

| Gesture | Description | Function |
|---------|-------------|----------|
| **Open Palm** | All five fingers extended | Enable gesture control (hold for 2 seconds) |
| **Fist** | All fingers closed | Disable gesture control (hold for 2 seconds) |
| **Index Finger** | Only index finger extended | Mouse cursor movement |
| **Pinch** | Thumb and index finger close together | Mouse left-click |
| **Two Fingers** | Index and middle fingers extended | Vertical scrolling |
| **Pinch Distance** | Thumb-index distance (in Open Palm mode) | Brightness control (closer = darker, farther = brighter) |

## Safety Mechanism

The Gesture Lock system provides a critical safety feature to prevent accidental system control:

- **Default State**: Control starts **DISABLED** when the application launches
- **Activation**: Users must hold "Open Palm" gesture for 2 seconds to enable control
- **Deactivation**: Users can hold "Fist" gesture for 2 seconds to disable control
- **Visual Feedback**: Clear on-screen indicators show "CONTROL ENABLED" (green) or "CONTROL DISABLED" (red)
- **Cooldown Protection**: 1-second cooldown prevents rapid toggling between states

This mechanism ensures that system control is only activated intentionally, preventing accidental mouse movements, clicks, or brightness changes when the application starts or when users are not actively using gestures.

## Optimization Techniques

The system employs several optimization techniques to ensure smooth, reliable operation:

### Smoothening
- **Frame Averaging**: Mouse cursor position is averaged over the last 3 frames to reduce jitter
- **Interpolation**: Gradual transitions between positions create fluid cursor movement
- **Brightness Smoothing**: Exponential smoothing prevents flickering during brightness adjustments

### Thresholds
- **Movement Threshold**: Minimum 2-pixel movement required to update cursor position
- **Scroll Deadzone**: 10-pixel deadzone ignores small hand movements
- **Brightness Threshold**: 5-pixel distance change required for brightness updates
- **Pinch Hysteresis**: Different thresholds for entering (40px) and exiting (50px) pinch state

### Cooldown Delays
- **Click Cooldown**: 0.5 seconds between mouse clicks prevents rapid-fire clicking
- **Scroll Cooldown**: 0.1 seconds between scroll actions prevents excessive scrolling
- **Lock Toggle Cooldown**: 1.0 seconds prevents rapid enable/disable toggling

### Noise Reduction
- **Position History**: Frame averaging filters out detection noise
- **Threshold Filtering**: Small movements below thresholds are ignored
- **Hysteresis**: Prevents rapid state changes near threshold boundaries

## Installation & Setup

### Prerequisites

- Python 3.7 or higher
- Webcam connected to your computer
- Windows operating system (for brightness control)
- pip package manager

### Installation Steps

1. **Clone or download the project** to your local machine

2. **Navigate to the project directory**:
   ```bash
   cd "gesture control project"
   ```

3. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   ```

4. **Activate the virtual environment**:
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

5. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

6. **Run the application**:
   ```bash
   python main.py
   ```

## Usage Instructions

### Starting the System

1. Ensure your webcam is connected and not being used by other applications
2. Run `python main.py` from the project directory
3. A window titled "Gesture Control" will open showing your webcam feed

### Enabling Control

1. Show an **Open Palm** gesture (all five fingers extended)
2. Hold the gesture for **2 seconds** until you see "CONTROL ENABLED" in green text
3. A progress bar will indicate the hold duration

### Performing Gestures

- **Mouse Movement**: Extend only your index finger and move your hand to control the cursor
- **Mouse Click**: Bring your thumb and index finger together (pinch) to click
- **Scrolling**: Extend index and middle fingers, then move your hand up or down to scroll
- **Brightness Control**: Show Open Palm gesture, then adjust the distance between thumb and index finger
  - Closer fingers = Lower brightness
  - Farther fingers = Higher brightness

### Disabling Control

1. Make a **Fist** gesture (all fingers closed)
2. Hold for **2 seconds** until you see "CONTROL DISABLED" in red text
3. System control will be disabled to prevent accidental actions

### Exiting the Application

Press the **'q' key** to quit the application cleanly.

## Limitations

The current implementation has the following limitations:

- **Lighting Requirements**: System requires adequate lighting for accurate hand detection
- **Single Hand Support**: Only one hand can be tracked at a time
- **Fixed Camera Position**: Works best with a stationary webcam setup
- **Windows Platform**: Brightness control is currently Windows-specific
- **Gesture Recognition**: Limited to predefined gestures (Open Palm, Fist, Index Finger, Two Fingers)
- **Background Interference**: Complex backgrounds may affect detection accuracy
- **Hand Distance**: Optimal performance requires hand to be within 30-60cm from camera

## Future Enhancements

Potential improvements and extensions for the system:

- **Multi-Hand Support**: Simultaneous tracking and control with both hands
- **Additional Gestures**: Support for more complex gestures and custom gesture definitions
- **Cross-Platform Brightness**: Extend brightness control to macOS and Linux
- **Volume Control**: Add system volume control using hand gestures
- **Keyboard Simulation**: Gesture-based keyboard shortcuts and text input
- **Gesture Customization**: User-configurable gesture mappings and sensitivity settings
- **Machine Learning**: Train custom gesture recognition models for improved accuracy
- **Mobile Support**: Port to mobile platforms with camera integration
- **Accessibility Features**: Enhanced support for users with mobility limitations

## Conclusion

The Gesture Control System demonstrates the practical application of computer vision and machine learning in creating intuitive human-computer interfaces. By leveraging MediaPipe's hand tracking capabilities and implementing robust gesture recognition algorithms, the system provides a natural, touchless method for computer control. The implementation includes essential safety mechanisms, optimization techniques, and user feedback systems to ensure reliable and user-friendly operation. This project showcases the potential of gesture-based interfaces as an alternative to traditional input methods, with applications in accessibility, gaming, presentations, and hands-free computing scenarios.

---

**Project Status**: Complete and Functional

**Last Updated**: 2024

**License**: Educational Use
