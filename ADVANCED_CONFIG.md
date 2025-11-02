# Advanced Configuration Guide

## 🎛️ Tunable Parameters

### 1. Confidence Threshold

```python
CONFIDENCE_THRESHOLD = 0.75  # Default: 75%
```

**What it does:** Minimum confidence score required to show a prediction

**Tuning guide:**
- **0.60-0.70**: More predictions, less accurate (good for testing)
- **0.75-0.80**: Balanced (recommended for production)
- **0.85-0.95**: Very strict, only shows very confident predictions

**When to adjust:**
- Model gives too few predictions → Lower to 0.65-0.70
- Model gives wrong predictions → Increase to 0.85-0.90

---

### 2. Stability Frames

```python
STABILITY_FRAMES = 5  # Default: 5 frames
```

**What it does:** Number of consecutive frames needed for stable prediction

**Tuning guide:**
- **3-4 frames**: Faster response, less stable (0.1-0.15 seconds)
- **5-7 frames**: Balanced (0.15-0.25 seconds)
- **8-10 frames**: Very stable, slower response (0.25-0.35 seconds)

**When to adjust:**
- Predictions flicker too much → Increase to 7-10
- Response too slow → Decrease to 3-4

---

### 3. ROI Coverage Threshold

```python
ROI_COVERAGE_THRESHOLD = 0.85  # Default: 85%
```

**What it does:** Percentage of hand landmarks that must be inside ROI

**Tuning guide:**
- **0.70-0.75**: More lenient, easier to trigger
- **0.80-0.85**: Balanced (recommended)
- **0.90-0.95**: Very strict, requires perfect positioning

**When to adjust:**
- Hard to get predictions → Lower to 0.75
- Getting predictions with partial hand → Increase to 0.90

---

### 4. Mediapipe Detection Confidence

```python
min_detection_confidence=0.7  # Default: 0.7
min_tracking_confidence=0.7   # Default: 0.7
```

**What it does:** Confidence threshold for hand detection

**Tuning guide:**
- **0.5-0.6**: Detects hands more easily, more false positives
- **0.7-0.8**: Balanced (recommended)
- **0.9**: Very strict, only clear hands detected

**When to adjust:**
- Hand not detected → Lower to 0.5-0.6
- False hand detections → Increase to 0.8-0.9

---

### 5. Camera Settings

```python
camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
camera.set(cv2.CAP_PROP_FPS, 30)
```

**Tuning guide:**
- **Low-end systems**: 320x240 @ 15 FPS
- **Standard**: 640x480 @ 30 FPS (recommended)
- **High-end**: 1280x720 @ 30 FPS

**When to adjust:**
- Lag/slow performance → Lower resolution/FPS
- Better quality needed → Increase resolution

---

## 🔧 Model-Specific Adjustments

### If Your Model Uses Different Input Size

```python
# In preprocess_roi function, change:
def preprocess_roi(roi, target_size=(128, 128)):  # Change from (64, 64)
    # ... rest of code
```

### If Your Model Was Trained on BGR (Not RGB)

```python
# In preprocess_roi function, comment out:
# roi_rgb = cv2.cvtColor(roi_resized, cv2.COLOR_BGR2RGB)
# And use:
roi_rgb = roi_resized  # Keep as BGR
```

### If Your Model Uses Different Normalization

```python
# Standard normalization (current):
roi_normalized = roi_rgb.astype('float32') / 255.0

# ImageNet normalization:
mean = np.array([0.485, 0.456, 0.406])
std = np.array([0.229, 0.224, 0.225])
roi_normalized = (roi_rgb.astype('float32') / 255.0 - mean) / std

# Custom range [-1, 1]:
roi_normalized = (roi_rgb.astype('float32') / 127.5) - 1.0
```

### If Your Model Has More/Fewer Classes

```python
# Update labels list:
labels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']
```

---

## 🎨 UI Customization

### Change ROI Box Size

```python
# Default: 250x250 box at (50, 50)
x1, y1, x2, y2 = 50, 50, 300, 300

# Larger box: 400x400
x1, y1, x2, y2 = 50, 50, 450, 450

# Centered box (for 640x480 frame):
box_size = 300
x1 = (640 - box_size) // 2
y1 = (480 - box_size) // 2
x2 = x1 + box_size
y2 = y1 + box_size
```

### Change Box Colors

```python
# Current colors:
GREEN = (0, 255, 0)      # Good prediction
ORANGE = (255, 165, 0)   # Analyzing
YELLOW = (255, 255, 0)   # Hand detected
RED = (0, 0, 255)        # No hand

# Custom colors (BGR format):
BLUE = (255, 0, 0)
PURPLE = (255, 0, 255)
CYAN = (255, 255, 0)
```

### Change Text Size and Position

```python
# Prediction text:
cv2.putText(frame, f"Sign: {prediction_text}", 
            (x1, y1 - 10),                    # Position
            cv2.FONT_HERSHEY_SIMPLEX,         # Font
            1.5,                               # Size (change this)
            (0, 255, 0),                      # Color
            4)                                 # Thickness (change this)
```

---

## ⚡ Performance Optimization

### For Slow Systems

