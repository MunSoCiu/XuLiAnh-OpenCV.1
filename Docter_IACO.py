from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error
import cv2
import numpy as np
from PIL import Image
import os
from werkzeug.utils import secure_filename
import base64
from datetime import datetime
import hashlib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import json

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'database': 'medicine_db',
    'user': 'root',
    'password': ''  # Thay đổi thành mật khẩu MySQL của bạn
}

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_db_connection():
    """Create database connection"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def init_database():
    """Initialize database tables"""
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor()
        
        # Create medicines table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS medicines (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                description TEXT,
                ingredients TEXT,
                usage_instructions TEXT,
                side_effects TEXT,
                image_path VARCHAR(500),
                image_features TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create diseases table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS diseases (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                symptoms TEXT,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create medicine_disease_mapping table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS medicine_disease_mapping (
                id INT AUTO_INCREMENT PRIMARY KEY,
                medicine_id INT,
                disease_id INT,
                effectiveness_score FLOAT DEFAULT 1.0,
                FOREIGN KEY (medicine_id) REFERENCES medicines(id),
                FOREIGN KEY (disease_id) REFERENCES diseases(id)
            )
        """)
        
        connection.commit()
        cursor.close()
        connection.close()
        print("Database initialized successfully!")

def extract_image_features(image_path):
    """Extract features from image for comparison"""
    try:
        # Read image
        img = cv2.imread(image_path)
        if img is None:
            return None
            
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Extract features using ORB detector
        orb = cv2.ORB_create()
        keypoints, descriptors = orb.detectAndCompute(gray, None)
        
        if descriptors is not None:
            # Convert descriptors to string for storage
            features_str = base64.b64encode(descriptors.tobytes()).decode('utf-8')
            return features_str
        return None
    except Exception as e:
        print(f"Error extracting features: {e}")
        return None

def compare_images(features1_str, features2_str):
    """Compare two sets of image features"""
    try:
        if not features1_str or not features2_str:
            return 0.0
            
        # Decode features
        features1_bytes = base64.b64decode(features1_str.encode('utf-8'))
        features2_bytes = base64.b64decode(features2_str.encode('utf-8'))
        
        # Convert back to numpy arrays
        features1 = np.frombuffer(features1_bytes, dtype=np.uint8).reshape(-1, 32)
        features2 = np.frombuffer(features2_bytes, dtype=np.uint8).reshape(-1, 32)
        
        # Use BFMatcher to find matches
        bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        matches = bf.match(features1, features2)
        
        # Calculate similarity score
        if len(matches) > 0:
            good_matches = [m for m in matches if m.distance < 50]
            similarity = len(good_matches) / max(len(features1), len(features2))
            return min(similarity, 1.0)
        return 0.0
    except Exception as e:
        print(f"Error comparing images: {e}")
        return 0.0

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/admin')
def admin():
    return render_template('admin.html')

@app.route('/add_medicine', methods=['GET', 'POST'])
def add_medicine():
    if request.method == 'POST':
        try:
            name = request.form['name']
            description = request.form['description']
            ingredients = request.form['ingredients']
            usage_instructions = request.form['usage_instructions']
            side_effects = request.form['side_effects']
            
            # Handle file upload
            if 'image' not in request.files:
                flash('No image file selected')
                return redirect(request.url)
                
            file = request.files['image']
            if file.filename == '':
                flash('No image file selected')
                return redirect(request.url)
                
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # Add timestamp to avoid filename conflicts
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
                filename = timestamp + filename
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                
                # Extract image features
                features = extract_image_features(filepath)
                
                # Save to database
                connection = get_db_connection()
                if connection:
                    cursor = connection.cursor()
                    cursor.execute("""
                        INSERT INTO medicines (name, description, ingredients, usage_instructions, 
                                             side_effects, image_path, image_features)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """, (name, description, ingredients, usage_instructions, 
                          side_effects, filepath, features))
                    connection.commit()
                    cursor.close()
                    connection.close()
                    
                    flash('Medicine added successfully!')
                    return redirect(url_for('admin'))
                else:
                    flash('Database connection error')
            else:
                flash('Invalid file type. Please upload an image file.')
                
        except Exception as e:
            flash(f'Error adding medicine: {str(e)}')
            
    return render_template('add_medicine.html')

