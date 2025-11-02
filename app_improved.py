import cv2
import numpy as np
import streamlit as st
import mediapipe as mp
from tensorflow.keras.models import load_model
from collections import deque

# =========================
# 1️⃣ Load Model
# =========================
@st.cache_resource
def load_sign_model():
    """Load model with caching to avoid reloading"""
    return load_model("model/trained_model.h5")

model = load_sign_model()

# Make sure label list matches your trained model output neurons
labels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']

# =========================
# 2️⃣ Mediapipe Setup
# =========================
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,  # Increased for better detection
    min_tracking_confidence=0.7
)
mp_drawing = mp.solutions.drawing_utils

# =========================
# 3️⃣ Configuration
# =========================
CONFIDENCE_THRESHOLD = 0.75  # Only show predictions above 75% confidence
STABILITY_FRAMES = 5  # Number of consistent frames before showing prediction
ROI_COVERAGE_THRESHOLD = 0.85  # 85% of hand landmarks must be in ROI

# Prediction smoothing buffer
prediction_buffer = deque(maxlen=STABILITY_FRAMES)

# =========================
# 4️⃣ Helper Functions
# =========================
def preprocess_roi(roi, target_size=(64, 64)):
    """
    Properly preprocess ROI for model prediction
    """
    if roi is None or roi.size == 0:
        return None
    
    try:
        # Resize to model input size
        roi_resized = cv2.resize(roi, target_size, interpolation=cv2.INTER_AREA)
        
        # Convert to RGB if needed (model might expect RGB)
        roi_rgb = cv2.cvtColor(roi_resized, cv2.COLOR_BGR2RGB)
        
        # Normalize to [0, 1]
        roi_normalized = roi_rgb.astype('float32') / 255.0
        
        # Add batch dimension
        roi_input = np.expand_dims(roi_normalized, axis=0)
        
        return roi_input
    except Exception as e:
        st.error(f"Preprocessing error: {e}")
        return None

def check_hand_in_roi(hand_landmarks, x1, y1, x2, y2, w, h):
    """
    Check if hand is sufficiently inside ROI
    Returns: (is_inside, coverage_percentage)
    """
    landmarks_inside = 0
    total_landmarks = len(hand_landmarks.landmark)
    
    for lm in hand_landmarks.landmark:
        cx, cy = int(lm.x * w), int(lm.y * h)
        if x1 < cx < x2 and y1 < cy < y2:
            landmarks_inside += 1
    
    coverage = landmarks_inside / total_landmarks
    is_inside = coverage >= ROI_COVERAGE_THRESHOLD
    
    return is_inside, coverage

def get_stable_prediction(prediction_buffer):
    """
    Get most common prediction from buffer for stability
    """
    if len(prediction_buffer) < STABILITY_FRAMES:
        return None
    
    # Count occurrences
    from collections import Counter
    counts = Counter(prediction_buffer)
    most_common = counts.most_common(1)[0]
    
    # Return only if it appears in majority of frames
    if most_common[1] >= STABILITY_FRAMES * 0.6:  # 60% consistency
        return most_common[0]
    return None

# =========================
# 5️⃣ Streamlit UI
# =========================
st.set_page_config(page_title="Hand2Help", page_icon="✋", layout="wide")

st.title("✋ Hand2Help – Bidirectional Sign Language Chatbot")
st.markdown("### Real-time Sign Language Detection")

col1, col2 = st.columns([2, 1])

with col1:
    run = st.checkbox("🎥 Start Webcam", value=False)
    
with col2:
    confidence_display = st.empty()
    coverage_display = st.empty()

FRAME_WINDOW = st.image([])

# Status indicators
status_col1, status_col2, status_col3 = st.columns(3)
with status_col1:
    prediction_display = st.empty()
with status_col2:
    instruction_display = st.empty()
with status_col3:
    detected_text = st.empty()

# Define fixed ROI box coordinates
x1, y1, x2, y2 = 100, 100, 400, 400

