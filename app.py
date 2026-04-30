import os
import io
import json
import base64
import numpy as np
import cv2
from PIL import Image, ImageEnhance, ImageFilter
from flask import Flask, request, jsonify
from flask_cors import CORS

# Optional TensorFlow integration
try:
    import tensorflow as tf
    from tensorflow.keras.applications import MobileNetV2
    from tensorflow.keras.applications.mobilenet_v2 import preprocess_input, decode_predictions
    from tensorflow.keras.preprocessing import image as keras_image
    print("Loading Keras Model...")
    # Load model once on startup to save time
    model = MobileNetV2(weights='imagenet')
    print("Model loaded successfully.")
    TF_AVAILABLE = True
except ImportError:
    print("TensorFlow not installed or failed to load. AI Analysis will be disabled.")
    TF_AVAILABLE = False

app = Flask(__name__)
CORS(app)

def apply_pillow_adjustments(img, brightness, contrast, saturation, blur, hue=0):
    """ Apply core image adjustments using Pillow (Python Imaging Library) """
    
    if brightness != 0:
        # Range is -100 to 100, normalize to 0 to 2
        factor = (brightness + 100) / 100.0
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(factor)
        
    if contrast != 0:
        factor = (contrast + 100) / 100.0
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(factor)
        
    if saturation != 0:
        factor = (saturation + 100) / 100.0
        enhancer = ImageEnhance.Color(img)
        img = enhancer.enhance(factor)
        
    if blur > 0:
        img = img.filter(ImageFilter.GaussianBlur(blur))
        
    if hue != 0:
        # Pillow doesn't have a direct hue rotate, but we can do it via HSV conversion in numpy
        # However, for simplicity and speed, let's use OpenCV for hue rotation below
        pass
        
    return img

def apply_opencv_filters(cv_img, filter_name, hue=0):
    """ Apply advanced computer vision filters using OpenCV """
    
    # Apply Hue rotation if specified
    if hue != 0:
        hsv = cv2.cvtColor(cv_img, cv2.COLOR_RGB2HSV)
        # Hue in OpenCV is 0-179
        h, s, v = cv2.split(hsv)
        
        # Shift hue (hue ranges from -180 to 180 in our UI)
        shift = int(hue / 2) # map -180...180 to -90...90
        
        h_new = h.astype(np.int16) + shift
        h_new = np.mod(h_new, 180).astype(np.uint8)
        
        hsv = cv2.merge([h_new, s, v])
        cv_img = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)

    if not filter_name:
        return cv_img
        
    if filter_name == 'grayscale':
        gray = cv2.cvtColor(cv_img, cv2.COLOR_RGB2GRAY)
        return cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)
        
    elif filter_name == 'vintage':
        sepia_filter = np.array([[0.393, 0.769, 0.189],
                                 [0.349, 0.686, 0.168],
                                 [0.272, 0.534, 0.131]])
        sepia_img = cv2.transform(cv_img, sepia_filter)
        return np.clip(sepia_img, 0, 255).astype(np.uint8)
        
    elif filter_name == 'cyberpunk':
        # Increase saturation and shift hue towards pink/cyan
        hsv = cv2.cvtColor(cv_img, cv2.COLOR_RGB2HSV)
        h, s, v = cv2.split(hsv)
        s = cv2.multiply(s, 1.5) # boost saturation
        s = np.clip(s, 0, 255).astype(np.uint8)
        
        # Shift hue by 90 degrees (45 in opencv)
        h_new = h.astype(np.int16) + 45
        h_new = np.mod(h_new, 180).astype(np.uint8)
        
        hsv = cv2.merge([h_new, s, v])
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
        
    elif filter_name == 'cinematic':
        # Darker, desaturated, slight teal/orange
        hsv = cv2.cvtColor(cv_img, cv2.COLOR_RGB2HSV)
        h, s, v = cv2.split(hsv)
        s = cv2.multiply(s, 0.8) # reduce saturation
        s = np.clip(s, 0, 255).astype(np.uint8)
        v = cv2.multiply(v, 0.9) # reduce brightness
        v = np.clip(v, 0, 255).astype(np.uint8)
        hsv = cv2.merge([h, s, v])
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)

    elif filter_name == 'polaroid':
        # Bright, slight sepia tone
        sepia_filter = np.array([[0.393, 0.769, 0.189],
                                 [0.349, 0.686, 0.168],
                                 [0.272, 0.534, 0.131]])
        sepia = cv2.transform(cv_img, sepia_filter)
        sepia = np.clip(sepia, 0, 255).astype(np.uint8)
        
        # Blend original with sepia 30%
        return cv2.addWeighted(cv_img, 0.7, sepia, 0.3, 0)
        
    elif filter_name == 'invert':
        return cv2.bitwise_not(cv_img)
        
    elif filter_name == 'edge_detect':
        gray = cv2.cvtColor(cv_img, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 100, 200)
        return cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)
        
    elif filter_name == 'sketch':
        gray = cv2.cvtColor(cv_img, cv2.COLOR_RGB2GRAY)
        inv_gray = cv2.bitwise_not(gray)
        blur = cv2.GaussianBlur(inv_gray, (21, 21), 0)
        sketch = cv2.divide(gray, 255 - blur, scale=256)
        return cv2.cvtColor(sketch, cv2.COLOR_GRAY2RGB)
        
    return cv_img

