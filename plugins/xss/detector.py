# plugins/xss/detector.py
import joblib
from utils.feature_extractor import extract_features
import os

class XSSDetector:
    def __init__(self):
        model_path = os.path.join(os.path.dirname(__file__), "model.pkl")
        try:
            self.model = joblib.load(model_path)
            print(f"✅ XSS detector loaded from {model_path}")
            self.confidence_threshold = 0.6  # Only report if confidence > 60%
        except Exception as e:
            print(f"❌ Error loading XSS model: {e}")
            self.model = None

    def detect(self, request):
        if self.model is None:
            return None
            
        try:
            features = extract_features(request)
            features_2d = [features]
            
            prediction = self.model.predict(features_2d)[0]
            probabilities = self.model.predict_proba(features_2d)[0]
            
            # Get confidence for class 1 (attack)
            if len(probabilities) > 1:
                confidence = float(probabilities[1])
            else:
                confidence = float(probabilities[0])
            
            # Only return if confidence is above threshold
            if prediction == 1 and confidence >= self.confidence_threshold:
                return {
                    "vulnerability": "Cross Site Scripting (XSS)",
                    "confidence": confidence
                }
        except Exception as e:
            print(f"Error in XSS detection: {e}")
        
        return None
