# models/model_utils.py
import tensorflow as tf
from keras.models import load_model
from keras.utils import img_to_array
import numpy as np
from PIL import Image, ImageEnhance
import os, sys

# Add parent directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Import create_heatmap from utils
try:
    from utils.visualization import create_heatmap
except ImportError:
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "visualization",
        os.path.join(os.path.dirname(__file__), "..", "utils", "visualization.py")
    )
    visualization = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(visualization)
    create_heatmap = visualization.create_heatmap

class PneumoniaDetector:
    def __init__(self, model_path='models/pneumonia_model.h5'):
        self.model_path = model_path
        self.model = None
        self.load_model()
    
    def load_model(self):
        if os.path.exists(self.model_path):
            self.model = load_model(self.model_path)
            print(f"Model loaded successfully from {self.model_path}")
        else:
            raise FileNotFoundError(f"Model file not found at {self.model_path}")

    def preprocess_xray(self, image_path, target_size=(224, 224)):
        """
        Specialized preprocessing for X-ray images
        """
        img = Image.open(image_path).convert('RGB')
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(1.5)
        img = img.resize(target_size)

        img_array = img_to_array(img)  # ✅ fixed import
        img_array = np.expand_dims(img_array, axis=0)
        img_array = img_array.astype('float32') / 255.0

        return img_array, img

    def predict(self, img_array):
        if self.model is None:
            self.load_model()
        pred = self.model.predict(img_array)
        confidence = pred[0][0]
        class_pred = 1 if confidence > 0.5 else 0
        confidence = confidence if class_pred == 1 else 1 - confidence
        return class_pred, confidence

    def explain_prediction(self, img_array, original_img):
        return create_heatmap(self.model, img_array, original_img)

# Global detector instance
detector = PneumoniaDetector()

def predict_image(img_array, original_img=None):
    prediction, confidence = detector.predict(img_array)
    heatmap = None
    if original_img is not None:
        heatmap = detector.explain_prediction(img_array, original_img)
    return prediction, confidence, heatmap

def load_custom_model(model_path):
    global detector
    detector = PneumoniaDetector(model_path)
    return detector

def get_model_summary():
    if detector.model:
        string_list = []
        detector.model.summary(print_fn=lambda x: string_list.append(x))
        return "\n".join(string_list)
    return "Model not loaded"
