-- SQL script to create medicine recognition database in phpMyAdmin
-- Copy and paste these commands into phpMyAdmin SQL tab

-- Create database
CREATE DATABASE IF NOT EXISTS medicine_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Use the database
USE medicine_db;

-- Create medicines table
CREATE TABLE IF NOT EXISTS medicines (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    ingredients TEXT,
    usage_instructions TEXT,
    side_effects TEXT,
    image_path VARCHAR(500),
    image_features LONGTEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create diseases table
CREATE TABLE IF NOT EXISTS diseases (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    symptoms TEXT,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create medicine_disease_mapping table
CREATE TABLE IF NOT EXISTS medicine_disease_mapping (
    id INT AUTO_INCREMENT PRIMARY KEY,
    medicine_id INT,
    disease_id INT,
    effectiveness_score FLOAT DEFAULT 1.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (medicine_id) REFERENCES medicines(id) ON DELETE CASCADE,
    FOREIGN KEY (disease_id) REFERENCES diseases(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Insert comprehensive diseases data
INSERT INTO diseases (name, symptoms, description) VALUES
('Đau đầu', 'Đau đầu, chóng mặt, buồn nôn, nhạy cảm với ánh sáng', 'Tình trạng đau đầu thường gặp, có thể do căng thẳng, mệt mỏi, thiếu ngủ hoặc các nguyên nhân khác'),
('Cảm cúm', 'Sốt, ho, nghẹt mũi, đau họng, mệt mỏi, đau nhức cơ thể', 'Bệnh nhiễm trùng đường hô hấp do virus gây ra, thường kéo dài 7-10 ngày'),
('Đau bụng', 'Đau bụng, buồn nôn, tiêu chảy, chướng bụng, khó tiêu', 'Rối loạn tiêu hóa có thể do nhiều nguyên nhân: thức ăn, stress, vi khuẩn'),
('Viêm họng', 'Đau họng, khó nuốt, sưng họng, ho khan, sốt nhẹ', 'Tình trạng viêm nhiễm ở vùng họng do virus hoặc vi khuẩn'),
('Dị ứng', 'Ngứa, phát ban, sưng tấy, hắt hơi, chảy nước mũi', 'Phản ứng của cơ thể với các chất gây dị ứng như phấn hoa, thức ăn'),
('Sốt', 'Sốt cao trên 38°C, ớn lạnh, đau nhức cơ thể, mệt mỏi', 'Tình trạng thân nhiệt tăng cao do nhiễm trùng hoặc viêm nhiễm'),
('Đau răng', 'Đau răng dữ dội, sưng nướu, nhạy cảm với nóng lạnh', 'Tình trạng đau do sâu răng, viêm tủy hoặc viêm nướu'),
('Viêm khớp', 'Đau khớp, sưng, cứng khớp, khó cử động', 'Tình trạng viêm các khớp gây đau và hạn chế vận động'),
('Cao huyết áp', 'Đau đầu, chóng mặt, mệt mỏi, đánh trống ngực', 'Tình trạng huyết áp cao có thể gây biến chứng tim mạch'),
('Tiểu đường', 'Khát nước nhiều, tiểu nhiều, mệt mỏi, sụt cân', 'Bệnh rối loạn chuyển hóa đường trong máu'),
('Viêm dạ dày', 'Đau thượng vị, buồn nôn, ợ hơi, đầy bụng', 'Tình trạng viêm niêm mạc dạ dày do nhiều nguyên nhân'),
('Táo bón', 'Khó đi tiêu, đau bụng, chướng bụng', 'Tình trạng đại tiện khó khăn, ít hơn 3 lần/tuần'),
('Tiêu chảy', 'Đi tiêu lỏng nhiều lần, đau bụng, mất nước', 'Tình trạng đại tiện lỏng do nhiễm trùng hoặc rối loạn tiêu hóa'),
('Mất ngủ', 'Khó ngủ, ngủ không sâu, thức giấc sớm, mệt mỏi', 'Rối loạn giấc ngủ ảnh hưởng đến chất lượng cuộc sống'),
('Stress', 'Lo âu, căng thẳng, mệt mỏi, khó tập trung', 'Tình trạng căng thẳng tâm lý ảnh hưởng đến sức khỏe');

-- Insert comprehensive medicines data
INSERT INTO medicines (name, description, ingredients, usage_instructions, side_effects) VALUES
('Panadol', 'Thuốc giảm đau, hạ sốt hiệu quả và an toàn', 'Paracetamol 500mg', 'Người lớn: 1-2 viên mỗi 4-6 giờ, không quá 8 viên/ngày. Trẻ em: theo cân nặng', 'Hiếm gặp. Có thể gây tổn thương gan nếu dùng quá liều hoặc uống rượu'),
('Aspirin', 'Thuốc giảm đau, chống viêm, chống đông máu', 'Acid acetylsalicylic 325mg', 'Uống 1-2 viên mỗi 4-6 giờ sau ăn, không quá 12 viên/ngày', 'Kích ứng dạ dày, chảy máu, ù tai. Không dùng cho trẻ dưới 16 tuổi'),
('Vitamin C', 'Bổ sung vitamin C, tăng sức đề kháng, chống oxy hóa', 'Vitamin C (Ascorbic acid) 1000mg', 'Uống 1 viên mỗi ngày sau ăn sáng, uống nhiều nước', 'Hiếm khi có tác dụng phụ. Liều cao có thể gây tiêu chảy'),
('Ibuprofen', 'Thuốc giảm đau, hạ sốt, chống viêm mạnh', 'Ibuprofen 400mg', 'Uống 1 viên mỗi 6-8 giờ sau ăn, không quá 3 viên/ngày', 'Đau dạ dày, chóng mặt, phù. Không dùng khi có loét dạ dày'),
('Loratadine', 'Thuốc chống dị ứng thế hệ mới, ít gây buồn ngủ', 'Loratadine 10mg', 'Uống 1 viên mỗi ngày, có thể uống lúc đói hoặc no', 'Ít tác dụng phụ. Có thể gây khô miệng, đau đầu nhẹ'),
('Omeprazole', 'Thuốc ức chế acid dạ dày, điều trị loét', 'Omeprazole 20mg', 'Uống 1 viên mỗi sáng trước ăn 30 phút', 'Đau đầu, buồn nôn, tiêu chảy. Dùng dài hạn có thể thiếu B12'),
('Metformin', 'Thuốc điều trị tiểu đường type 2', 'Metformin HCl 500mg', 'Uống 1-2 viên mỗi ngày sau ăn', 'Buồn nôn, tiêu chảy, đau bụng. Hiếm khi gây toan lactic'),
('Amlodipine', 'Thuốc điều trị cao huyết áp, đau thắt ngực', 'Amlodipine 5mg', 'Uống 1 viên mỗi ngày, cùng giờ hàng ngày', 'Phù chân, đau đầu, mệt mỏi, đỏ mặt'),
('Simvastatin', 'Thuốc giảm cholesterol, bảo vệ tim mạch', 'Simvastatin 20mg', 'Uống 1 viên mỗi tối sau ăn', 'Đau cơ, đau đầu, rối loạn tiêu hóa. Theo dõi men gan'),
('Cetirizine', 'Thuốc chống dị ứng, giảm ngứa hiệu quả', 'Cetirizine HCl 10mg', 'Uống 1 viên mỗi ngày, tốt nhất vào buổi tối', 'Buồn ngủ, khô miệng, mệt mỏi'),
('Diclofenac', 'Thuốc chống viêm giảm đau mạnh', 'Diclofenac sodium 50mg', 'Uống 1 viên mỗi 8-12 giờ sau ăn', 'Đau dạ dày, chóng mặt, phù. Không dùng khi có bệnh tim'),
('Loperamide', 'Thuốc chống tiêu chảy cấp tính', 'Loperamide HCl 2mg', 'Uống 2 viên ban đầu, sau đó 1 viên sau mỗi lần tiêu chảy', 'Táo bón, buồn nôn, chóng mặt, đau bụng'),
('Bisacodyl', 'Thuốc nhuận tràng điều trị táo bón', 'Bisacodyl 5mg', 'Uống 1-2 viên trước khi đi ngủ, uống nhiều nước', 'Đau bụng, tiêu chảy, buồn nôn nếu dùng quá liều'),
('Zolpidem', 'Thuốc ngủ điều trị mất ngủ ngắn hạn', 'Zolpidem tartrate 10mg', 'Uống 1 viên trước khi đi ngủ, đảm bảo ngủ đủ 7-8 tiếng', 'Buồn ngủ ban ngày, chóng mặt, có thể gây phụ thuộc'),
('Alprazolam', 'Thuốc an thần điều trị lo âu, hoảng loạn', 'Alprazolam 0.5mg', 'Uống 0.5-1mg mỗi 8 giờ theo chỉ định bác sĩ', 'Buồn ngủ, chóng mặt, có thể gây phụ thuộc, không ngừng đột ngột');

-- Create comprehensive medicine-disease mappings
INSERT INTO medicine_disease_mapping (medicine_id, disease_id, effectiveness_score) VALUES
-- Panadol mappings
(1, 1, 0.9), (1, 6, 0.9), (1, 7, 0.7), (1, 2, 0.6),
-- Aspirin mappings  
(2, 1, 0.8), (2, 7, 0.8), (2, 8, 0.7), (2, 6, 0.7),
-- Vitamin C mappings
(3, 2, 0.7), (3, 5, 0.6), (3, 15, 0.5),
-- Ibuprofen mappings
(4, 1, 0.9), (4, 4, 0.8), (4, 8, 0.9), (4, 6, 0.8), (4, 7, 0.8),
-- Loratadine mappings
(5, 5, 0.9), (5, 2, 0.6),
-- Omeprazole mappings
(6, 11, 0.9), (6, 3, 0.7),
-- Metformin mappings
(7, 10, 0.9),
-- Amlodipine mappings
(8, 9, 0.9),
-- Simvastatin mappings
(9, 9, 0.8),
-- Cetirizine mappings
(10, 5, 0.9), (10, 2, 0.6),
-- Diclofenac mappings
(11, 8, 0.9), (11, 1, 0.8), (11, 7, 0.8),
-- Loperamide mappings
(12, 13, 0.9), (12, 3, 0.7),
-- Bisacodyl mappings
(13, 12, 0.9),
-- Zolpidem mappings
(14, 14, 0.9),
-- Alprazolam mappings
(15, 15, 0.9), (15, 14, 0.7);

-- Show created tables and data
SHOW TABLES;

-- Show sample data
SELECT 'Diseases Count' as Info, COUNT(*) as Count FROM diseases
UNION ALL
SELECT 'Medicines Count' as Info, COUNT(*) as Count FROM medicines
UNION ALL  
SELECT 'Mappings Count' as Info, COUNT(*) as Count FROM medicine_disease_mapping;