```python
# 1. Reduce camera resolution
camera.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)

# 2. Process every Nth frame
frame_count = 0
PROCESS_EVERY_N_FRAMES = 2  # Process every 2nd frame

if frame_count % PROCESS_EVERY_N_FRAMES == 0:
    # Do prediction
    pass

# 3. Reduce stability frames
STABILITY_FRAMES = 3
```

### For Better Accuracy (Slower)

```python
# 1. Higher resolution
camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# 2. More stability frames
STABILITY_FRAMES = 10

# 3. Higher confidence threshold
CONFIDENCE_THRESHOLD = 0.85

# 4. Better interpolation
roi_resized = cv2.resize(roi, target_size, interpolation=cv2.INTER_CUBIC)
```

---

## 🐛 Debugging Options

### Enable Verbose Logging

```python
# Add at top of file:
import logging
logging.basicConfig(level=logging.DEBUG)

# In prediction section:
logging.debug(f"Prediction: {pred_label}, Confidence: {confidence}")
logging.debug(f"Hand coverage: {coverage}")
```

### Save Problematic Frames

```python
# When prediction is wrong, save the frame:
if confidence < CONFIDENCE_THRESHOLD:
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    cv2.imwrite(f"debug_frames/low_conf_{timestamp}.jpg", roi)
```

### Show All Prediction Probabilities

```python
# Instead of just showing top prediction:
pred = model.predict(roi_input, verbose=0)
top_5_idx = np.argsort(pred[0])[-5:][::-1]

debug_info.append("Top 5 predictions:")
for idx in top_5_idx:
    debug_info.append(f"  {labels[idx]}: {pred[0][idx]*100:.1f}%")
```

---

## 📊 Recommended Configurations

### Configuration 1: Fast & Responsive
```python
CONFIDENCE_THRESHOLD = 0.70
STABILITY_FRAMES = 3
ROI_COVERAGE_THRESHOLD = 0.75
min_detection_confidence = 0.6
camera_resolution = (640, 480)
```
**Best for:** Testing, demos, fast-paced interactions

---

### Configuration 2: Balanced (Recommended)
```python
CONFIDENCE_THRESHOLD = 0.75
STABILITY_FRAMES = 5
ROI_COVERAGE_THRESHOLD = 0.85
min_detection_confidence = 0.7
camera_resolution = (640, 480)
```
**Best for:** Production use, general applications

---

### Configuration 3: Accurate & Stable
```python
CONFIDENCE_THRESHOLD = 0.85
STABILITY_FRAMES = 8
ROI_COVERAGE_THRESHOLD = 0.90
min_detection_confidence = 0.8
camera_resolution = (1280, 720)
```
**Best for:** High-accuracy requirements, professional use

---

### Configuration 4: Low-End Hardware
```python
CONFIDENCE_THRESHOLD = 0.70
STABILITY_FRAMES = 3
ROI_COVERAGE_THRESHOLD = 0.80
min_detection_confidence = 0.6
camera_resolution = (320, 240)
PROCESS_EVERY_N_FRAMES = 2
```
**Best for:** Raspberry Pi, old laptops, limited resources

---

## 🔬 Experimental Features

### Multi-Hand Detection

```python
# Change max_num_hands:
hands = mp_hands.Hands(
    max_num_hands=2,  # Detect 2 hands
    # ... other settings
)

# Process both hands:
if results.multi_hand_landmarks:
    for idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
        # Process each hand separately
        pass
```

### Gesture Sequences

```python
# Track sequence of gestures:
gesture_sequence = []

if prediction_text:
    gesture_sequence.append(prediction_text)
    
    # Check for specific sequences:
    if gesture_sequence[-3:] == ['H', 'E', 'Y']:
        st.success("Detected word: HEY!")
```

### Confidence-Based Feedback

```python
# Different feedback based on confidence:
if confidence > 0.95:
    feedback = "Excellent! 🎯"
elif confidence > 0.85:
    feedback = "Good! ✅"
elif confidence > 0.75:
    feedback = "OK 👍"
else:
    feedback = "Try again 🔄"
```

---

## 📝 Configuration Template

Create a `config.py` file:

```python
# config.py
class Config:
    # Model settings
    MODEL_PATH = "model/trained_model.h5"
    INPUT_SIZE = (64, 64)
    LABELS = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']
    
    # Detection settings
    CONFIDENCE_THRESHOLD = 0.75
    STABILITY_FRAMES = 5
    ROI_COVERAGE_THRESHOLD = 0.85
    
    # Mediapipe settings
    MIN_DETECTION_CONFIDENCE = 0.7
    MIN_TRACKING_CONFIDENCE = 0.7
    
    # Camera settings
    CAMERA_WIDTH = 640
    CAMERA_HEIGHT = 480
    CAMERA_FPS = 30
    
    # ROI settings
    ROI_X1 = 50
    ROI_Y1 = 50
    ROI_X2 = 300
    ROI_Y2 = 300
    
    # UI settings
    SHOW_DEBUG = False
    SHOW_LANDMARKS = True
    
# Then import in main file:
from config import Config
```

This makes it easy to switch between configurations!
