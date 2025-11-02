# 🚀 Quick Start Guide - Hand2Help

## Installation

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install streamlit opencv-python numpy mediapipe tensorflow
```

---

## Running the Application

### Option 1: Run Improved Version (Recommended)

```bash
streamlit run app_improved.py
```

### Option 2: Replace Original and Run

```bash
# Backup original
cp app.py app_original.py

# Use improved version
cp app_improved.py app.py

# Run
streamlit run app.py
```

---

## First Time Setup

### 1. Check Your Model

Make sure your model file exists:
```bash
ls model/trained_model.h5
```

If not found, update the path in the code:
```python
model = load_model("path/to/your/model.h5")
```

### 2. Verify Model Input/Output

Your model should:
- **Input**: `(batch_size, 64, 64, 3)` - RGB images
- **Output**: `(batch_size, 10)` - 10 classes for A-J

If different, see `ADVANCED_CONFIG.md` for adjustments.

### 3. Test Camera

```python
# Quick camera test
import cv2
cap = cv2.VideoCapture(0)
ret, frame = cap.read()
if ret:
    print("✅ Camera working!")
else:
    print("❌ Camera not found. Try VideoCapture(1) or (2)")
cap.release()
```

---

## Usage Instructions

### Step-by-Step:

1. **Start the app**: `streamlit run app_improved.py`

2. **Click "Start Webcam"** checkbox

3. **Position your hand**:
   - Place hand inside the colored box
   - Ensure entire hand is visible
   - Keep hand steady

4. **Make a gesture**:
   - Form a clear sign language letter (A-J)
   - Hold for 1-2 seconds
   - Wait for green box and prediction

5. **Read the result**:
   - Letter appears above the box
   - Confidence percentage shown
   - Green box = successful detection

---

## Troubleshooting

### ❌ Camera Not Working

**Problem**: "Cannot access camera" message

**Solutions**:
```python
# Try different camera index
camera = cv2.VideoCapture(1)  # or 2, 3, etc.

# Check permissions (Linux)
sudo usermod -a -G video $USER

# Check permissions (Mac)
# System Preferences → Security & Privacy → Camera
```

---

### ❌ No Predictions Showing

**Problem**: Box turns green but no letter appears

**Solutions**:

1. **Lower confidence threshold**:
```python
CONFIDENCE_THRESHOLD = 0.60  # From 0.75
```

2. **Enable debug mode**: Check "Show Debug Info" to see confidence scores

3. **Check model compatibility**: Verify RGB vs BGR, input size

---

### ❌ Wrong Predictions

**Problem**: Shows incorrect letters

**Solutions**:

1. **Verify color space**:
```python
# Make sure this line exists in preprocess_roi:
roi_rgb = cv2.cvtColor(roi_resized, cv2.COLOR_BGR2RGB)
```

2. **Increase confidence threshold**:
```python
CONFIDENCE_THRESHOLD = 0.85  # From 0.75
```

3. **Check model training**: Ensure model was trained on similar data

---

### ❌ Predictions Flickering

**Problem**: Letter changes rapidly

**Solutions**:

1. **Increase stability frames**:
```python
STABILITY_FRAMES = 8  # From 5
```

2. **Hold gesture longer**: Keep hand steady for 2-3 seconds

---

### ❌ Hand Not Detected

**Problem**: Box stays red even with hand visible

**Solutions**:

1. **Lower detection confidence**:
```python
min_detection_confidence=0.5  # From 0.7
```

2. **Improve lighting**: Use brighter room or natural light

3. **Check hand visibility**: Ensure hand is clearly visible, not blurry

---

### ❌ Slow Performance

**Problem**: Laggy video, low FPS

**Solutions**:

1. **Lower camera resolution**:
```python
camera.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
```

2. **Process fewer frames**:
```python
# Add frame skipping
if frame_count % 2 == 0:  # Process every 2nd frame
    # Do prediction
