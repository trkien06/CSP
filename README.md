# Lập lịch thời khóa biểu bằng bài toán thỏa mãn ràng buộc (CSP)

Bài tập lớn học phần **Trí tuệ nhân tạo (IT6094)** — Nhóm 7, lớp IT6094001
Trường Đại học Công nghiệp Hà Nội
Giảng viên hướng dẫn: cô Dương Thị Hiền Thanh

## Giới thiệu

Xếp thời khóa biểu bằng tay rất dễ bị trùng: giảng viên trùng giờ dạy, hai lớp
xếp chung một phòng, hoặc lớp phải học hai môn trong cùng một khung giờ. Đề tài
này mô hình hóa việc xếp lịch thành bài toán thỏa mãn ràng buộc (Constraint
Satisfaction Problem - CSP) rồi cài đặt 4 phương pháp giải để so sánh với nhau:

1. **Backtracking thuần** — duyệt quay lui theo thứ tự cố định.
2. **Backtracking + MRV + Forward Checking** — chọn biến có miền giá trị còn lại
   nhỏ nhất trước, đồng thời loại sớm các giá trị gây xung đột.
3. **Min-Conflicts** — bắt đầu từ một lịch đầy đủ nhưng còn xung đột, rồi lặp lại
   việc sửa buổi học đang vi phạm nhiều nhất (khởi tạo ngẫu nhiên, tối đa 20 lần
   khởi động lại).
4. **CP-SAT (OR-Tools)** — khai báo biến, ràng buộc và hàm mục tiêu cho bộ giải
   của Google, bộ giải tự tìm nghiệm tối ưu.

## Mô hình bài toán

- **Biến:** mỗi buổi học của một lớp học phần.
- **Miền giá trị:** các cặp (khung giờ, phòng học) mà buổi học có thể nhận.
- **Ràng buộc cứng:**
  - C1: một giảng viên không dạy hai buổi trong cùng khung giờ;
  - C2: một phòng không xếp hai buổi trong cùng khung giờ;
  - C3: một lớp không học hai buổi trong cùng khung giờ;
  - C4: xếp đủ số buổi quy định cho mỗi lớp;
  - C5: phòng phải đủ sức chứa (và đúng loại phòng với bộ ví dụ);
  - C6: không xếp vào khung giờ giảng viên đã báo bận.
- **Ràng buộc mềm:** ưu tiên xếp buổi học vào ca sáng. Điểm chất lượng của một
  lịch là **S = số buổi xếp được vào ca sáng**, càng cao càng tốt.

## Dữ liệu thực nghiệm

Chương trình chạy trên 3 bộ dữ liệu có quy mô tăng dần:

| Bộ dữ liệu | Lớp | Giảng viên | Phòng | Số buổi |
|---|---|---|---|---|
| Ví dụ minh họa | 3 | 3 | 3 | 6 |
| Bộ 1 - Chuẩn | 12 | 5 | 3 | 24 |
| Bộ 2 - Mở rộng | 16 | 8 | 5 | 48 |

Khung giờ gồm 5 ngày (Thứ 2 đến Thứ 6), mỗi ngày 2 ca sáng/chiều.

## Kết quả

Kết quả đo trên cùng một máy, khớp với Bảng 3.1 trong báo cáo:

**Bộ 1 (24 buổi)**

| Thuật toán | Thời gian | Điểm S |
|---|---|---|
| Backtracking thuần | 0,3 ms | 12/24 |
| MRV + Forward Checking | 0,8 ms | 14/24 |
| Min-Conflicts | 5,0 ms (34 bước sửa) | 13/24 |
| CP-SAT | 35,9 ms | **15/24 (tối ưu)** |

**Bộ 2 (48 buổi)**

| Thuật toán | Thời gian | Điểm S |
|---|---|---|
| Backtracking thuần | vượt giới hạn 300.000 nút, không ra lịch | — |
| MRV + Forward Checking | 4,1 ms (49 nút) | 25/48 |
| Min-Conflicts | 71,9 ms (145 bước sửa) | 24/48 |
| CP-SAT | 186,6 ms | **25/48 (tối ưu)** |

Nhận xét ngắn: MRV + Forward Checking nhanh nhất và vẫn tìm được lịch tốt,
CP-SAT chậm hơn nhưng chứng minh được nghiệm tối ưu, Min-Conflicts linh hoạt
khi cần sửa lịch có sẵn, còn Backtracking thuần chỉ hợp với bài toán nhỏ —
lên Bộ 2 là không duyệt hết nổi.

## Cách chạy

### Bản Python (cửa sổ lệnh)

```bash
python demo.py
```

Ba thuật toán Backtracking, MRV + Forward Checking và Min-Conflicts chỉ dùng
thư viện chuẩn của Python. Riêng CP-SAT cần cài thêm OR-Tools:

```bash
pip install ortools
```

Trong chương trình: chọn bộ dữ liệu, chương trình chạy cả 4 thuật toán, in
lưới thời khóa biểu theo khung giờ và kiểm tra lại 6 ràng buộc C1–C6.

### Bản web

Mở file `demo-web-ttnt.html` bằng trình duyệt là chạy, không cần cài đặt hay
máy chủ. Ba thuật toán Backtracking, MRV + Forward Checking và Min-Conflicts
chạy trực tiếp bằng JavaScript trên trình duyệt; kết quả CP-SAT là nghiệm
OR-Tools tính sẵn và được ghi rõ trên trang. Lưu ý Backtracking thuần ở Bộ 2
chạy tới giới hạn 300.000 nút mất khoảng 16 giây, trang sẽ đứng trong lúc đó.

## Cấu trúc thư mục

```
.
├── demo.py              # chương trình chính bản Python: menu, in lịch, kiểm tra C1–C6
├── engine.py            # dữ liệu 3 bộ và cài đặt 4 thuật toán
├── demo-web-ttnt.html   # bản demo giao diện web, chạy offline
└── README.md
```

## Hạn chế

- Dữ liệu còn nhỏ và tự xây dựng, chưa lấy từ lịch học thật của trường.
- Ràng buộc mềm mới tính một tiêu chí là ca sáng; thực tế còn nhiều tiêu chí
  khác như khoảng trống giữa các buổi, nguyện vọng giảng viên, phòng chuyên dụng.
- Min-Conflicts dùng tìm kiếm cục bộ nên không đảm bảo nghiệm tối ưu, kết quả
  phụ thuộc vào khởi tạo ngẫu nhiên (chương trình cố định hạt giống 42 để
  kết quả lặp lại được).

## Thành viên nhóm 7

- Vũ Đoàn Trung Kiên
- Đỗ Văn Dương
- Nguyễn Tiến Thành
- Lý Duy Anh
- Nguyễn Văn Mạnh