# =========================
# 6️⃣ Main Loop
# =========================
if run:
    camera = cv2.VideoCapture(0)
    
    # Set camera properties for better quality
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    camera.set(cv2.CAP_PROP_FPS, 30)
    
    while run:
        ret, frame = camera.read()
        if not ret:
            st.warning("⚠️ Cannot access camera. Please check camera permissions.")
            break

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape

        # Extract Region of Interest (ROI)
        roi = frame[y1:y2, x1:x2].copy()

        # Convert to RGB for Mediapipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)

        hand_detected = False
        full_hand_in_box = False
        prediction_text = ""
        confidence = 0.0
        coverage = 0.0

        # =========================
        # 7️⃣ Detect and Predict
        # =========================
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                hand_detected = True
                
                # Draw landmarks on the frame
                mp_drawing.draw_landmarks(
                    frame, 
                    hand_landmarks, 
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                    mp_drawing.DrawingSpec(color=(255, 255, 255), thickness=2)
                )

                # Check if hand is sufficiently inside ROI
                full_hand_in_box, coverage = check_hand_in_roi(
                    hand_landmarks, x1, y1, x2, y2, w, h
                )

                # Predict only when hand fully inside ROI
                if full_hand_in_box:
                    roi_input = preprocess_roi(roi)
                    
                    if roi_input is not None:
                        try:
                            # Get prediction
                            pred = model.predict(roi_input, verbose=0)
                            
                            if len(pred) > 0:
                                pred_idx = np.argmax(pred[0])
                                confidence = float(pred[0][pred_idx])
                                
                                # Only accept high confidence predictions
                                if confidence >= CONFIDENCE_THRESHOLD:
                                    pred_label = labels[pred_idx]
                                    
                                    # Add to buffer for stability
                                    prediction_buffer.append(pred_label)
                                    
                                    # Get stable prediction
                                    stable_pred = get_stable_prediction(prediction_buffer)
                                    if stable_pred:
                                        prediction_text = stable_pred
                                else:
                                    # Clear buffer if confidence too low
                                    prediction_buffer.clear()
                        except Exception as e:
                            st.error(f"Prediction error: {e}")
                            prediction_buffer.clear()
                else:
                    # Clear buffer when hand moves out
                    prediction_buffer.clear()

        # =========================
        # 8️⃣ Draw ROI and Feedback
        # =========================
        # ROI box color based on state
        if full_hand_in_box and prediction_text:
            color = (0, 255, 0)  # Green - Good detection
            box_label = "✓ DETECTING"
        elif hand_detected and not full_hand_in_box:
            color = (255, 165, 0)  # Orange - Hand partially in box
            box_label = "⚠ POSITION HAND"
        else:
            color = (0, 0, 255)  # Red - No hand detected
            box_label = "✋ PLACE HAND HERE"

        # Draw ROI rectangle
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
        
        # Draw box label
        cv2.putText(frame, box_label, (x1, y1 - 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        # Show prediction text with confidence
        if full_hand_in_box and prediction_text and confidence >= CONFIDENCE_THRESHOLD:
            # Large prediction text
            cv2.putText(frame, f"Sign: {prediction_text}", (x1 + 10, y1 + 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
            
            # Confidence percentage
            cv2.putText(frame, f"Confidence: {confidence*100:.1f}%", (x1 + 10, y1 + 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        # Coverage indicator
        if hand_detected:
            coverage_text = f"Coverage: {coverage*100:.0f}%"
            cv2.putText(frame, coverage_text, (x1 + 10, y2 - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        # Display frame
        FRAME_WINDOW.image(frame)
        
        # Update status displays
        if prediction_text and confidence >= CONFIDENCE_THRESHOLD:
            prediction_display.success(f"🎯 Detected: **{prediction_text}**")
            confidence_display.metric("Confidence", f"{confidence*100:.1f}%")
            instruction_display.info("✓ Hold steady for best results")
        elif hand_detected and not full_hand_in_box:
            prediction_display.warning("⚠️ Position your hand inside the box")
            instruction_display.info(f"Coverage: {coverage*100:.0f}% (need {ROI_COVERAGE_THRESHOLD*100:.0f}%)")
        else:
            prediction_display.info("👋 Show your hand sign in the box")
            instruction_display.info("Place your entire hand within the green box")

    camera.release()
else:
    st.info("👆 Click 'Start Webcam' to begin sign detection")
    st.markdown("""
    ### Instructions:
    1. Click the checkbox above to start your webcam
    2. Position your hand inside the colored box
    3. Make a sign language gesture (A-J)
    4. Hold steady for accurate detection
    5. The system will display the detected letter with confidence score
    
    ### Tips for Better Detection:
    - Ensure good lighting
    - Keep your entire hand inside the box
    - Hold the gesture steady for 1-2 seconds
    - Avoid background clutter
    - Make clear, distinct gestures
    """)
