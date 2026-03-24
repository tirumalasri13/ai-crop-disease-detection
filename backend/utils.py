# =============================================================================
# 🛠️ Utility Functions for Crop Disease Prediction
# =============================================================================

import numpy as np
import tensorflow as tf
from tensorflow.keras.preprocessing import image
import cv2
from PIL import Image
import io

# =============================================================================
# 🖼️ IMAGE PROCESSING
# =============================================================================

def preprocess_image(file_stream):
    """
    Preprocess uploaded image for model prediction
    """
    # Read image file
    img = Image.open(file_stream)
    
    # Convert to RGB if necessary
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    # Resize image to match model input size (224x224 for MobileNetV2)
    img = img.resize((224, 224))
    
    # Convert to numpy array
    img_array = image.img_to_array(img)
    
    # Normalize pixel values to [0, 1]
    img_array = img_array / 255.0
    
    # Add batch dimension
    img_array = np.expand_dims(img_array, axis=0)
    
    return img_array

def validate_image_size(file_stream, max_size_mb=5):
    """
    Validate image size before processing
    """
    # Check file size
    file_stream.seek(0, 2)  # Seek to end
    file_size = file_stream.tell()
    file_stream.seek(0)  # Reset stream position
    
    max_size = max_size_mb * 1024 * 1024  # Convert to bytes
    
    if file_size > max_size:
        raise ValueError(f"Image size exceeds {max_size_mb}MB limit")
    
    return True

# =============================================================================
# 🌱 DISEASE INFORMATION
# =============================================================================

