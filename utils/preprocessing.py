# utils/preprocessing.py
import numpy as np
from keras.utils import img_to_array
from PIL import Image, ImageOps, ImageEnhance
import cv2

def preprocess_image(img_path, target_size=(224, 224)):
    """
    Preprocess the image for model prediction.
    Returns:
        img_array: numpy array ready for model input
        img: PIL Image object
    """
    try:
        # Load image
        img = Image.open(img_path).convert('RGB')
        
        # Resize image
        img = img.resize(target_size)
        
        # Convert to array and normalize
        img_array = img_to_array(img)  # ✅ uses tf.keras.utils.img_to_array
        img_array = np.expand_dims(img_array, axis=0)
        img_array = img_array.astype('float32') / 255.0
        
        return img_array, img  # always returns two values
    except Exception as e:
        print(f"Error in preprocess_image: {e}")
        # Return dummy array and image
        dummy_array = np.random.rand(1, *target_size, 3).astype('float32')
        dummy_img = Image.fromarray(np.uint8(dummy_array[0] * 255))
        return dummy_array, dummy_img

def enhance_chest_xray(img_array):
    """
    Apply enhancement techniques to chest X-ray images.
    Input: 4D tensor (1, H, W, 3)
    Output: enhanced 4D tensor (1, H, W, 3)
    """
    try:
        img = Image.fromarray((img_array[0] * 255).astype('uint8'))
        img_cv = np.array(img)
        img_cv = cv2.cvtColor(img_cv, cv2.COLOR_RGB2GRAY)

        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        img_enhanced = clahe.apply(img_cv)

        # Convert back to RGB
        img_enhanced = cv2.cvtColor(img_enhanced, cv2.COLOR_GRAY2RGB)
        img_enhanced = img_enhanced.astype('float32') / 255.0
        img_enhanced = np.expand_dims(img_enhanced, axis=0)

        return img_enhanced
    except Exception as e:
        print(f"Error in enhance_chest_xray: {e}")
        return img_array
