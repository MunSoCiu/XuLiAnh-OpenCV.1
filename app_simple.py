from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import sqlite3
import cv2
import numpy as np
from PIL import Image
import os
from werkzeug.utils import secure_filename
import base64
from datetime import datetime
import json

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# SQLite database file
DATABASE = 'medicine_db.sqlite'

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_db_connection():
    """Create SQLite database connection"""
    try:
        connection = sqlite3.connect(DATABASE)
        connection.row_factory = sqlite3.Row
        return connection
    except Exception as e:
        print(f"Error connecting to SQLite: {e}")
        return None

def init_database():
    """Initialize SQLite database tables"""
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor()
        
        # Create medicines table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS medicines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                ingredients TEXT,
                usage_instructions TEXT,
                side_effects TEXT,
                image_path TEXT,
                image_features TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create diseases table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS diseases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                symptoms TEXT,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create medicine_disease_mapping table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS medicine_disease_mapping (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                medicine_id INTEGER,
                disease_id INTEGER,
                effectiveness_score REAL DEFAULT 1.0,
                FOREIGN KEY (medicine_id) REFERENCES medicines(id),
                FOREIGN KEY (disease_id) REFERENCES diseases(id)
            )
        """)
        
        # Insert sample data if tables are empty
        cursor.execute("SELECT COUNT(*) FROM diseases")
        if cursor.fetchone()[0] == 0:
            sample_diseases = [
                ("Đau đầu", "Đau đầu, chóng mặt, buồn nôn", "Tình trạng đau đầu thường gặp"),
                ("Cảm cúm", "Sốt, ho, nghẹt mũi, đau họng", "Bệnh nhiễm trùng đường hô hấp"),
                ("Đau bụng", "Đau bụng, buồn nôn, tiêu chảy", "Rối loạn tiêu hóa"),
                ("Viêm họng", "Đau họng, khó nuốt, sưng họng", "Tình trạng viêm nhiễm ở vùng họng")
            ]
            cursor.executemany("INSERT INTO diseases (name, symptoms, description) VALUES (?, ?, ?)", sample_diseases)
        
        connection.commit()
        cursor.close()
        connection.close()
        print("Database initialized successfully!")

def extract_image_features(image_path):
    """Extract multiple types of features from image for better comparison"""
    try:
        img = cv2.imread(image_path)
        if img is None:
            return None
            
        # Resize image to standard size for consistent feature extraction
        img_resized = cv2.resize(img, (400, 300))
        gray = cv2.cvtColor(img_resized, cv2.COLOR_BGR2GRAY)
        
        # Extract multiple feature types for better matching
        features = {}
        
        # 1. ORB features (keypoints)
        orb = cv2.ORB_create(nfeatures=500)
        keypoints, orb_descriptors = orb.detectAndCompute(gray, None)
        
        # 2. Color histogram features
        hist_b = cv2.calcHist([img_resized], [0], None, [32], [0, 256])
        hist_g = cv2.calcHist([img_resized], [1], None, [32], [0, 256])
        hist_r = cv2.calcHist([img_resized], [2], None, [32], [0, 256])
        color_hist = np.concatenate([hist_b, hist_g, hist_r]).flatten()
        
        # 3. Edge features using Canny
        edges = cv2.Canny(gray, 50, 150)
        edge_hist = cv2.calcHist([edges], [0], None, [32], [0, 256]).flatten()
        
        # Combine all features
        if orb_descriptors is not None:
            features['orb'] = base64.b64encode(orb_descriptors.tobytes()).decode('utf-8')
            features['orb_shape'] = orb_descriptors.shape
        
        features['color_hist'] = base64.b64encode(color_hist.tobytes()).decode('utf-8')
        features['edge_hist'] = base64.b64encode(edge_hist.tobytes()).decode('utf-8')
        
        # Convert to JSON string
        return json.dumps(features)
        
    except Exception as e:
        print(f"Error extracting features: {e}")
        return None

def compare_images(features1_str, features2_str):
    """Compare two sets of image features using multiple algorithms"""
    try:
        if not features1_str or not features2_str:
            return 0.0
        
        print(f"Comparing features - Length 1: {len(features1_str)}, Length 2: {len(features2_str)}")
        
        # Handle both old format (base64 string) and new format (JSON)
        try:
            features1 = json.loads(features1_str)
            features2 = json.loads(features2_str)
            print("Successfully parsed both features as JSON")
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}")
            # Fall back to old ORB-only comparison for backward compatibility
            return compare_images_legacy(features1_str, features2_str)
        
        similarities = []
        
        # 1. ORB feature matching (if available)
        if 'orb' in features1 and 'orb' in features2:
            try:
                orb1_bytes = base64.b64decode(features1['orb'].encode('utf-8'))
                orb2_bytes = base64.b64decode(features2['orb'].encode('utf-8'))
                
                shape1 = features1['orb_shape']
                shape2 = features2['orb_shape']
                
                orb1 = np.frombuffer(orb1_bytes, dtype=np.uint8).reshape(shape1)
                orb2 = np.frombuffer(orb2_bytes, dtype=np.uint8).reshape(shape2)
                
                bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
                matches = bf.match(orb1, orb2)
                
                if len(matches) > 0:
                    # Use more lenient distance threshold
                    good_matches = [m for m in matches if m.distance < 80]
                    orb_similarity = len(good_matches) / max(len(orb1), len(orb2))
                    similarities.append(orb_similarity * 0.4)  # 40% weight
            except Exception as e:
                print(f"ORB matching error: {e}")
        
        # 2. Color histogram comparison
        if 'color_hist' in features1 and 'color_hist' in features2:
            try:
                hist1_bytes = base64.b64decode(features1['color_hist'].encode('utf-8'))
                hist2_bytes = base64.b64decode(features2['color_hist'].encode('utf-8'))
                
                hist1 = np.frombuffer(hist1_bytes, dtype=np.float32)
                hist2 = np.frombuffer(hist2_bytes, dtype=np.float32)
                
                # Normalize histograms - create copies to avoid readonly issues
                hist1 = hist1.copy()
                hist2 = hist2.copy()
                hist1 = cv2.normalize(hist1, None).flatten()
                hist2 = cv2.normalize(hist2, None).flatten()
                
                # Use correlation coefficient
                color_similarity = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
                similarities.append(max(0, color_similarity) * 0.4)  # 40% weight
            except Exception as e:
                print(f"Color histogram error: {e}")
        
        # 3. Edge histogram comparison
        if 'edge_hist' in features1 and 'edge_hist' in features2:
            try:
                edge1_bytes = base64.b64decode(features1['edge_hist'].encode('utf-8'))
                edge2_bytes = base64.b64decode(features2['edge_hist'].encode('utf-8'))
                
                edge1 = np.frombuffer(edge1_bytes, dtype=np.float32)
                edge2 = np.frombuffer(edge2_bytes, dtype=np.float32)
                
                # Normalize edge histograms - create copies to avoid readonly issues
                edge1 = edge1.copy()
                edge2 = edge2.copy()
                edge1 = cv2.normalize(edge1, None).flatten()
                edge2 = cv2.normalize(edge2, None).flatten()
                
                edge_similarity = cv2.compareHist(edge1, edge2, cv2.HISTCMP_CORREL)
                similarities.append(max(0, edge_similarity) * 0.2)  # 20% weight
            except Exception as e:
                print(f"Edge histogram error: {e}")
        
        # Calculate weighted average similarity
        if similarities:
            total_similarity = sum(similarities)
            return min(total_similarity, 1.0)
        
        return 0.0
        
    except Exception as e:
        print(f"Error comparing images: {e}")
        return 0.0

def compare_images_legacy(features1_str, features2_str):
    """Legacy comparison for old base64 ORB features"""
    try:
        if not features1_str or not features2_str:
            return 0.0
            
        features1_bytes = base64.b64decode(features1_str.encode('utf-8'))
        features2_bytes = base64.b64decode(features2_str.encode('utf-8'))
        
        # Try to determine the correct shape dynamically
        try:
            # Calculate number of descriptors (each descriptor is 32 bytes)
            num_desc1 = len(features1_bytes) // 32
            num_desc2 = len(features2_bytes) // 32
            
            if num_desc1 * 32 != len(features1_bytes) or num_desc2 * 32 != len(features2_bytes):
                # If not divisible by 32, it might be a different format
                print(f"Legacy features size mismatch: {len(features1_bytes)}, {len(features2_bytes)}")
                return 0.0
            
            features1 = np.frombuffer(features1_bytes, dtype=np.uint8).reshape(num_desc1, 32)
            features2 = np.frombuffer(features2_bytes, dtype=np.uint8).reshape(num_desc2, 32)
            
            if features1.size == 0 or features2.size == 0:
                return 0.0
            
            bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
            matches = bf.match(features1, features2)
            
            if len(matches) > 0:
                good_matches = [m for m in matches if m.distance < 80]  # More lenient threshold
                similarity = len(good_matches) / max(len(features1), len(features2))
                return min(similarity, 1.0)
            return 0.0
            
        except Exception as reshape_error:
            print(f"Reshape error in legacy comparison: {reshape_error}")
            # If reshape fails, try basic similarity using raw bytes
            return basic_byte_similarity(features1_bytes, features2_bytes)
            
    except Exception as e:
        print(f"Error in legacy comparison: {e}")
        return 0.0

def basic_byte_similarity(bytes1, bytes2):
    """Basic similarity comparison using raw bytes"""
    try:
        if len(bytes1) != len(bytes2):
            return 0.0
        
        # Calculate Hamming distance
        diff = sum(b1 != b2 for b1, b2 in zip(bytes1, bytes2))
        similarity = 1.0 - (diff / len(bytes1))
        return max(0.0, similarity)
    except:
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
            
            if 'image' not in request.files:
                flash('No image file selected')
                return redirect(request.url)
                
            file = request.files['image']
            if file.filename == '':
                flash('No image file selected')
                return redirect(request.url)
                
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
                filename = timestamp + filename
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                
                features = extract_image_features(filepath)
                
                connection = get_db_connection()
                if connection:
                    cursor = connection.cursor()
                    cursor.execute("""
                        INSERT INTO medicines (name, description, ingredients, usage_instructions, 
                                             side_effects, image_path, image_features)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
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
                    VALUES (?, ?, ?)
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
def recognize():
    print("=== RECOGNITION REQUEST STARTED ===")
    
    if 'image' not in request.files:
        print("ERROR: No image uploaded")
        return jsonify({'error': 'No image uploaded'})
    
    file = request.files['image']
    if file.filename == '':
        print("ERROR: No image selected")
        return jsonify({'error': 'No image selected'})
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        print(f"Image saved to: {filepath}")
        
        # Extract features from uploaded image
        print("Extracting features from uploaded image...")
        uploaded_features = extract_image_features(filepath)
        if not uploaded_features:
            print("ERROR: Could not extract features from uploaded image")
            return jsonify({'error': 'Could not extract features from image'})
        
        print(f"Uploaded features extracted successfully (length: {len(uploaded_features)})")
        
        # Compare with all medicines in database
        conn = sqlite3.connect('medicine_db.sqlite')
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, image_features FROM medicines WHERE image_features IS NOT NULL")
        medicines = cursor.fetchall()
        conn.close()
        
        print(f"Found {len(medicines)} medicines in database with features")
        
        best_match = None
        best_similarity = 0.0
        comparison_results = []
        
        for medicine_id, medicine_name, stored_features in medicines:
            print(f"Comparing with medicine: {medicine_name} (ID: {medicine_id})")
            print(f"Stored features length: {len(stored_features) if stored_features else 0}")
            
            similarity = compare_images(uploaded_features, stored_features)
            comparison_results.append((medicine_name, similarity))
            print(f"Similarity score: {similarity:.4f}")
            
            if similarity > best_similarity:
                best_similarity = similarity
                best_match = (medicine_id, medicine_name)
        
        print(f"Best match: {best_match[1] if best_match else 'None'} with similarity: {best_similarity:.4f}")
        print("All comparison results:")
        for name, sim in sorted(comparison_results, key=lambda x: x[1], reverse=True):
            print(f"  {name}: {sim:.4f}")
        
        # Use a lower threshold for better sensitivity
        if best_match and best_similarity > 0.05:  # Lowered threshold
            print(f"SUCCESS: Found match above threshold (0.05)")
            
            # Get full medicine details
            conn = sqlite3.connect('medicine_db.sqlite')
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM medicines WHERE id = ?", (best_match[0],))
            medicine = cursor.fetchone()
            
            # Get related diseases (skip if table doesn't exist)
            diseases = []
            try:
                cursor.execute("""
                    SELECT d.* FROM diseases d 
                    JOIN medicine_disease_mapping mdm ON d.id = mdm.disease_id 
                    WHERE mdm.medicine_id = ?
                    ORDER BY mdm.effectiveness_score DESC
                """, (best_match[0],))
                diseases = cursor.fetchall()
            except sqlite3.OperationalError:
                # Table doesn't exist, skip disease lookup
                pass
            conn.close()
            
            if medicine:
                return jsonify({
                    'success': True,
                    'medicine': {
                        'id': medicine[0],
                        'name': medicine[1],
                        'description': medicine[2],
                        'ingredients': medicine[3],
                        'usage_instructions': medicine[4],
                        'side_effects': medicine[5],
                        'similarity': round(best_similarity * 100, 2)
                    },
                    'diseases': [
                        {
                            'id': disease[0],
                            'name': disease[1],
                            'symptoms': disease[2],
                            'description': disease[3]
                        } for disease in diseases
                    ]
                })
            else:
                return jsonify({
                    'success': True,
                    'medicine': {
                        'name': best_match[1],
                        'similarity': round(best_similarity * 100, 2)
                    },
                    'diseases': []
                })
        else:
            print(f"NO MATCH: Best similarity {best_similarity:.4f} below threshold 0.05")
            return jsonify({
                'success': False,
                'message': f'No matching medicine found. Best similarity: {best_similarity:.4f}',
                'best_similarity': best_similarity,
                'comparisons': len(medicines)
            })
    
    print("ERROR: Invalid file format")
    return jsonify({'error': 'Invalid file format'})

