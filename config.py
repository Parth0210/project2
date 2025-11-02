"""
Configuration file for Hand2Help Sign Language Detection
Adjust these parameters based on your model's performance
"""

# =========================
# MODEL CONFIGURATION
# =========================

# Path to your trained model
MODEL_PATH = "model/trained_model.h5"

# Labels corresponding to your model's output classes
# IMPORTANT: Order must match your model's training labels
LABELS = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']

# Model input size (width, height)
# Must match the size your model was trained on
MODEL_INPUT_SIZE = (64, 64)

# =========================
# DETECTION THRESHOLDS
# =========================

# Minimum confidence for showing predictions (0.0 - 1.0)
# Higher = stricter, fewer false positives
# Lower = more lenient, more predictions shown
# Recommended: 0.70 - 0.85
CONFIDENCE_THRESHOLD = 0.75

# Minimum percentage of hand landmarks that must be in ROI (0.0 - 1.0)
# Higher = entire hand must be visible
# Lower = partial hand detection allowed
# Recommended: 0.80 - 0.90
ROI_COVERAGE_THRESHOLD = 0.85

# Number of consecutive frames for prediction stability
# Higher = more stable but slower response
# Lower = faster but more jittery
# Recommended: 3 - 7
STABILITY_FRAMES = 5

# Percentage of frames in buffer that must agree (0.0 - 1.0)
# Higher = more consistent predictions required
# Lower = accepts more variation
# Recommended: 0.60 - 0.80
STABILITY_CONSISTENCY = 0.60

# =========================
# MEDIAPIPE CONFIGURATION
# =========================

# Minimum confidence for hand detection (0.0 - 1.0)
# Higher = fewer false hand detections
# Lower = detects hands more easily
# Recommended: 0.5 - 0.8
MIN_DETECTION_CONFIDENCE = 0.7

# Minimum confidence for hand tracking (0.0 - 1.0)
# Higher = more stable tracking
# Lower = tracks hands more easily
# Recommended: 0.5 - 0.8
MIN_TRACKING_CONFIDENCE = 0.7

# Maximum number of hands to detect
# For sign language, usually 1 or 2
MAX_NUM_HANDS = 1

# =========================
# CAMERA CONFIGURATION
# =========================

# Camera index (usually 0 for default camera)
CAMERA_INDEX = 0

# Camera resolution
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

# Camera FPS
CAMERA_FPS = 30

# =========================
# ROI (Region of Interest) CONFIGURATION
# =========================

# ROI box coordinates (x1, y1, x2, y2)
# Adjust based on your camera resolution
# Format: (left, top, right, bottom)
ROI_X1 = 100
ROI_Y1 = 100
ROI_X2 = 400
ROI_Y2 = 400

# ROI box colors (B, G, R format for OpenCV)
COLOR_GOOD_DETECTION = (0, 255, 0)      # Green
COLOR_PARTIAL_DETECTION = (255, 165, 0)  # Orange
COLOR_NO_DETECTION = (0, 0, 255)         # Red

# =========================
# PREPROCESSING CONFIGURATION
# =========================

# Color space conversion
# Set to True if your model was trained on RGB images
# Set to False if your model was trained on BGR images
CONVERT_BGR_TO_RGB = True

# Interpolation method for resizing
# Options: cv2.INTER_AREA, cv2.INTER_LINEAR, cv2.INTER_CUBIC
# INTER_AREA is best for downscaling
INTERPOLATION_METHOD = "INTER_AREA"

# Normalization range
# Most models use [0, 1], some use [-1, 1]
NORMALIZE_MIN = 0.0
NORMALIZE_MAX = 1.0

# =========================
# UI CONFIGURATION
# =========================

# Streamlit page configuration
PAGE_TITLE = "Hand2Help"
PAGE_ICON = "✋"
LAYOUT = "wide"

# Display options
SHOW_CONFIDENCE = True
SHOW_COVERAGE = True
SHOW_LANDMARKS = True
SHOW_FPS = False

# Text display settings
FONT_SCALE_PREDICTION = 1.5
FONT_SCALE_CONFIDENCE = 0.7
FONT_SCALE_COVERAGE = 0.6
FONT_THICKNESS_PREDICTION = 3
FONT_THICKNESS_INFO = 2

# =========================
# PRESET CONFIGURATIONS
# =========================

def get_strict_config():
    """
    Strict configuration - fewer false positives
    Use when you want high accuracy, don't mind missing some signs
    """
    return {
        'CONFIDENCE_THRESHOLD': 0.85,
        'ROI_COVERAGE_THRESHOLD': 0.90,
        'STABILITY_FRAMES': 7,
        'STABILITY_CONSISTENCY': 0.70,
        'MIN_DETECTION_CONFIDENCE': 0.8,
    }

