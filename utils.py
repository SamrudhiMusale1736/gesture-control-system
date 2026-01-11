"""
Utility Functions
=================
Helper functions used across the gesture control system.
Includes angle calculation and coordinate mapping utilities.
"""

import math
import numpy as np


def calculate_angle(point_a, point_b, point_c):
    """
    Calculate the angle between three points (A, B, C) where B is the vertex.
    
    Uses vector dot product and arccos to compute the angle.
    This method is robust and works regardless of hand orientation.
    
    Args:
        point_a: Dictionary with 'x' and 'y' keys (first point)
        point_b: Dictionary with 'x' and 'y' keys (vertex point)
        point_c: Dictionary with 'x' and 'y' keys (third point)
    
    Returns:
        float: Angle in degrees (0-180)
    """
    # Create vectors from vertex B to points A and C
    # Vector BA: from B to A
    vector_ba = [point_a["x"] - point_b["x"], point_a["y"] - point_b["y"]]
    # Vector BC: from B to C
    vector_bc = [point_c["x"] - point_b["x"], point_c["y"] - point_b["y"]]
    
    # Calculate dot product: BA · BC
    dot_product = vector_ba[0] * vector_bc[0] + vector_ba[1] * vector_bc[1]
    
    # Calculate magnitudes (lengths) of vectors
    magnitude_ba = math.sqrt(vector_ba[0]**2 + vector_ba[1]**2)
    magnitude_bc = math.sqrt(vector_bc[0]**2 + vector_bc[1]**2)
    
    # Avoid division by zero
    if magnitude_ba == 0 or magnitude_bc == 0:
        return 0
    
    # Calculate cosine of angle using dot product formula
    # cos(angle) = (BA · BC) / (|BA| * |BC|)
    cos_angle = dot_product / (magnitude_ba * magnitude_bc)
    
    # Clamp cos_angle to [-1, 1] to avoid numerical errors
    cos_angle = max(-1.0, min(1.0, cos_angle))
    
    # Calculate angle in radians, then convert to degrees
    angle_radians = math.acos(cos_angle)
    angle_degrees = math.degrees(angle_radians)
    
    return angle_degrees


def clamp_coordinate(value, min_val, max_val):
    """
    Clamp a coordinate value between min and max bounds.
    
    Args:
        value: The coordinate value to clamp
        min_val: Minimum allowed value
        max_val: Maximum allowed value
    
    Returns:
        int: Clamped coordinate value
    """
    return int(min(max(value, min_val), max_val))


def map_coordinates(value, from_min, from_max, to_min, to_max):
    """
    Map a value from one coordinate range to another using linear interpolation.
    
    Args:
        value: Value in the source range
        from_min: Minimum of source range
        from_max: Maximum of source range
        to_min: Minimum of target range
        to_max: Maximum of target range
    
    Returns:
        float: Mapped value in target range
    """
    return np.interp(value, [from_min, from_max], [to_min, to_max])