@app.route('/manage_medicines')
def manage_medicines():
    """Display all medicines with edit/delete options"""
    connection = get_db_connection()
    medicines = []
    
    if connection:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM medicines ORDER BY created_at DESC")
        medicines = cursor.fetchall()
        cursor.close()
        connection.close()
    
    return render_template('manage_medicines.html', medicines=medicines)

@app.route('/edit_medicine/<int:medicine_id>', methods=['GET', 'POST'])
def edit_medicine(medicine_id):
    """Edit existing medicine"""
    connection = get_db_connection()
    
    if request.method == 'POST':
        try:
            name = request.form['name']
            description = request.form['description']
            ingredients = request.form['ingredients']
            usage_instructions = request.form['usage_instructions']
            side_effects = request.form['side_effects']
            
            # Handle image update
            image_path = None
            features = None
            
            if 'image' in request.files and request.files['image'].filename != '':
                file = request.files['image']
                if file and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
                    filename = timestamp + filename
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    
                    features = extract_image_features(filepath)
                    image_path = filepath
            
            if connection:
                cursor = connection.cursor()
                
                if image_path:  # Update with new image
                    cursor.execute("""
                        UPDATE medicines 
                        SET name=?, description=?, ingredients=?, usage_instructions=?, 
                            side_effects=?, image_path=?, image_features=?
                        WHERE id=?
                    """, (name, description, ingredients, usage_instructions, side_effects, image_path, features, medicine_id))
                else:  # Update without changing image
                    cursor.execute("""
                        UPDATE medicines 
                        SET name=?, description=?, ingredients=?, usage_instructions=?, side_effects=?
                        WHERE id=?
                    """, (name, description, ingredients, usage_instructions, side_effects, medicine_id))
                
                connection.commit()
                cursor.close()
                connection.close()
                
                flash('Medicine updated successfully!')
                return redirect(url_for('manage_medicines'))
            else:
                flash('Database connection error')
                
        except Exception as e:
            flash(f'Error updating medicine: {str(e)}')
    
    # GET request - show edit form
    medicine = None
    if connection:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM medicines WHERE id=?", (medicine_id,))
        medicine = cursor.fetchone()
        cursor.close()
        connection.close()
    
    if not medicine:
        flash('Medicine not found')
        return redirect(url_for('manage_medicines'))
    
    return render_template('edit_medicine.html', medicine=medicine)