def get_lenient_config():
    """
    Lenient configuration - more predictions
    Use when you want to catch more signs, okay with some false positives
    """
    return {
        'CONFIDENCE_THRESHOLD': 0.60,
        'ROI_COVERAGE_THRESHOLD': 0.75,
        'STABILITY_FRAMES': 3,
        'STABILITY_CONSISTENCY': 0.50,
        'MIN_DETECTION_CONFIDENCE': 0.5,
    }

def get_balanced_config():
    """
    Balanced configuration - default settings
    Good starting point for most use cases
    """
    return {
        'CONFIDENCE_THRESHOLD': 0.75,
        'ROI_COVERAGE_THRESHOLD': 0.85,
        'STABILITY_FRAMES': 5,
        'STABILITY_CONSISTENCY': 0.60,
        'MIN_DETECTION_CONFIDENCE': 0.7,
    }

def get_fast_config():
    """
    Fast response configuration - quick predictions
    Use when you want immediate feedback, okay with some jitter
    """
    return {
        'CONFIDENCE_THRESHOLD': 0.70,
        'ROI_COVERAGE_THRESHOLD': 0.80,
        'STABILITY_FRAMES': 2,
        'STABILITY_CONSISTENCY': 0.50,
        'MIN_DETECTION_CONFIDENCE': 0.6,
    }

# =========================
# APPLY PRESET (OPTIONAL)
# =========================

# Uncomment one of these to use a preset configuration:

# Apply strict configuration
# globals().update(get_strict_config())

# Apply lenient configuration
# globals().update(get_lenient_config())

# Apply balanced configuration (default)
# globals().update(get_balanced_config())

# Apply fast configuration
# globals().update(get_fast_config())

# =========================
# VALIDATION
# =========================

def validate_config():
    """Validate configuration parameters"""
    errors = []
    
    # Check thresholds are in valid range
    if not 0.0 <= CONFIDENCE_THRESHOLD <= 1.0:
        errors.append("CONFIDENCE_THRESHOLD must be between 0.0 and 1.0")
    
    if not 0.0 <= ROI_COVERAGE_THRESHOLD <= 1.0:
        errors.append("ROI_COVERAGE_THRESHOLD must be between 0.0 and 1.0")
    
    if not 0.0 <= STABILITY_CONSISTENCY <= 1.0:
        errors.append("STABILITY_CONSISTENCY must be between 0.0 and 1.0")
    
    if not 0.0 <= MIN_DETECTION_CONFIDENCE <= 1.0:
        errors.append("MIN_DETECTION_CONFIDENCE must be between 0.0 and 1.0")
    
    if not 0.0 <= MIN_TRACKING_CONFIDENCE <= 1.0:
        errors.append("MIN_TRACKING_CONFIDENCE must be between 0.0 and 1.0")
    
    # Check positive integers
    if STABILITY_FRAMES < 1:
        errors.append("STABILITY_FRAMES must be at least 1")
    
    if MAX_NUM_HANDS < 1:
        errors.append("MAX_NUM_HANDS must be at least 1")
    
    # Check ROI coordinates
    if ROI_X1 >= ROI_X2:
        errors.append("ROI_X1 must be less than ROI_X2")
    
    if ROI_Y1 >= ROI_Y2:
        errors.append("ROI_Y1 must be less than ROI_Y2")
    
    # Check model input size
    if len(MODEL_INPUT_SIZE) != 2:
        errors.append("MODEL_INPUT_SIZE must be a tuple of (width, height)")
    
    if MODEL_INPUT_SIZE[0] < 1 or MODEL_INPUT_SIZE[1] < 1:
        errors.append("MODEL_INPUT_SIZE dimensions must be positive")
    
    # Check labels
    if not LABELS or len(LABELS) == 0:
        errors.append("LABELS list cannot be empty")
    
    return errors

# Run validation
if __name__ == "__main__":
    errors = validate_config()
    if errors:
        print("❌ Configuration errors found:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("✅ Configuration is valid!")
        print(f"\nCurrent settings:")
        print(f"  Confidence Threshold: {CONFIDENCE_THRESHOLD}")
        print(f"  Coverage Threshold: {ROI_COVERAGE_THRESHOLD}")
        print(f"  Stability Frames: {STABILITY_FRAMES}")
        print(f"  Detection Confidence: {MIN_DETECTION_CONFIDENCE}")
        print(f"  Labels: {LABELS}")
