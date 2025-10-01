#!/usr/bin/env python3
"""
Database setup script for Medicine Recognition System
Run this script to create the MySQL database and tables
"""

import mysql.connector
from mysql.connector import Error

def create_database():
    """Create the medicine_db database"""
    try:
        # Connect to MySQL server (without specifying database)
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password=''  # Update with your MySQL root password
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Create database
            cursor.execute("CREATE DATABASE IF NOT EXISTS medicine_db")
            print("✓ Database 'medicine_db' created successfully!")
            
            # Use the database
            cursor.execute("USE medicine_db")
            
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
            print("✓ Table 'medicines' created successfully!")
            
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
            print("✓ Table 'diseases' created successfully!")
            
            # Create medicine_disease_mapping table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS medicine_disease_mapping (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    medicine_id INT,
                    disease_id INT,
                    effectiveness_score FLOAT DEFAULT 1.0,
                    FOREIGN KEY (medicine_id) REFERENCES medicines(id) ON DELETE CASCADE,
                    FOREIGN KEY (disease_id) REFERENCES diseases(id) ON DELETE CASCADE
                )
            """)
            print("✓ Table 'medicine_disease_mapping' created successfully!")
            
            # Insert sample data
            insert_sample_data(cursor)
            
            connection.commit()
            cursor.close()
            connection.close()
            
            print("\n🎉 Database setup completed successfully!")
            print("You can now run the application with: python3 Docter_IACO.py")
            
    except Error as e:
        print(f"❌ Error: {e}")
        print("\nTroubleshooting tips:")
        print("1. Make sure MySQL server is running")
        print("2. Check your MySQL root password in this script")
        print("3. Ensure you have proper MySQL permissions")

def insert_sample_data(cursor):
    """Insert some sample data for testing"""
    try:
        # Sample diseases
        diseases = [
            ("Đau đầu", "Đau đầu, chóng mặt, buồn nôn", "Tình trạng đau đầu thường gặp, có thể do căng thẳng, mệt mỏi hoặc các nguyên nhân khác"),
            ("Cảm cúm", "Sốt, ho, nghẹt mũi, đau họng", "Bệnh nhiễm trùng đường hô hấp do virus gây ra"),
            ("Đau bụng", "Đau bụng, buồn nôn, tiêu chảy", "Rối loạn tiêu hóa có thể do nhiều nguyên nhân khác nhau"),
            ("Viêm họng", "Đau họng, khó nuốt, sưng họng", "Tình trạng viêm nhiễm ở vùng họng"),
            ("Dị ứng", "Ngứa, phát ban, sưng tấy", "Phản ứng của cơ thể với các chất gây dị ứng")
        ]
        
        for disease in diseases:
            cursor.execute("""
                INSERT IGNORE INTO diseases (name, symptoms, description) 
                VALUES (%s, %s, %s)
            """, disease)
        
        print("✓ Sample diseases inserted!")
        
        # Sample medicines (without images for now)
        medicines = [
            ("Panadol", "Thuốc giảm đau, hạ sốt", "Paracetamol 500mg", "Uống 1-2 viên mỗi 4-6 giờ", "Có thể gây tổn thương gan nếu dùng quá liều", None, None),
            ("Aspirin", "Thuốc giảm đau, chống viêm", "Acid acetylsalicylic 325mg", "Uống 1-2 viên mỗi 4 giờ", "Có thể gây kích ứng dạ dày", None, None),
            ("Vitamin C", "Bổ sung vitamin C, tăng sức đề kháng", "Vitamin C 1000mg", "Uống 1 viên mỗi ngày", "Hiếm khi có tác dụng phụ", None, None)
        ]
        
        for medicine in medicines:
            cursor.execute("""
                INSERT IGNORE INTO medicines (name, description, ingredients, usage_instructions, side_effects, image_path, image_features) 
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, medicine)
        
        print("✓ Sample medicines inserted!")
        
    except Error as e:
        print(f"⚠️  Warning: Could not insert sample data: {e}")

if __name__ == "__main__":
    print("🚀 Setting up Medicine Recognition Database...")
    print("=" * 50)
    create_database()