@app.route('/delete_medicine/<int:medicine_id>', methods=['POST'])
def delete_medicine(medicine_id):
    """Delete medicine"""
    try:
        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            
            # Get image path before deleting
            cursor.execute("SELECT image_path FROM medicines WHERE id=?", (medicine_id,))
            result = cursor.fetchone()
            
            # Delete medicine record
            cursor.execute("DELETE FROM medicines WHERE id=?", (medicine_id,))
            
            # Delete related mappings
            cursor.execute("DELETE FROM medicine_disease_mapping WHERE medicine_id=?", (medicine_id,))
            
            connection.commit()
            cursor.close()
            connection.close()
            
            # Delete image file if exists
            if result and result['image_path'] and os.path.exists(result['image_path']):
                os.remove(result['image_path'])
            
            flash('Medicine deleted successfully!')
        else:
            flash('Database connection error')
            
    except Exception as e:
        flash(f'Error deleting medicine: {str(e)}')
    
    return redirect(url_for('manage_medicines'))

@app.route('/manage_diseases')
def manage_diseases():
    """Display all diseases with edit/delete options"""
    connection = get_db_connection()
    diseases = []
    
    if connection:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM diseases ORDER BY created_at DESC")
        diseases = cursor.fetchall()
        cursor.close()
        connection.close()
    
    return render_template('manage_diseases.html', diseases=diseases)