def get_disease_info(disease_name):
    """
    Get detailed information about a specific disease
    """
    disease_name_lower = disease_name.lower()
    
    # Default information structure
    info = {
        'name': disease_name,
        'crop': 'Unknown',
        'scientific_name': '',
        'symptoms': [],
        'causes': [],
        'severity': 'Medium',
        'spread_method': [],
        'prevention': []
    }
    
    # Tomato Diseases
    if 'tomato' in disease_name_lower:
        info['crop'] = 'Tomato'
        
        if 'early blight' in disease_name_lower:
            info.update({
                'scientific_name': 'Alternaria solani',
                'symptoms': ['Dark spots with concentric rings', 'Yellowing leaves', 'Leaf drop'],
                'causes': ['Fungus', 'Warm humid weather', 'Poor air circulation'],
                'severity': 'High',
                'spread_method': ['Wind', 'Rain splashes', 'Infected seeds'],
                'prevention': ['Crop rotation', 'Proper spacing', 'Fungicide application']
            })
            
        elif 'late blight' in disease_name_lower:
            info.update({
                'scientific_name': 'Phytophthora infestans',
                'symptoms': ['Water-soaked lesions', 'White mold growth', 'Rapid plant collapse'],
                'causes': ['Water mold', 'Cool wet conditions', 'High humidity'],
                'severity': 'Very High',
                'spread_method': ['Wind-borne spores', 'Water', 'Infected tubers'],
                'prevention': ['Resistant varieties', 'Avoid overhead irrigation', 'Regular monitoring']
            })
            
        elif 'healthy' in disease_name_lower:
            info.update({
                'scientific_name': 'Healthy plant',
                'symptoms': ['Vibrant green color', 'Firm stems', 'No spots or lesions'],
                'causes': ['Proper care', 'Good growing conditions'],
                'severity': 'None',
                'spread_method': ['N/A'],
                'prevention': ['Continue current practices', 'Regular monitoring']
            })
    
    # Potato Diseases
    elif 'potato' in disease_name_lower:
        info['crop'] = 'Potato'
        
        if 'early blight' in disease_name_lower:
            info.update({
                'scientific_name': 'Alternaria solani',
                'symptoms': ['Dark brown spots', 'Yellow halos', 'Concentric rings'],
                'causes': ['Fungal pathogen', 'Warm rainy weather'],
                'severity': 'Medium',
                'spread_method': ['Wind', 'Infected seeds', 'Soil'],
                'prevention': ['Fungicide rotation', 'Proper drainage', 'Remove infected plants']
            })
            
        elif 'late blight' in disease_name_lower:
            info.update({
                'scientific_name': 'Phytophthora infestans',
                'symptoms': ['Dark water-soaked spots', 'White fungal growth', 'Rapid rotting'],
                'causes': ['Oomycete pathogen', 'Cool moist conditions'],
                'severity': 'Very High',
                'spread_method': ['Wind', 'Rain', 'Infected tubers'],
                'prevention': ['Use certified seeds', 'Copper-based fungicides', 'Destroy infected plants']
            })
            
        elif 'healthy' in disease_name_lower:
            info.update({
                'scientific_name': 'Healthy plant',
                'symptoms': ['Strong stems', 'Green leaves', 'No discoloration'],
                'causes': ['Optimal growing conditions'],
                'severity': 'None',
                'spread_method': ['N/A'],
                'prevention': ['Maintain soil health', 'Regular inspection']
            })
    
    # Corn Diseases
    elif 'corn' in disease_name_lower or 'maize' in disease_name_lower:
        info['crop'] = 'Corn'
        
        if 'cercospora' in disease_name_lower or 'gray leaf spot' in disease_name_lower:
            info.update({
                'scientific_name': 'Cercospora zeae-maydis',
                'symptoms': ['Rectangular gray spots', 'Yellow margins', 'Leaf blight'],
                'causes': ['Fungal infection', 'Warm humid weather'],
                'severity': 'High',
                'spread_method': ['Wind-borne spores', 'Infected debris'],
                'prevention': ['Resistant hybrids', 'Crop rotation', 'Fungicide application']
            })
            
        elif 'common rust' in disease_name_lower:
            info.update({
                'scientific_name': 'Puccinia sorghi',
                'symptoms': ['Small cinnamon-brown pustules', 'Yellow spots', 'Early leaf senescence'],
                'causes': ['Fungal pathogen', 'Cool temperatures'],
                'severity': 'Medium',
                'spread_method': ['Wind dispersal', 'Long-distance spread'],
                'prevention': ['Early planting', 'Resistant varieties', 'Fungicide treatment']
            })
            
        elif 'healthy' in disease_name_lower:
            info.update({
                'scientific_name': 'Healthy plant',
                'symptoms': ['Deep green color', 'Upright growth', 'No spots'],
                'causes': ['Good agricultural practices'],
                'severity': 'None',
                'spread_method': ['N/A'],
                'prevention': ['Balanced fertilization', 'Proper irrigation']
            })
    
    return info

# =============================================================================
# 💡 MANAGEMENT ADVICE
# =============================================================================

