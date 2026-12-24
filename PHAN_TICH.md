# Phân tích và thiết kế: lượt dùng mã khuyến mãi

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add_code` | `code: str`, `max_uses: int` | `str`: `"Đã thêm mã <MÃ> (<N> lượt)"` | - Mã đã tồn tại (kể cả viết khác kiểu/khoảng trắng): `"Mã đã tồn tại: <MÃ>"`<br>- `max_uses < 1`: `"Số lượt không hợp lệ: <N>"` |
| `use` | `customer: str`, `code: str` | `str`: `"Áp dụng <MÃ> cho <KHÁCH> (còn <K> lượt)"` | - Mã không tồn tại: `"Mã không tồn tại: <MÃ>"`<br>- Khách đã dùng mã này (kể cả viết khác kiểu/khoảng trắng): `"<KHÁCH> đã dùng mã <MÃ>"`<br>- Mã hết lượt (`remaining == 0`): `"Mã <MÃ> đã hết lượt"` |
| `remaining` | `code: str` | `int`: số lượt còn lại (`>= 0`) | - Mã không tồn tại: `-1` |

## 2. Chạy tay use của kịch bản

*(Kịch bản trong `luot_dung_ma.py` sau khi đã chạy `add_code("XANH50", 2)`)*

| Lệnh | Lượt còn lại XANH50 | Các cặp (khách, mã) đã dùng | Thông báo |
|---|---|---|---|
| `use("KH001", "XANH50")` | 1 | `{("KH001", "XANH50")}` | `Áp dụng XANH50 cho KH001 (còn 1 lượt)` |
| `use("kh001", " xanh50")` | 1 | `{("KH001", "XANH50")}` | `KH001 đã dùng mã XANH50` |
| `use("KH002", "XANH50")` | 0 | `{("KH001", "XANH50"), ("KH002", "XANH50")}` | `Áp dụng XANH50 cho KH002 (còn 0 lượt)` |
| `use("KH003", "XANH50")` | 0 | `{("KH001", "XANH50"), ("KH002", "XANH50")}` | `Mã XANH50 đã hết lượt` |
| `use("KH003", "TET2026")` | 0 | `{("KH001", "XANH50"), ("KH002", "XANH50")}` | `Mã không tồn tại: TET2026` |

## 3. Thiết kế dữ liệu, khóa tuple

- **`self._remaining` (`dict`)**: lưu ánh xạ `code_chuan_hoa -> so_luot_con_lai`. Tra cứu, thêm mới và cập nhật số lượt đều đạt $O(1)$ trung bình.
- **`self._used` (`set`)**: lưu các cặp `(customer_chuan_hoa, code_chuan_hoa)` đã áp dụng thành công. Kiểm tra khách đã dùng mã chưa đạt $O(1)$ trung bình.
- **Vì sao `(khách, mã)` là `tuple`?**
  - Phần tử đưa vào `set` bắt buộc phải **băm được (hashable)** và **bất biến (immutable)**. `list` là kiểu khả biến nên không thể làm phần tử của `set`, còn `tuple` chứa hai chuỗi `(str, str)` là bất biến và có giá trị băm cố định.
  - Ngoài ra, dùng `tuple` đảm bảo tách biệt rõ ràng hai thành phần `("KH001", "A")` và `("KH00", "1A")`, tránh lỗi đụng độ khi nối chuỗi thủ công.

## 4. Thứ tự kiểm tra

Trong `use`, thứ tự bắt buộc là: **(1) mã tồn tại → (2) khách đã dùng mã chưa → (3) mã còn lượt không**.

- **Ví dụ khi đổi thứ tự (2) và (3)**:
  - Cho mã `A` có `1` lượt. `KH1` dùng mã `A` thành công → `A` còn `0` lượt.
  - `KH1` gọi tiếp `use("KH1", "A")`:
    - Thứ tự đúng (`đã dùng` trước `hết lượt`): trả `"KH1 đã dùng mã A"`.
    - Nếu đổi ngược (`hết lượt` trước `đã dùng`): sẽ trả `"Mã A đã hết lượt"`, làm sai lý do thống kê từ chối.

## 5. Chi phí nếu dùng list

Nếu lưu danh sách khách đã dùng của một mã bằng `list` và kiểm tra `customer in used_list`:
- Với **100.000** yêu cầu trên cùng một mã **60.000** lượt (80.000 khách), mỗi lần kiểm tra phải duyệt tuyến tính $O(k)$ với $k$ là số khách đã dùng tại thời điểm đó (tăng dần từ $0$ đến $60.000$).
- Giai đoạn 1 (từ yêu cầu $1$ đến $60.000$): khoảng $\frac{60.000 \times 59.999}{2} \approx 1,8 \times 10^9$ phép so sánh.
- Giai đoạn 2 (40.000 yêu cầu còn lại khi danh sách đã có 60.000 khách): tối đa $40.000 \times 60.000 = 2,4 \times 10^9$ phép so sánh (hoặc ít hơn một chút nếu có khách trùng ở giữa list).
- Tổng cộng khoảng **3 đến 4,2 tỷ phép so sánh** ($O(N \cdot M)$), rất dễ vượt quá giới hạn 2 giây của hệ thống.

## 6. Bộ dữ liệu thử

### Kịch bản riêng tự thiết kế
Mã `TET2026` có `2` lượt, 3 khách `KH1`, `KH2`, `KH3` dùng xen kẽ với `KH1` dùng lại mã:

1. `add_code("TET2026", 2)` → dự đoán: `Đã thêm mã TET2026 (2 lượt)`
2. `use("KH1", "TET2026")` → dự đoán: `Áp dụng TET2026 cho KH1 (còn 1 lượt)`
3. `use("kh1 ", " tet2026")` → dự đoán: `KH1 đã dùng mã TET2026`
4. `use("KH2", "TET2026")` → dự đoán: `Áp dụng TET2026 cho KH2 (còn 0 lượt)`
5. `use("KH1", "TET2026")` → dự đoán: `KH1 đã dùng mã TET2026`
6. `use("KH3", "TET2026")` → dự đoán: `Mã TET2026 đã hết lượt`

*(Kết quả chạy thật khớp hoàn toàn với dự đoán trên.)*

### Bảng bộ dữ liệu thử (phủ đủ 5 bẫy)

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `add_code("XANH50", 2)` | `Đã thêm mã XANH50 (2 lượt)` | `Đã thêm mã XANH50 (2 lượt)` |
| `add_code(" xanh50", 5)` (Bẫy 3, 4) | `Mã đã tồn tại: XANH50` | `Mã đã tồn tại: XANH50` |
| `add_code("SANBAY", 0)` (Bẫy 4) | `Số lượt không hợp lệ: 0` | `Số lượt không hợp lệ: 0` |
| `use("KH001", "XANH50")` rồi `use("kh001", " xanh50")` (Bẫy 1, 3) | `KH001 đã dùng mã XANH50` | `KH001 đã dùng mã XANH50` |
| `use("KH002", "XANH50")` rồi `use("KH003", "XANH50")` (Bẫy 2) | `Mã XANH50 đã hết lượt` | `Mã XANH50 đã hết lượt` |
| `use("KH003", "TET2026")` (Mã không tồn tại) | `Mã không tồn tại: TET2026` | `Mã không tồn tại: TET2026` |
| 100.000 lượt `use` với 80.000 khách, mã 60.000 lượt (Bẫy 5) | Xong trong < 2s, `remaining == 0`, đúng 60.000 lượt áp dụng | Đạt (đúng 60.000 lượt, `remaining == 0`, nhanh hơn 2s) |

## 7. Độ phức tạp

Gọi $M$ là số lượng mã khuyến mãi trong hệ thống, $U$ là tổng số cặp `(khách, mã)` đã áp dụng thành công, và $L$ là độ dài chuỗi đầu vào (`customer`, `code`).

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `add_code` | $O(L)$ cho `normalize` + $O(1)$ trung bình thao tác `dict` | $O(1)$ cho mỗi mã mới (tổng `self._remaining`: $O(M)$) |
| `use` | $O(L)$ cho `normalize` + $O(1)$ trung bình thao tác `dict` và `set` | $O(1)$ cho mỗi lượt thành công (tổng `self._used`: $O(U)$) |
| `remaining` | $O(L)$ cho `normalize` + $O(1)$ trung bình thao tác `dict` | $O(1)$ |