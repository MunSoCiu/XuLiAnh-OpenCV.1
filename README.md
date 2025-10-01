# Hệ thống nhận dạng thuốc bằng xử lý ảnh

Một ứng dụng web Flask sử dụng trí tuệ nhân tạo để nhận dạng thuốc từ hình ảnh và đưa ra thông tin về bệnh phù hợp.

## Tính năng chính

- **Nhận dạng thuốc**: Upload hình ảnh thuốc để nhận dạng tự động
- **Quản lý cơ sở dữ liệu**: Thêm thuốc, bệnh và tạo liên kết
- **Xử lý ảnh**: Sử dụng OpenCV để trích xuất đặc trưng hình ảnh
- **Giao diện thân thiện**: Web interface hiện đại với Bootstrap

## Cài đặt

### 1. Cài đặt Python dependencies

```bash
pip install -r requirements.txt
```

### 2. Cài đặt và cấu hình MySQL

1. Cài đặt MySQL Server và phpMyAdmin
2. Tạo database mới tên `medicine_db`
3. Cập nhật thông tin kết nối database trong file `Docter_IACO.py`:

```python
DB_CONFIG = {
    'host': 'localhost',
    'database': 'medicine_db',
    'user': 'root',
    'password': 'your_password_here'  # Thay đổi password
}
```

### 3. Tạo thư mục uploads

```bash
mkdir -p static/uploads
```

## Chạy ứng dụng

```bash
python Docter_IACO.py
```

Ứng dụng sẽ chạy tại: http://localhost:5000

## Cách sử dụng

### 1. Thêm dữ liệu ban đầu

1. Truy cập `/admin` để vào trang quản trị
2. Thêm thuốc mới với hình ảnh
3. Thêm thông tin bệnh
4. Tạo liên kết giữa thuốc và bệnh

### 2. Nhận dạng thuốc

1. Truy cập trang chủ `/`
2. Upload hình ảnh thuốc
3. Hệ thống sẽ phân tích và trả về kết quả

## Cấu trúc dự án

```
├── Docter_IACO.py          # File chính của ứng dụng
├── requirements.txt        # Dependencies Python
├── README.md              # Hướng dẫn sử dụng
├── templates/             # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── admin.html
│   ├── add_medicine.html
│   ├── add_disease.html
│   └── link_medicine_disease.html
├── static/
│   ├── css/
│   │   └── style.css      # CSS tùy chỉnh
│   ├── js/
│   │   └── main.js        # JavaScript
│   └── uploads/           # Thư mục lưu hình ảnh
```

## Công nghệ sử dụng

- **Backend**: Flask (Python)
- **Database**: MySQL
- **Image Processing**: OpenCV, PIL
- **Machine Learning**: scikit-learn
- **Frontend**: Bootstrap 5, JavaScript
- **Feature Extraction**: ORB (Oriented FAST and Rotated BRIEF)

## Thuật toán nhận dạng

1. **Trích xuất đặc trưng**: Sử dụng ORB detector để trích xuất keypoints và descriptors
2. **So sánh**: Sử dụng BFMatcher để tìm matches giữa hình ảnh
3. **Tính điểm tương đồng**: Dựa trên số lượng good matches
4. **Tìm kết quả tốt nhất**: Chọn thuốc có điểm tương đồng cao nhất

## Lưu ý quan trọng

- Đảm bảo MySQL server đang chạy
- Hình ảnh thuốc nên rõ nét và có độ phân giải tốt
- Thêm đủ dữ liệu mẫu để hệ thống hoạt động hiệu quả
- Backup database thường xuyên

## Troubleshooting

### Lỗi kết nối database
- Kiểm tra MySQL server có đang chạy
- Xác nhận thông tin kết nối trong DB_CONFIG

### Lỗi import OpenCV
```bash
pip install opencv-python
```

### Lỗi không tìm thấy template
- Đảm bảo thư mục templates tồn tại
- Kiểm tra đường dẫn file template

## Phát triển thêm

- Thêm nhiều thuật toán ML khác (CNN, SIFT, SURF)
- Tích hợp API nhận dạng text trên thuốc (OCR)
- Thêm tính năng tìm kiếm thuốc theo tên
- Tối ưu hóa performance cho database lớn
- Thêm authentication và authorization

## Liên hệ

Dự án được phát triển cho môn Xử lý ảnh.
