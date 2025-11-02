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
    counter = Counter(prediction_buffer)
    most_common = counter.most_common(1)
    
    if most_common:
        pred_label, count = most_common[0]
        # Only return if it appears in majority of frames
        if count >= STABILITY_FRAMES * 0.6:
            return pred_label
    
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
    show_debug = st.checkbox("🔍 Show Debug Info", value=False)

st.markdown("---")

# Display area
FRAME_WINDOW = st.empty()
info_placeholder = st.empty()

# Define fixed ROI box coordinates
x1, y1, x2, y2 = 50, 50, 300, 300

# =========================
# 6️⃣ Main Loop
# =========================
if run:
    camera = cv2.VideoCapture(0)
    
    # Set camera properties for better quality
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    camera.set(cv2.CAP_PROP_FPS, 30)
    
    frame_count = 0
    
    while run:
        ret, frame = camera.read()
        if not ret:
            st.warning("⚠️ Cannot access camera. Please check camera permissions.")
            break

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        frame_count += 1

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
        debug_info = []

        # =========================
        # 7️⃣ Detect and Predict
        # =========================
        if results.multi_hand_landmarks:
            hand_detected = True
            
            for hand_landmarks in results.multi_hand_landmarks:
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
                
                debug_info.append(f"Hand Coverage: {coverage*100:.1f}%")

                # Predict only when hand fully inside ROI
                if full_hand_in_box and roi.size != 0:
                    # Preprocess ROI
                    roi_input = preprocess_roi(roi)
                    
                    if roi_input is not None:
                        try:
                            # Get prediction
                            pred = model.predict(roi_input, verbose=0)
                            
                            if len(pred) > 0:
                                pred_idx = np.argmax(pred[0])
                                confidence = float(pred[0][pred_idx])
                                
                                debug_info.append(f"Raw Confidence: {confidence*100:.1f}%")
                                
                                # Only accept high confidence predictions
                                if confidence >= CONFIDENCE_THRESHOLD:
                                    pred_label = labels[pred_idx]
                                    
                                    # Add to buffer for stability
                                    prediction_buffer.append(pred_label)
                                    
                                    # Get stable prediction
                                    stable_pred = get_stable_prediction(prediction_buffer)
                                    
                                    if stable_pred:
                                        prediction_text = stable_pred
                                        debug_info.append(f"Stable Prediction: {stable_pred}")
                                    else:
                                        debug_info.append("Waiting for stable prediction...")
                                else:
                                    prediction_buffer.clear()
                                    debug_info.append(f"Low confidence ({confidence*100:.1f}%)")
                        except Exception as e:
                            debug_info.append(f"Prediction error: {str(e)}")
                            prediction_buffer.clear()
                else:
                    # Clear buffer when hand moves out
                    prediction_buffer.clear()
                    if not full_hand_in_box:
                        debug_info.append("⚠️ Hand not fully in ROI box")

        # =========================
        # 8️⃣ Draw ROI and Prediction
        # =========================
        # ROI box color based on state
        if full_hand_in_box and prediction_text:
            color = (0, 255, 0)  # Green - good prediction
            box_label = "✓ DETECTING"
        elif full_hand_in_box:
            color = (255, 165, 0)  # Orange - hand in box but no prediction
            box_label = "⏳ ANALYZING..."
        elif hand_detected:
            color = (255, 255, 0)  # Yellow - hand detected but not in box
            box_label = "⚠️ MOVE HAND INTO BOX"
        else:
            color = (0, 0, 255)  # Red - no hand detected
            box_label = "❌ NO HAND DETECTED"

        # Draw ROI rectangle
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
        
        # Draw box label
        cv2.putText(frame, box_label, (x1, y1 - 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        # Show prediction text only when stable and confident
        if prediction_text:
            # Large prediction text
            cv2.putText(frame, f"Sign: {prediction_text}", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 4)
            
            # Confidence indicator
            if confidence > 0:
                cv2.putText(frame, f"{confidence*100:.0f}%", (x2 - 80, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        # Add instructions
        cv2.putText(frame, "Place your hand inside the box", (10, h - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        # Display frame
        FRAME_WINDOW.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), channels="RGB", use_column_width=True)
        
        # Show debug info
        if show_debug:
            debug_text = "\n".join(debug_info) if debug_info else "No debug info"
            info_placeholder.text(f"Frame: {frame_count}\n{debug_text}")
        elif prediction_text:
            info_placeholder.success(f"🎯 Detected Sign: **{prediction_text}** (Confidence: {confidence*100:.0f}%)")
        else:
            info_placeholder.info("👋 Show a sign language gesture inside the green box")

    camera.release()
    prediction_buffer.clear()
else:
    st.info("👆 Click 'Start Webcam' to begin sign language detection")
    st.markdown("""
    ### Instructions:
    1. Click the **Start Webcam** checkbox above
    2. Position your hand inside the colored box
    3. Make a clear sign language gesture (A-J)
    4. Wait for the system to detect and display the letter
    
    ### Tips for Better Detection:
    - ✅ Ensure good lighting
    - ✅ Keep your entire hand inside the box
    - ✅ Hold the gesture steady for 1-2 seconds
    - ✅ Use a plain background if possible
    - ❌ Avoid rapid movements
    """)
