# Lập lịch thời khóa biểu bằng bài toán thỏa mãn ràng buộc (CSP)

Bài tập lớn học phần **Trí tuệ nhân tạo (IT6094)** — Nhóm 7, lớp IT6094001
Trường Đại học Công nghiệp Hà Nội
Giảng viên hướng dẫn: cô Dương Thị Hiền Thanh

## Giới thiệu

Xếp thời khóa biểu bằng tay rất dễ bị trùng: giảng viên trùng giờ dạy, hai lớp
xếp chung một phòng, hoặc lớp phải học hai môn trong cùng một khung giờ. Đề tài
này mô hình hóa việc xếp lịch thành bài toán thỏa mãn ràng buộc (Constraint
Satisfaction Problem - CSP) rồi cài đặt 4 phương pháp giải để so sánh với nhau:

1. **Quay lui thuần** — duyệt quay lui theo thứ tự cố định.
2. **Quay lui + MRV + Kiểm tra trước (Forward Checking)** — chọn biến có miền giá trị còn lại
   nhỏ nhất trước, đồng thời loại sớm các giá trị gây xung đột.
3. **Min-Conflicts (tìm kiếm cục bộ)** — bắt đầu từ một lịch đầy đủ nhưng còn xung đột, rồi lặp lại
   việc sửa buổi học đang vi phạm nhiều nhất (khởi tạo ngẫu nhiên, tối đa 20 lần
   khởi động lại).
4. **Bộ giải CP-SAT (OR-Tools)** — khai báo biến, ràng buộc và hàm mục tiêu cho bộ giải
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
| Bộ dữ liệu 1 | 12 | 5 | 3 | 24 |
| Bộ dữ liệu 2 | 16 | 8 | 5 | 48 |

Khung giờ gồm 5 ngày (Thứ 2 đến Thứ 6), mỗi ngày 2 ca sáng/chiều.

## Kết quả

Kết quả đo trên cùng một máy, khớp với Bảng 3.1 trong báo cáo:

**Bộ dữ liệu 1 (24 buổi)**

| Thuật toán | Thời gian | Điểm S |
|---|---|---|
| Quay lui thuần | 0,3 ms | 12/24 |
| Quay lui + MRV + Kiểm tra trước | 0,8 ms | 14/24 |
| Min-Conflicts | 5,0 ms (34 bước sửa) | 13/24 |
| CP-SAT | 35,9 ms | **15/24 (tối ưu)** |

**Bộ dữ liệu 2 (48 buổi)**

| Thuật toán | Thời gian | Điểm S |
|---|---|---|
| Quay lui thuần | vượt giới hạn 300.000 nút, không ra lịch | — |
| Quay lui + MRV + Kiểm tra trước | 4,1 ms (49 nút) | 25/48 |
| Min-Conflicts | 71,9 ms (145 bước sửa) | 24/48 |
| CP-SAT | 186,6 ms | **25/48 (tối ưu)** |

Nhận xét ngắn: MRV + Forward Checking nhanh nhất và vẫn tìm được lịch tốt,
CP-SAT chậm hơn nhưng chứng minh được nghiệm tối ưu, Min-Conflicts linh hoạt
khi cần sửa lịch có sẵn, còn Quay lui thuần chỉ hợp với bài toán nhỏ —
lên Bộ dữ liệu 2 là không duyệt hết nổi.

## Cách chạy

### Bản Python (cửa sổ lệnh)

```bash
python demo.py
```

Ba thuật toán Quay lui thuần, Quay lui + MRV + Kiểm tra trước và Min-Conflicts chỉ dùng
thư viện chuẩn của Python. Riêng CP-SAT cần cài thêm OR-Tools:

```bash
pip install ortools
```

Trong chương trình: chọn bộ dữ liệu, chương trình chạy cả 4 thuật toán, in
lưới thời khóa biểu theo khung giờ và kiểm tra lại 6 ràng buộc C1–C6.

### Bản web

Mở file `demo-web-ttnt.html` bằng trình duyệt là chạy, không cần cài đặt hay
máy chủ. Giao diện một trang giống trong báo cáo: thanh tiêu đề xanh, khu vực
chọn bộ dữ liệu/thuật toán, nút Xếp lịch, So sánh cả 4 thuật toán và Xem dữ
liệu đầu vào; sau khi xếp lịch có 5 thẻ chỉ số (trạng thái nghiệm, thời gian
chạy, số nút duyệt/bước lặp, điểm S, số buổi đã xếp), phần kiểm tra lại các
ràng buộc C1–C6, lưới thời khóa biểu có lọc nhanh theo lớp hoặc giảng viên,
và bảng so sánh 4 thuật toán. Ba thuật toán Quay lui thuần, Quay lui + MRV + Kiểm tra trước và Min-Conflicts
chạy trực tiếp bằng JavaScript trên trình duyệt; kết quả CP-SAT là nghiệm
OR-Tools tính sẵn và được ghi rõ trên trang. Lưu ý Quay lui thuần ở Bộ dữ liệu 2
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