@app.route('/add_disease', methods=['GET', 'POST'])
def add_disease():
    if request.method == 'POST':
        try:
            name = request.form['name']
            symptoms = request.form['symptoms']
            description = request.form['description']
            
            connection = get_db_connection()
            if connection:
                cursor = connection.cursor()
                cursor.execute("""
                    INSERT INTO diseases (name, symptoms, description)
                    VALUES (%s, %s, %s)
                """, (name, symptoms, description))
                connection.commit()
                cursor.close()
                connection.close()
                
                flash('Disease added successfully!')
                return redirect(url_for('admin'))
            else:
                flash('Database connection error')
                
        except Exception as e:
            flash(f'Error adding disease: {str(e)}')
            
    return render_template('add_disease.html')

@app.route('/recognize', methods=['POST'])
def recognize_medicine():
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'})
            
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No image file selected'})
            
        if file and allowed_file(file.filename):
            # Save uploaded image temporarily
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
            temp_filename = 'temp_' + timestamp + filename
            temp_filepath = os.path.join(app.config['UPLOAD_FOLDER'], temp_filename)
            file.save(temp_filepath)
            
            # Extract features from uploaded image
            uploaded_features = extract_image_features(temp_filepath)
            
            if uploaded_features:
                # Compare with all medicines in database
                connection = get_db_connection()
                if connection:
                    cursor = connection.cursor()
                    cursor.execute("SELECT * FROM medicines WHERE image_features IS NOT NULL")
                    medicines = cursor.fetchall()
                    
                    best_match = None
                    best_similarity = 0.0
                    
                    for medicine in medicines:
                        similarity = compare_images(uploaded_features, medicine[7])  # image_features column
                        if similarity > best_similarity:
                            best_similarity = similarity
                            best_match = medicine
                    
                    # Clean up temporary file
                    os.remove(temp_filepath)
                    
                    if best_match and best_similarity > 0.1:  # Minimum similarity threshold
                        # Get related diseases
                        cursor.execute("""
                            SELECT d.* FROM diseases d
                            JOIN medicine_disease_mapping mdm ON d.id = mdm.disease_id
                            WHERE mdm.medicine_id = %s
                            ORDER BY mdm.effectiveness_score DESC
                        """, (best_match[0],))
                        diseases = cursor.fetchall()
                        
                        cursor.close()
                        connection.close()
                        
                        return jsonify({
                            'success': True,
                            'medicine': {
                                'id': best_match[0],
                                'name': best_match[1],
                                'description': best_match[2],
                                'ingredients': best_match[3],
                                'usage_instructions': best_match[4],
                                'side_effects': best_match[5],
                                'similarity': round(best_similarity * 100, 2)
                            },
                            'diseases': [{
                                'id': disease[0],
                                'name': disease[1],
                                'symptoms': disease[2],
                                'description': disease[3]
                            } for disease in diseases]
                        })
                    else:
                        cursor.close()
                        connection.close()
                        return jsonify({
                            'success': False,
                            'message': 'No matching medicine found. Please try a clearer image or add this medicine to the database.'
                        })
                else:
                    return jsonify({'error': 'Database connection error'})
            else:
                os.remove(temp_filepath)
                return jsonify({'error': 'Could not extract features from image'})
        else:
            return jsonify({'error': 'Invalid file type'})
            
    except Exception as e:
        return jsonify({'error': f'Recognition error: {str(e)}'})

@app.route('/link_medicine_disease', methods=['GET', 'POST'])
def link_medicine_disease():
    if request.method == 'POST':
        try:
            medicine_id = request.form['medicine_id']
            disease_id = request.form['disease_id']
            effectiveness_score = float(request.form.get('effectiveness_score', 1.0))
            
            connection = get_db_connection()
            if connection:
                cursor = connection.cursor()
                cursor.execute("""
                    INSERT INTO medicine_disease_mapping (medicine_id, disease_id, effectiveness_score)
                    VALUES (%s, %s, %s)
                """, (medicine_id, disease_id, effectiveness_score))
                connection.commit()
                cursor.close()
                connection.close()
                
                flash('Medicine-Disease link created successfully!')
                return redirect(url_for('admin'))
            else:
                flash('Database connection error')
                
        except Exception as e:
            flash(f'Error creating link: {str(e)}')
    
    # Get medicines and diseases for the form
    connection = get_db_connection()
    medicines = []
    diseases = []
    
    if connection:
        cursor = connection.cursor()
        cursor.execute("SELECT id, name FROM medicines")
        medicines = cursor.fetchall()
        cursor.execute("SELECT id, name FROM diseases")
        diseases = cursor.fetchall()
        cursor.close()
        connection.close()
    
    return render_template('link_medicine_disease.html', medicines=medicines, diseases=diseases)

if __name__ == '__main__':
    init_database()
    app.run(debug=True, host='0.0.0.0', port=5001)