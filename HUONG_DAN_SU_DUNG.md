# HỆ THỐNG NHẬN DẠNG THUỐC BẰNG XỬ LÝ ẢNH

## 📋 MÔ TẢ DỰ ÁN
Hệ thống nhận dạng thuốc sử dụng trí tuệ nhân tạo và xử lý ảnh để:
- Nhận dạng thuốc từ hình ảnh
- Đưa ra thông tin về bệnh phù hợp
- Quản lý cơ sở dữ liệu thuốc và bệnh

## 📁 CẤU TRÚC THỦ MỤC

```
xulyanh_nhandangthuoc/
├── app_simple.py              # Ứng dụng chính (SQLite)
├── Docter_IACO.py            # Ứng dụng MySQL (đầy đủ)
├── create_database.sql       # Script tạo database MySQL
├── setup_database.py         # Script setup database
├── requirements.txt          # Dependencies Python
├── README.md                 # Hướng dẫn chi tiết
├── HUONG_DAN_SU_DUNG.md     # File này
├── templates/                # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── admin.html
│   ├── add_medicine.html
│   ├── add_disease.html
│   └── link_medicine_disease.html
├── static/                   # CSS, JS, uploads
│   ├── css/style.css
│   ├── js/main.js
│   └── uploads/
└── sample_images/            # Hình ảnh mẫu để test
    ├── 20201230_022714_844908_PANADOL_013_thuoc_gi_max_1800x1800_png_7f55dbd3cb.png
    ├── images.jpeg
    └── tải xuống.jpeg
```

## 🚀 CÁCH CHẠY ỨNG DỤNG

### Bước 1: Cài đặt dependencies
```bash
pip3 install -r requirements.txt
```

### Bước 2: Chạy ứng dụng
**Option A: SQLite (Đơn giản)**
```bash
python3 app_simple.py
```
Truy cập: http://localhost:5002

**Option B: MySQL (Đầy đủ)**
1. Tạo database trong phpMyAdmin với file `create_database.sql`
2. Cập nhật mật khẩu MySQL trong `Docter_IACO.py`
3. Chạy: `python3 Docter_IACO.py`

## 🎯 CÁCH SỬ DỤNG

### 1. Thêm dữ liệu thuốc
- Truy cập `/admin`
- Click "Thêm thuốc mới"
- Upload hình ảnh từ thư mục `sample_images/`
- Điền thông tin thuốc

### 2. Thêm dữ liệu bệnh
- Click "Thêm bệnh mới"
- Nhập tên bệnh, triệu chứng, mô tả

### 3. Tạo liên kết thuốc-bệnh
- Click "Liên kết thuốc - bệnh"
- Chọn thuốc và bệnh phù hợp
- Đánh giá mức độ hiệu quả

### 4. Test nhận dạng
- Về trang chủ `/`
- Upload hình ảnh thuốc
- Xem kết quả nhận dạng

## 🔧 CÔNG NGHỆ SỬ DỤNG
- **Backend**: Flask (Python)
- **Database**: SQLite / MySQL
- **Image Processing**: OpenCV (ORB feature extraction)
- **Frontend**: Bootstrap 5, JavaScript
- **AI**: Feature matching với BFMatcher

## 📊 DỮ LIỆU MẪU
Database đã có sẵn:
- 15 loại bệnh
- 15 loại thuốc
- 30+ liên kết thuốc-bệnh

## 🐛 TROUBLESHOOTING
- **Port đã sử dụng**: Thay đổi port trong code
- **Lỗi OpenCV**: `pip3 install opencv-python`
- **Lỗi MySQL**: Kiểm tra kết nối database

## 📝 GHI CHÚ
- Hình ảnh thuốc nên rõ nét, độ phân giải tốt
- Thêm đủ dữ liệu mẫu để hệ thống hoạt động hiệu quả
- Backup database thường xuyên