def apply_tf_keras_ai(cv_img):
    """ Apply Deep Learning Analysis using Keras/TensorFlow """
    if not TF_AVAILABLE:
        return cv_img

    # Resize for MobileNetV2
    img_resized = cv2.resize(cv_img, (224, 224))
    x = keras_image.img_to_array(img_resized)
    x = np.expand_dims(x, axis=0)
    x = preprocess_input(x)
    
    preds = model.predict(x)
    decoded = decode_predictions(preds, top=3)[0]
    
    # Draw predictions on the image using OpenCV
    result_img = cv_img.copy()
    y_offset = 50
    
    # Add a dark overlay at top for text visibility
    overlay = result_img.copy()
    cv2.rectangle(overlay, (0, 0), (result_img.shape[1], 150), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.6, result_img, 0.4, 0, result_img)
    
    # Calculate responsive font size
    font_scale = max(0.5, result_img.shape[1] / 1000)
    thickness = max(1, int(font_scale * 2))
    
    cv2.putText(result_img, "AI Analysis (TensorFlow/Keras):", (20, 40), 
                cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 255, 255), thickness, cv2.LINE_AA)
                
    for i, (imagenet_id, label, prob) in enumerate(decoded):
        text = f"{label}: {prob*100:.2f}%"
        y_pos = int(40 + (i+1) * 35 * (font_scale/0.8))
        cv2.putText(result_img, text, (20, y_pos), 
                    cv2.FONT_HERSHEY_SIMPLEX, font_scale * 0.8, (255, 255, 255), thickness, cv2.LINE_AA)
                    
    return result_img

@app.route('/process', methods=['POST'])
def process_image():
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
            
        file = request.files['image']
        adjustments = json.loads(request.form.get('adjustments', '{}'))
        
        # Read image using Pillow
        img = Image.open(file.stream).convert('RGB')
        
        # 1. PILLOW Adjustments (Most used for sliders)
        brightness = float(adjustments.get('brightness', 0))
        contrast = float(adjustments.get('contrast', 0))
        saturation = float(adjustments.get('saturation', 0))
        blur = float(adjustments.get('blur', 0))
        hue = float(adjustments.get('hue', 0))
        
        img = apply_pillow_adjustments(img, brightness, contrast, saturation, blur)
        
        # Convert PIL to OpenCV format (numpy array)
        cv_img = np.array(img)
        
        # 2. OpenCV Filters & Hue Rotation
        filter_name = adjustments.get('filter', '')
        # Always run opencv if hue is set or filter is selected
        if filter_name or hue != 0:
            cv_img = apply_opencv_filters(cv_img, filter_name, hue)
            
        # 3. TensorFlow/Keras AI Analysis
        if adjustments.get('ai_analyze', False):
            cv_img = apply_tf_keras_ai(cv_img)
            
        # Convert back to Pillow for easy saving
        result_pil = Image.fromarray(cv_img)
        
        # Save to buffer and base64 encode
        buffered = io.BytesIO()
        result_pil.save(buffered, format="JPEG", quality=95)
        img_str = base64.b64encode(buffered.getvalue()).decode('utf-8')
        
        return jsonify({
            'status': 'success',
            'image': f'data:image/jpeg;base64,{img_str}'
        })
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
