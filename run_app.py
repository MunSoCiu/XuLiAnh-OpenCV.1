#!/usr/bin/env python3
"""
Script khởi chạy nhanh cho hệ thống nhận dạng thuốc
Tự động chọn port khả dụng và khởi chạy ứng dụng
"""

import socket
import subprocess
import sys
import os

def find_free_port(start_port=5000):
    """Tìm port trống để chạy ứng dụng"""
    for port in range(start_port, start_port + 100):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('localhost', port))
                return port
        except OSError:
            continue
    return None

def main():
    print("🚀 Khởi chạy hệ thống nhận dạng thuốc...")
    
    # Tìm port trống
    port = find_free_port()
    if not port:
        print("❌ Không tìm thấy port trống!")
        return
    
    print(f"📡 Sử dụng port: {port}")
    
    # Cập nhật port trong app_simple.py
    app_file = "app_simple.py"
    if os.path.exists(app_file):
        with open(app_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Thay đổi port
        import re
        content = re.sub(r'port=\d+', f'port={port}', content)
        
        with open(app_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ Đã cập nhật port thành {port}")
        
        # Chạy ứng dụng
        print("🌐 Khởi chạy web server...")
        print(f"🔗 Truy cập: http://localhost:{port}")
        print("⏹️  Nhấn Ctrl+C để dừng")
        
        try:
            subprocess.run([sys.executable, app_file])
        except KeyboardInterrupt:
            print("\n👋 Đã dừng ứng dụng!")
    else:
        print(f"❌ Không tìm thấy file {app_file}")

if __name__ == "__main__":
    main()
