# =============================================================================
# 🌱 Crop Disease Prediction - Flask Backend API
# =============================================================================

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import load_model, Sequential
from tensorflow.keras.layers import Dense, Dropout, GlobalAveragePooling2D, BatchNormalization
from tensorflow.keras.applications import MobileNetV2
import pickle
import cv2
from datetime import datetime
import logging

# Import utility functions
from utils import preprocess_image, get_disease_info, get_management_advice

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables for model and class names
model = None
class_names = []
model_card = {}

# =============================================================================
# 🎯 MODEL LOADING
# =============================================================================

def load_ai_model():
    """Load the trained model with compatibility fix"""
    global model, class_names, model_card
    
    try:
        logger.info("🔄 Loading AI model with compatibility fix...")
        
        model_path = 'model/crop_disease_model.h5'
        class_names_path = 'model/class_names.pkl'
        model_card_path = 'model/model_card.pkl'
        
        # Load class names first
        with open(class_names_path, 'rb') as f:
            class_names = pickle.load(f)
            
        # Load model card
        with open(model_card_path, 'rb') as f:
            model_card = pickle.load(f)
        
        logger.info(f"🌱 Number of classes: {len(class_names)}")
        logger.info("🏗️ Building model architecture from scratch...")
        
        # Method: Build model architecture and load weights only
        from tensorflow.keras.applications import MobileNetV2
        from tensorflow.keras.models import Sequential
        from tensorflow.keras.layers import Dense, Dropout, GlobalAveragePooling2D, BatchNormalization
        
        # Recreate the exact same architecture as trained in Colab
        base_model = MobileNetV2(
            include_top=False,
            weights='imagenet',
            input_shape=(224, 224, 3)
        )
        base_model.trainable = False
        
        # Build the same model architecture
        model = Sequential([
            base_model,
            GlobalAveragePooling2D(),
            Dropout(0.2),
            Dense(256, activation='relu'),
            BatchNormalization(),
            Dropout(0.3),
            Dense(len(class_names), activation='softmax')  # Dynamic output based on classes
        ])
        
        # Load weights only (bypasses architecture loading issues)
        logger.info("📦 Loading model weights...")
        model.load_weights(model_path)
        
        # Compile the model
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
            
        logger.info(f"✅ Model loaded successfully with compatibility fix!")
        logger.info(f"📊 Original accuracy: {model_card.get('validation_accuracy', 'N/A')}")
        
    except Exception as e:
        logger.error(f"❌ Error loading model: {str(e)}")
        
        # Try one more fallback - create a simple model for demo
        logger.info("🔄 Trying fallback demo model...")
        try:
            from tensorflow.keras.applications import MobileNetV2
            model = MobileNetV2(weights='imagenet')
            class_names = ["Demo Mode - Using ImageNet classes"]
            model_card = {'model_name': 'Demo Fallback Model'}
            logger.info("✅ Loaded demo model as fallback")
        except Exception as fallback_error:
            logger.error(f"❌ Fallback also failed: {fallback_error}")
            raise e
# =============================================================================
# 🏠 ROUTES
# =============================================================================

@app.route('/')
def home():
    """Home page with API information"""
    return jsonify({
        'message': '🌱 Crop Disease Prediction API',
        'version': '1.0',
        'status': 'active',
        'endpoints': {
            '/predict': 'POST - Upload image for disease prediction',
            '/health': 'GET - API health check',
            '/info': 'GET - Model information'
        }
    })

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'model_loaded': model is not None
    })

@app.route('/info')
def model_info():
    """Get model information"""
    return jsonify({
        'model_name': model_card.get('model_name', 'Crop Disease Model'),
        'architecture': model_card.get('architecture', 'MobileNetV2'),
        'total_classes': len(class_names),
        'classes': class_names,
        'validation_accuracy': model_card.get('validation_accuracy'),
        'training_samples': model_card.get('training_samples'),
        'input_shape': model_card.get('input_shape')
    })

@app.route('/predict', methods=['POST'])
def predict_disease():
    """
    Predict crop disease from uploaded image
    Expected: POST request with image file
    """
    try:
        # Check if model is loaded
        if model is None:
            return jsonify({'error': 'Model not loaded'}), 500

        # Check if image file is provided
        if 'file' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['file']
        
        # Check if file is selected
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        # Check file type
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
        if not ('.' in file.filename and 
                file.filename.rsplit('.', 1)[1].lower() in allowed_extensions):
            return jsonify({'error': 'Invalid file type. Use: PNG, JPG, JPEG'}), 400

        logger.info(f"📸 Processing image: {file.filename}")

        # Preprocess image
        try:
            processed_image = preprocess_image(file)
        except Exception as e:
            return jsonify({'error': f'Image processing failed: {str(e)}'}), 400

        # Make prediction
        predictions = model.predict(processed_image)
        predicted_class_idx = np.argmax(predictions[0])
        confidence = float(predictions[0][predicted_class_idx])
        
        # Get predicted class name
        predicted_class = class_names[predicted_class_idx]
        
        logger.info(f"🎯 Prediction: {predicted_class} ({confidence:.2%})")

        # Get disease information and management advice
        disease_info = get_disease_info(predicted_class)
        management_advice = get_management_advice(predicted_class)

        # Prepare response
        response = {
            'success': True,
            'prediction': {
                'disease': predicted_class,
                'confidence': confidence,
                'crop': disease_info['crop'],
                'severity': disease_info['severity'],
                'is_healthy': 'healthy' in predicted_class.lower()
            },
            'disease_info': disease_info,
            'management_advice': management_advice,
            'timestamp': datetime.now().isoformat()
        }

        return jsonify(response)

    except Exception as e:
        logger.error(f"❌ Prediction error: {str(e)}")
        return jsonify({
            'error': f'Prediction failed: {str(e)}',
            'success': False
        }), 500

@app.route('/predict/batch', methods=['POST'])
def batch_predict():
    """Batch prediction for multiple images"""
    # This can be implemented later for multiple image processing
    return jsonify({'error': 'Batch prediction not implemented yet'}), 501

# =============================================================================
# 🚀 ERROR HANDLERS
# =============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

# =============================================================================
# 🎯 MAIN APPLICATION
# =============================================================================

if __name__ == '__main__':
    # Load model before starting server
    print("🚀 Starting Crop Disease Prediction API...")
    load_ai_model()
    
    # Start Flask development server
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        threaded=True
    )
else:
    # For production (e.g., Gunicorn)
    load_ai_model()