def get_management_advice(disease_name):
    """
    Get practical management advice for specific disease
    """
    disease_name_lower = disease_name.lower()
    
    advice = {
        'immediate_actions': [],
        'preventive_measures': [],
        'organic_treatments': [],
        'chemical_treatments': [],
        'expert_recommendations': []
    }
    
    # Blight diseases (Early and Late)
    if 'blight' in disease_name_lower:
        advice.update({
            'immediate_actions': [
                'Remove and destroy infected leaves',
                'Avoid overhead watering',
                'Improve air circulation around plants'
            ],
            'preventive_measures': [
                'Practice crop rotation (3-4 years)',
                'Use disease-resistant varieties',
                'Ensure proper plant spacing',
                'Water at soil level, not on leaves'
            ],
            'organic_treatments': [
                'Copper-based fungicides (e.g., copper sulfate)',
                'Baking soda spray (1 tbsp baking soda + 1 gallon water)',
                'Neem oil application',
                'Garlic or chili pepper spray'
            ],
            'chemical_treatments': [
                'Chlorothalonil (e.g., Daconil) for early blight',
                'Metalaxyl-based fungicides for late blight',
                'Mancozeb applications every 7-10 days',
                'Azoxystrobin for protective control'
            ],
            'expert_recommendations': [
                'Start treatment at first sign of disease',
                'Rotate between different fungicide classes',
                'Monitor weather conditions for disease favorable periods',
                'Keep garden clean of plant debris'
            ]
        })
    
    # Rust diseases
    elif 'rust' in disease_name_lower:
        advice.update({
            'immediate_actions': [
                'Remove heavily infected leaves',
                'Avoid working with plants when wet',
                'Improve sunlight penetration'
            ],
            'preventive_measures': [
                'Plant rust-resistant varieties',
                'Space plants adequately for air flow',
                'Avoid excessive nitrogen fertilization',
                'Water early in the day'
            ],
            'organic_treatments': [
                'Sulfur dust or spray',
                'Neem oil applications',
                'Milk spray (1 part milk to 9 parts water)',
                'Baking soda solution'
            ],
            'chemical_treatments': [
                'Triazole fungicides (e.g., Propiconazole)',
                'Strobilurin fungicides',
                'Myclobutanil applications',
                'Tebuconazole for severe infections'
            ],
            'expert_recommendations': [
                'Apply fungicides preventively during humid periods',
                'Monitor lower leaves regularly',
                'Remove alternative host plants nearby',
                'Time applications based on disease forecasting'
            ]
        })
    
    # Healthy plants
    elif 'healthy' in disease_name_lower:
        advice.update({
            'immediate_actions': [
                'Continue current maintenance practices',
                'Monitor for early signs of disease',
                'Maintain optimal growing conditions'
            ],
            'preventive_measures': [
                'Regular soil testing and amendment',
                'Proper crop rotation schedule',
                'Use certified disease-free seeds',
                'Implement integrated pest management'
            ],
            'organic_treatments': [
                'Compost tea applications',
                'Beneficial microorganism inoculants',
                'Seaweed extract foliar spray',
                'Organic mulching'
            ],
            'chemical_treatments': [
                'No chemical treatment needed for healthy plants',
                'Consider preventive fungicides only in high-risk areas'
            ],
            'expert_recommendations': [
                'Maintain detailed growth records',
                'Regular scouting for pests and diseases',
                'Balance soil nutrition',
                'Practice good sanitation in garden tools'
            ]
        })
    
    # General advice for other diseases
    else:
        advice.update({
            'immediate_actions': [
                'Isolate affected plants if possible',
                'Remove severely infected plant parts',
                'Improve growing conditions'
            ],
            'preventive_measures': [
                'Practice good garden hygiene',
                'Use resistant varieties when available',
                'Maintain plant health through proper nutrition'
            ],
            'organic_treatments': [
                'Neem oil spray',
                'Copper-based fungicides',
                'Biological controls',
                'Compost extracts'
            ],
            'chemical_treatments': [
                'Consult local agricultural extension for specific recommendations',
                'Use targeted fungicides based on disease identification'
            ],
            'expert_recommendations': [
                'Get proper disease diagnosis',
                'Follow integrated pest management principles',
                'Keep records of disease occurrences',
                'Consult with agricultural experts'
            ]
        })
    
    return advice

# =============================================================================
# 🎯 PREDICTION UTILITIES
# =============================================================================

def format_confidence(confidence):
    """Format confidence score for display"""
    return round(confidence * 100, 2)

def get_severity_level(confidence, disease_name):
    """Determine severity level based on confidence and disease type"""
    if 'healthy' in disease_name.lower():
        return 'None'
    
    if confidence >= 0.9:
        return 'Very High'
    elif confidence >= 0.7:
        return 'High'
    elif confidence >= 0.5:
        return 'Medium'
    else:
        return 'Low'

def validate_prediction(confidence, predicted_class):
    """Validate prediction results"""
    if confidence < 0.3:
        return False, "Low confidence prediction - please try with clearer image"
    
    if predicted_class not in ['healthy'] and confidence < 0.5:
        return False, "Moderate confidence - consider retaking image"
    
    return True, "Prediction validated"