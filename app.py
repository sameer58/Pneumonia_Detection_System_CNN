# app.py
from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
import os
import sys
import os
from PIL import Image
import io
import base64

# Add the models directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'models'))

try:
    from models.model_utils import predict_image, PneumoniaDetector
except ImportError as e:
    print(f"Import error: {e}")
    print("Trying alternative import approach...")
    
    # Alternative import approach
    import importlib.util
    spec = importlib.util.spec_from_file_location("model_utils", os.path.join(os.path.dirname(__file__), "models", "model_utils.py"))
    model_utils = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model_utils)
    predict_image = model_utils.predict_image
    PneumoniaDetector = model_utils.PneumoniaDetector

# Add the utils directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'utils'))

try:
    from utils.preprocessing import preprocess_image
except ImportError as e:
    print(f"Import error: {e}")
    print("Trying alternative import approach...")
    
    # Alternative import approach
    import importlib.util
    spec = importlib.util.spec_from_file_location("preprocessing", os.path.join(os.path.dirname(__file__), "utils", "preprocessing.py"))
    preprocessing = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(preprocessing)
    preprocess_image = preprocessing.preprocess_image

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'
app.config['UPLOAD_FOLDER'] = 'static/uploads/'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Allowed extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'tiff'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        # Check if the post request has the file part
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        
        file = request.files['file']
        
        # If user does not select file, browser also submits an empty part without filename
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Preprocess and predict
            try:
                # Preprocess the image using the enhanced method
                detector = PneumoniaDetector()
                processed_image, original_img = detector.preprocess_xray(filepath)
                
                # Make prediction
                prediction, confidence, heatmap = predict_image(processed_image, original_img)
                
                # Ensure heatmap is a PIL Image
                if not isinstance(heatmap, Image.Image):
                    heatmap = original_img
                
                # Convert heatmap to base64 for displaying in HTML
                buffered = io.BytesIO()
                heatmap.save(buffered, format="PNG")
                heatmap_img_str = base64.b64encode(buffered.getvalue()).decode('utf-8')
                
                # Get original image for display
                original_img = Image.open(filepath)
                buffered_original = io.BytesIO()
                original_img.save(buffered_original, format="PNG")
                original_img_str = base64.b64encode(buffered_original.getvalue()).decode('utf-8')
                
                result = {
                    'prediction': 'PNEUMONIA' if prediction == 1 else 'NORMAL',
                    'confidence': float(confidence),
                    'heatmap': heatmap_img_str,
                    'original_image': original_img_str,
                    'filename': filename
                }
                
                return render_template('result.html', result=result)
            
            except Exception as e:
                flash(f'Error processing image: {str(e)}')
                import traceback
                traceback.print_exc()
                return redirect(request.url)
    
    return render_template('upload.html')

@app.route('/about')
def about():
    return render_template('about.html')

if __name__ == '__main__':
    # Create upload folder if it doesn't exist
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    
    app.run(debug=True, host='0.0.0.0', port=5000)