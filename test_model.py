"""
Model Diagnostic Script for Hand2Help
This script helps diagnose issues with your trained model
"""

import cv2
import numpy as np
from tensorflow.keras.models import load_model
import os

def test_model_basic():
    """Test basic model loading and structure"""
    print("=" * 60)
    print("1️⃣ TESTING MODEL LOADING")
    print("=" * 60)
    
    try:
        model = load_model("model/trained_model.h5")
        print("✅ Model loaded successfully!")
        print("\n📊 Model Summary:")
        model.summary()
        
        print("\n📐 Model Input Shape:", model.input_shape)
        print("📐 Model Output Shape:", model.output_shape)
        
        return model
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return None

def test_preprocessing_pipeline():
    """Test different preprocessing approaches"""
    print("\n" + "=" * 60)
    print("2️⃣ TESTING PREPROCESSING PIPELINE")
    print("=" * 60)
    
    # Create a dummy image
    dummy_img = np.random.randint(0, 255, (250, 250, 3), dtype=np.uint8)
    
    print("\n🔍 Testing different preprocessing methods:")
    
    # Method 1: BGR, no conversion
    img1 = cv2.resize(dummy_img, (64, 64))
    img1 = img1.astype('float32') / 255.0
    print(f"Method 1 (BGR, direct): Shape={img1.shape}, Range=[{img1.min():.3f}, {img1.max():.3f}]")
    
    # Method 2: BGR to RGB conversion
    img2 = cv2.resize(dummy_img, (64, 64))
    img2 = cv2.cvtColor(img2, cv2.COLOR_BGR2RGB)
    img2 = img2.astype('float32') / 255.0
    print(f"Method 2 (BGR→RGB): Shape={img2.shape}, Range=[{img2.min():.3f}, {img2.max():.3f}]")
    
    # Method 3: Grayscale
    img3 = cv2.resize(dummy_img, (64, 64))
    img3 = cv2.cvtColor(img3, cv2.COLOR_BGR2GRAY)
    img3 = img3.astype('float32') / 255.0
    print(f"Method 3 (Grayscale): Shape={img3.shape}, Range=[{img3.min():.3f}, {img3.max():.3f}]")
    
    return img1, img2, img3

def test_model_predictions(model):
    """Test model predictions with random inputs"""
    print("\n" + "=" * 60)
    print("3️⃣ TESTING MODEL PREDICTIONS")
    print("=" * 60)
    
    labels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']
    
    # Test with random images
    print("\n🎲 Testing with 5 random images:")
    for i in range(5):
        random_img = np.random.rand(1, 64, 64, 3).astype('float32')
        
        try:
            pred = model.predict(random_img, verbose=0)
            pred_idx = np.argmax(pred[0])
            confidence = pred[0][pred_idx]
            
            print(f"\nTest {i+1}:")
            print(f"  Predicted: {labels[pred_idx]}")
            print(f"  Confidence: {confidence*100:.2f}%")
            print(f"  All probabilities: {[f'{p*100:.1f}%' for p in pred[0]]}")
            
            # Check if model is too confident (might be overfitting)
            if confidence > 0.99:
                print("  ⚠️  WARNING: Very high confidence on random input - possible overfitting")
            
        except Exception as e:
            print(f"  ❌ Prediction error: {e}")

def test_with_webcam_frame(model):
    """Test with actual webcam frame"""
    print("\n" + "=" * 60)
    print("4️⃣ TESTING WITH WEBCAM")
    print("=" * 60)
    
    labels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']
    
    try:
        camera = cv2.VideoCapture(0)
        
        if not camera.isOpened():
            print("❌ Cannot access webcam")
            return
        
        print("📸 Capturing frame from webcam...")
        ret, frame = camera.read()
        camera.release()
        
        if not ret:
            print("❌ Failed to capture frame")
            return
        
        print("✅ Frame captured successfully")
        print(f"   Frame shape: {frame.shape}")
        
        # Extract ROI
        x1, y1, x2, y2 = 100, 100, 400, 400
        roi = frame[y1:y2, x1:x2]
        
        # Test both preprocessing methods
        print("\n🔬 Testing both preprocessing methods:")
        
        # Method 1: Direct BGR
        roi1 = cv2.resize(roi, (64, 64))
        roi1 = roi1.astype('float32') / 255.0
        roi1_input = np.expand_dims(roi1, axis=0)
        
        pred1 = model.predict(roi1_input, verbose=0)
        pred1_idx = np.argmax(pred1[0])
        
        print(f"\n  Method 1 (BGR):")
        print(f"    Predicted: {labels[pred1_idx]}")
        print(f"    Confidence: {pred1[0][pred1_idx]*100:.2f}%")
        
        # Method 2: BGR to RGB
        roi2 = cv2.resize(roi, (64, 64))
        roi2 = cv2.cvtColor(roi2, cv2.COLOR_BGR2RGB)
        roi2 = roi2.astype('float32') / 255.0
        roi2_input = np.expand_dims(roi2, axis=0)
        
        pred2 = model.predict(roi2_input, verbose=0)
        pred2_idx = np.argmax(pred2[0])
        
        print(f"\n  Method 2 (RGB):")
        print(f"    Predicted: {labels[pred2_idx]}")
        print(f"    Confidence: {pred2[0][pred2_idx]*100:.2f}%")
        
        if pred1_idx != pred2_idx:
            print("\n  ⚠️  WARNING: Different predictions! Check your training preprocessing.")
        
    except Exception as e:
        print(f"❌ Error: {e}")