@app.route('/edit_disease/<int:disease_id>', methods=['GET', 'POST'])
def edit_disease(disease_id):
    """Edit existing disease"""
    connection = get_db_connection()
    
    if request.method == 'POST':
        try:
            name = request.form['name']
            symptoms = request.form['symptoms']
            description = request.form['description']
            
            if connection:
                cursor = connection.cursor()
                cursor.execute("""
                    UPDATE diseases 
                    SET name=?, symptoms=?, description=?
                    WHERE id=?
                """, (name, symptoms, description, disease_id))
                connection.commit()
                cursor.close()
                connection.close()
                
                flash('Disease updated successfully!')
                return redirect(url_for('manage_diseases'))
            else:
                flash('Database connection error')
                
        except Exception as e:
            flash(f'Error updating disease: {str(e)}')
    
    # GET request - show edit form
    disease = None
    if connection:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM diseases WHERE id=?", (disease_id,))
        disease = cursor.fetchone()
        cursor.close()
        connection.close()
    
    if not disease:
        flash('Disease not found')
        return redirect(url_for('manage_diseases'))
    
    return render_template('edit_disease.html', disease=disease)

@app.route('/delete_disease/<int:disease_id>', methods=['POST'])
def delete_disease(disease_id):
    """Delete disease"""
    try:
        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            
            # Delete disease record
            cursor.execute("DELETE FROM diseases WHERE id=?", (disease_id,))
            
            # Delete related mappings
            cursor.execute("DELETE FROM medicine_disease_mapping WHERE disease_id=?", (disease_id,))
            
            connection.commit()
            cursor.close()
            connection.close()
            
            flash('Disease deleted successfully!')
        else:
            flash('Database connection error')
            
    except Exception as e:
        flash(f'Error deleting disease: {str(e)}')
    
    return redirect(url_for('manage_diseases'))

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
                    VALUES (?, ?, ?)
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
    app.run(debug=True, host='0.0.0.0', port=5000)
