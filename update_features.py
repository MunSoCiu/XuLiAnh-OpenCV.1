#!/usr/bin/env python3
"""
Script to update existing medicine features to new JSON format
"""

import sqlite3
import os
import sys
import cv2
import numpy as np
import base64
import json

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

def update_medicine_features():
    """Update all medicines with new feature format"""
    conn = sqlite3.connect('medicine_db.sqlite')
    cursor = conn.cursor()
    
    # Get all medicines with old features
    cursor.execute("SELECT id, name, image_path FROM medicines WHERE image_features IS NOT NULL")
    medicines = cursor.fetchall()
    
    print(f"Found {len(medicines)} medicines to update")
    
    for medicine_id, name, image_path in medicines:
        print(f"Updating features for: {name}")
        
        if os.path.exists(image_path):
            new_features = extract_image_features(image_path)
            if new_features:
                cursor.execute("UPDATE medicines SET image_features = ? WHERE id = ?", 
                             (new_features, medicine_id))
                print(f"✅ Updated features for {name}")
            else:
                print(f"❌ Failed to extract features for {name}")
        else:
            print(f"❌ Image file not found: {image_path}")
    
    conn.commit()
    conn.close()
    print("Feature update completed!")

if __name__ == "__main__":
    update_medicine_features()