def test_model_confidence_distribution(model):
    """Test confidence distribution"""
    print("\n" + "=" * 60)
    print("5️⃣ TESTING CONFIDENCE DISTRIBUTION")
    print("=" * 60)
    
    labels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']
    
    print("\n📊 Running 100 predictions on random inputs...")
    confidences = []
    
    for _ in range(100):
        random_img = np.random.rand(1, 64, 64, 3).astype('float32')
        pred = model.predict(random_img, verbose=0)
        confidence = np.max(pred[0])
        confidences.append(confidence)
    
    confidences = np.array(confidences)
    
    print(f"\n📈 Confidence Statistics:")
    print(f"   Mean: {confidences.mean()*100:.2f}%")
    print(f"   Std Dev: {confidences.std()*100:.2f}%")
    print(f"   Min: {confidences.min()*100:.2f}%")
    print(f"   Max: {confidences.max()*100:.2f}%")
    print(f"   Median: {np.median(confidences)*100:.2f}%")
    
    # Check for issues
    if confidences.mean() > 0.9:
        print("\n⚠️  WARNING: Very high average confidence on random inputs!")
        print("   This suggests the model might be overfitting or not properly trained.")
    
    if confidences.std() < 0.05:
        print("\n⚠️  WARNING: Very low confidence variation!")
        print("   Model might not be discriminating between different inputs.")

def check_training_recommendations(model):
    """Provide training recommendations"""
    print("\n" + "=" * 60)
    print("6️⃣ TRAINING RECOMMENDATIONS")
    print("=" * 60)
    
    print("\n✅ Recommended Training Preprocessing:")
    print("""
    # During training, use this preprocessing:
    def preprocess_training_image(img_path):
        img = cv2.imread(img_path)
        img = cv2.resize(img, (64, 64), interpolation=cv2.INTER_AREA)
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)  # Important!
        img = img.astype('float32') / 255.0
        return img
    
    # Data augmentation (recommended):
    from tensorflow.keras.preprocessing.image import ImageDataGenerator
    
    datagen = ImageDataGenerator(
        rotation_range=15,
        width_shift_range=0.1,
        height_shift_range=0.1,
        zoom_range=0.1,
        brightness_range=[0.8, 1.2],
        horizontal_flip=False,  # Don't flip for sign language!
        fill_mode='nearest'
    )
    """)
    
    print("\n✅ Recommended Model Architecture:")
    print("""
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
    
    model = Sequential([
        Conv2D(32, (3, 3), activation='relu', input_shape=(64, 64, 3)),
        MaxPooling2D(2, 2),
        Conv2D(64, (3, 3), activation='relu'),
        MaxPooling2D(2, 2),
        Conv2D(128, (3, 3), activation='relu'),
        MaxPooling2D(2, 2),
        Flatten(),
        Dense(256, activation='relu'),
        Dropout(0.5),  # Prevent overfitting
        Dense(10, activation='softmax')  # 10 classes (A-J)
    ])
    
    model.compile(
        optimizer='adam',
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    """)

def main():
    """Run all diagnostic tests"""
    print("\n" + "🔬" * 30)
    print("HAND2HELP MODEL DIAGNOSTIC TOOL")
    print("🔬" * 30)
    
    # Test 1: Load model
    model = test_model_basic()
    
    if model is None:
        print("\n❌ Cannot proceed without model. Please check model path.")
        return
    
    # Test 2: Preprocessing
    test_preprocessing_pipeline()
    
    # Test 3: Predictions
    test_model_predictions(model)
    
    # Test 4: Webcam
    test_with_webcam_frame(model)
    
    # Test 5: Confidence distribution
    test_model_confidence_distribution(model)
    
    # Test 6: Recommendations
    check_training_recommendations(model)
    
    print("\n" + "=" * 60)
    print("✅ DIAGNOSTIC COMPLETE")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Review the warnings above")
    print("2. Check if preprocessing matches your training")
    print("3. Consider retraining if confidence is too high/low on random inputs")
    print("4. Test with actual hand sign images")
    print("5. Run the improved app: streamlit run app_improved.py")

if __name__ == "__main__":
    main()
