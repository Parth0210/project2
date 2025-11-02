import cv2
import numpy as np
import streamlit as st
import mediapipe as mp
from tensorflow.keras.models import load_model
from collections import deque, Counter

# =========================
# 1️⃣ Load Model
# =========================
model = load_model("model/trained_model.h5")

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
    min_tracking_confidence=0.5
)
mp_drawing = mp.solutions.drawing_utils

# =========================
# 3️⃣ Prediction Smoothing Setup
# =========================
# Store last N predictions for temporal smoothing
prediction_buffer = deque(maxlen=10)
confidence_buffer = deque(maxlen=10)

# Confidence threshold - only show predictions above this
CONFIDENCE_THRESHOLD = 0.70
# Minimum percentage of hand that should be in ROI
MIN_HAND_IN_ROI = 0.85  # 85% of landmarks should be inside

# =========================
# 4️⃣ Streamlit UI
# =========================
st.title("✋ Hand2Help – Sign Detection")
st.markdown("**Instructions:** Place your hand fully inside the green box to detect sign language letters.")

# Settings in sidebar
st.sidebar.header("⚙️ Settings")
confidence_threshold = st.sidebar.slider("Confidence Threshold", 0.5, 0.95, 0.70, 0.05)
show_debug = st.sidebar.checkbox("Show Debug Info", value=True)
use_smoothing = st.sidebar.checkbox("Use Temporal Smoothing", value=True)

run = st.checkbox("Start Webcam")

FRAME_WINDOW = st.image([])
camera = cv2.VideoCapture(0)

# Define fixed ROI box coordinates
x1, y1, x2, y2 = 50, 50, 300, 300

# =========================
# 5️⃣ Helper Functions
# =========================
def get_smoothed_prediction(predictions_list, confidences_list):
    """
    Apply temporal smoothing by taking the most common prediction
    from recent frames with high confidence
    """
    if not predictions_list:
        return None, 0.0

    # Filter predictions by confidence
    valid_predictions = [p for p, c in zip(predictions_list, confidences_list)
                        if c >= confidence_threshold]

    if not valid_predictions:
        return None, 0.0

    # Get most common prediction
    counter = Counter(valid_predictions)
    most_common_pred = counter.most_common(1)[0][0]

    # Calculate average confidence for this prediction
    avg_confidence = np.mean([c for p, c in zip(predictions_list, confidences_list)
                             if p == most_common_pred])

    return most_common_pred, avg_confidence

def check_hand_in_roi(hand_landmarks, w, h, x1, y1, x2, y2):
    """
    Check what percentage of hand landmarks are within ROI
    Returns: (percentage_inside, center_x, center_y)
    """
    inside_count = 0
    total_landmarks = len(hand_landmarks.landmark)

    cx_sum, cy_sum = 0, 0

    for lm in hand_landmarks.landmark:
        cx, cy = int(lm.x * w), int(lm.y * h)
        cx_sum += cx
        cy_sum += cy

        if x1 < cx < x2 and y1 < cy < y2:
            inside_count += 1

    percentage_inside = inside_count / total_landmarks
    center_x = cx_sum // total_landmarks
    center_y = cy_sum // total_landmarks

    return percentage_inside, center_x, center_y

# =========================
# 6️⃣ Main Loop
# =========================
frame_count = 0

while run:
    ret, frame = camera.read()
    if not ret:
        st.warning("⚠️ Cannot access camera.")
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    frame_count += 1

    # Extract Region of Interest (ROI)
    roi = frame[y1:y2, x1:x2]

    # Convert to RGB for Mediapipe
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    hand_detected = False
    hand_in_box = False
    prediction_text = ""
    confidence = 0.0
    debug_info = []

    # =========================
    # 7️⃣ Detect and Predict
    # =========================
    if results.multi_hand_landmarks:
        hand_detected = True

        for hand_landmarks in results.multi_hand_landmarks:
            # Draw landmarks on the frame
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Check percentage of hand inside ROI
            pct_inside, hand_cx, hand_cy = check_hand_in_roi(
                hand_landmarks, w, h, x1, y1, x2, y2
            )

            debug_info.append(f"Hand in ROI: {pct_inside*100:.0f}%")

            # Predict only when sufficient hand is inside ROI
            if pct_inside >= MIN_HAND_IN_ROI:
                hand_in_box = True

                if roi.size != 0:
                    try:
                        # Preprocess ROI
                        roi_resized = cv2.resize(roi, (64, 64))  # must match model input
                        roi_normalized = roi_resized.astype('float32') / 255.0
                        roi_input = np.expand_dims(roi_normalized, axis=0)

                        # Get prediction
                        pred = model.predict(roi_input, verbose=0)

                        if len(pred) > 0:
                            pred_idx = np.argmax(pred[0])
                            pred_confidence = float(pred[0][pred_idx])
                            pred_label = labels[pred_idx]

                            debug_info.append(f"Raw Pred: {pred_label} ({pred_confidence:.2f})")

                            # Only accept predictions above threshold
                            if pred_confidence >= confidence_threshold:
                                if use_smoothing:
                                    # Add to buffer for smoothing
                                    prediction_buffer.append(pred_label)
                                    confidence_buffer.append(pred_confidence)

                                    # Get smoothed prediction
                                    smoothed_pred, smoothed_conf = get_smoothed_prediction(
                                        list(prediction_buffer),
                                        list(confidence_buffer)
                                    )

                                    if smoothed_pred:
                                        prediction_text = smoothed_pred
                                        confidence = smoothed_conf
                                else:
                                    prediction_text = pred_label
                                    confidence = pred_confidence
                            else:
                                debug_info.append("⚠️ Confidence too low")

                    except Exception as e:
                        debug_info.append(f"Error: {str(e)}")
                        print("Prediction error:", e)
            else:
                # Clear buffers when hand moves out
                if use_smoothing:
                    prediction_buffer.clear()
                    confidence_buffer.clear()
                debug_info.append("⚠️ Move hand fully inside box")
    else:
        debug_info.append("❌ No hand detected")
        # Clear buffers when no hand detected
        if use_smoothing:
            prediction_buffer.clear()
            confidence_buffer.clear()

    # =========================
    # 8️⃣ Draw ROI and Prediction
    # =========================
    # Color coding: Green = good detection, Yellow = hand detected but not in box, Red = no hand
    if hand_in_box and prediction_text:
        color = (0, 255, 0)  # Green
        box_label = "✓ Detecting"
    elif hand_detected:
        color = (0, 255, 255)  # Yellow
        box_label = "⚠ Position Hand"
    else:
        color = (0, 0, 255)  # Red
        box_label = "✋ Show Hand"

    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)

    # Draw box label
    cv2.putText(frame, box_label, (x1, y1 - 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

    # Show prediction text only when confident
    if prediction_text:
        # Large prediction text
        cv2.putText(frame, f"{prediction_text}", (x1 + 80, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 2.0, (0, 255, 0), 4)

        # Confidence bar
        bar_width = int((x2 - x1) * confidence)
        cv2.rectangle(frame, (x1, y2 + 10), (x1 + bar_width, y2 + 30), (0, 255, 0), -1)
        cv2.rectangle(frame, (x1, y2 + 10), (x2, y2 + 30), (255, 255, 255), 2)
        cv2.putText(frame, f"{confidence*100:.0f}%", (x1, y2 + 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    # Show debug info
    if show_debug and debug_info:
        y_offset = h - 30
        for info in reversed(debug_info[-5:]):  # Show last 5 debug messages
            cv2.putText(frame, info, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            y_offset -= 20

    # Display frame
    FRAME_WINDOW.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

camera.release()