```

3. **Close other applications**: Free up CPU/GPU resources

---

## Testing Your Setup

### Test 1: Camera Test
```bash
# Run this Python script
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.read()[0] else 'Camera Failed'); cap.release()"
```

### Test 2: Model Test
```bash
# Run this Python script
python -c "from tensorflow.keras.models import load_model; m = load_model('model/trained_model.h5'); print(f'Model loaded: {m.input_shape} -> {m.output_shape}')"
```

### Test 3: Dependencies Test
```bash
# Check all imports
python -c "import streamlit, cv2, numpy, mediapipe, tensorflow; print('✅ All dependencies OK')"
```

---

## Expected Behavior

### ✅ Correct Behavior:

1. **No hand**: Red box, "NO HAND DETECTED"
2. **Hand outside box**: Yellow box, "MOVE HAND INTO BOX"
3. **Hand in box, analyzing**: Orange box, "ANALYZING..."
4. **Successful detection**: Green box, shows letter + confidence

### ⏱️ Timing:

- **Detection delay**: 0.5-1.5 seconds (normal)
- **Prediction stability**: 1-2 seconds to show stable result
- **Frame rate**: 20-30 FPS (normal)

---

## Quick Configuration Changes

### Make it Faster (Less Accurate):
```python
CONFIDENCE_THRESHOLD = 0.65
STABILITY_FRAMES = 3
ROI_COVERAGE_THRESHOLD = 0.75
```

### Make it More Accurate (Slower):
```python
CONFIDENCE_THRESHOLD = 0.85
STABILITY_FRAMES = 8
ROI_COVERAGE_THRESHOLD = 0.90
```

### For Low-End Hardware:
```python
camera.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
STABILITY_FRAMES = 3
```

---

## Getting Help

### Check These Files:

1. **FIXES_EXPLANATION.md** - Detailed explanation of all fixes
2. **COMPARISON.md** - Original vs improved code comparison
3. **ADVANCED_CONFIG.md** - Advanced configuration options

### Debug Mode:

Enable "Show Debug Info" checkbox to see:
- Hand coverage percentage
- Raw confidence scores
- Prediction stability status
- Error messages

### Common Issues Checklist:

- [ ] Model file exists at correct path
- [ ] Camera permissions granted
- [ ] All dependencies installed
- [ ] Python 3.8+ being used
- [ ] Good lighting conditions
- [ ] Plain background behind hand
- [ ] Hand fully visible in frame

---

## Next Steps

### 1. Test with All Gestures
Try each letter A-J and verify accuracy

### 2. Adjust Parameters
Fine-tune based on your specific needs (see ADVANCED_CONFIG.md)

### 3. Add More Features
- Word detection from letter sequences
- Save detected words to file
- Add sound feedback
- Multi-hand support

### 4. Improve Model
If predictions are still inaccurate:
- Collect more training data
- Retrain with data augmentation
- Try different model architectures

---

## Performance Benchmarks

### Expected Performance:

| Hardware | FPS | Detection Time | Notes |
|----------|-----|----------------|-------|
| High-end PC | 30 | 0.5-1.0s | Smooth, real-time |
| Mid-range Laptop | 20-25 | 1.0-1.5s | Good performance |
| Low-end Laptop | 15-20 | 1.5-2.0s | Usable, some lag |
| Raspberry Pi 4 | 10-15 | 2.0-3.0s | Slow but functional |

---

## Success Criteria

Your setup is working correctly if:

✅ Camera opens without errors  
✅ Hand landmarks are drawn on video  
✅ Box changes color based on hand position  
✅ Predictions appear within 1-2 seconds  
✅ Predictions are stable (not flickering)  
✅ Predictions are accurate for known gestures  
✅ Confidence scores are above 75%  
✅ No errors in terminal/console  

---

## Support

If you're still having issues:

1. **Check debug mode** for error messages
2. **Review FIXES_EXPLANATION.md** for detailed explanations
3. **Try different configurations** from ADVANCED_CONFIG.md
4. **Verify model compatibility** with your training setup

Good luck with your Hand2Help project! 🎉
