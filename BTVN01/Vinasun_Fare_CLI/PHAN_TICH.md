# Phân tích và thiết kế: Vinasun Fare CLI

## 1. Input / Output của các chức năng

| Chức năng | Input | Output khi hợp lệ | Trường hợp dữ liệu sai |
|---|---|---|---|
| 1. Xem bảng cước | Không có; dùng loại xe đang chọn | In đơn giá của 4 bậc cho xe hiện tại | Không có dữ liệu cần nhập để kiểm tra |
| 2. Chọn loại xe | `4` hoặc `7` | Đổi loại xe và in `Đang tính cho xe 4 chỗ` hoặc `Đang tính cho xe 7 chỗ` | Giá trị khác `4`, `7`: `Lỗi: Loại xe phải là 4 hoặc 7`; giữ nguyên loại xe đang chọn |
| 3. Tính một chuyến | Một quãng đường, ví dụ `12.5` | In quãng đường, bậc và cước; `12.5 km | bậc 3 | 188.200đ` với xe 4 chỗ | `0`, `1000`, `12.55`, `1,5`, `5.`, chữ...: in lỗi quãng đường, không tính cước |
| 4. Tính nhiều chuyến | Các quãng đường ngăn cách bởi `;`, ví dụ `12.5; 0.8; 31` | In từng chuyến và tổng tiền | Bỏ các phần rỗng. Nếu không còn chuyến: `Lỗi: Chưa nhập chuyến nào`. Nếu chuyến thứ *k* sai: `Lỗi: Chuyến thứ k: ...`; không in kết quả chuyến nào và không in tổng |
| 5. Thoát | Chọn `5` | In `Tạm biệt!` và kết thúc chương trình | Lựa chọn ngoài `1` đến `5`: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi hiện lại menu |

`parse_km()` nhận số nguyên hoặc số có đúng một chữ số thập phân. Hàm đổi trực tiếp sang số nguyên phần mười: `12.5` thành `125`, `10` thành `100`. Giá trị hợp lệ nằm trong `1..9999` (tương ứng 0.1..999.9 km). Không dùng số thực nên tránh sai số biểu diễn khi chia quãng đường vào các bậc.

## 2. Luồng chương trình và menu phụ

1. Khởi tạo loại xe đang chọn là `4`.
2. In menu chính và nhận lựa chọn.
3. Nếu chọn `1`, in bảng đơn giá của loại xe hiện tại.
4. Nếu chọn `2`, hiện menu phụ gồm xe `4` chỗ và `7` chỗ. Kiểm tra lựa chọn; hợp lệ thì cập nhật xe, không hợp lệ thì báo lỗi và giữ xe cũ.
5. Nếu chọn `3`, đọc quãng đường, kiểm tra bằng `parse_km()`, tìm bậc bằng `tier_of()`, tính tiền bằng `fare()` rồi mới in kết quả.
6. Nếu chọn `4`, đọc chuỗi chuyến và gọi `many_trips()`. Hàm kiểm tra toàn bộ chuyến trước khi trả danh sách. Chỉ khi không có lỗi mới in các chuyến và tổng tiền.
7. Nếu chọn `5`, in lời chào và kết thúc. Lựa chọn khác thì báo không hợp lệ, sau đó quay lại menu.

Các hàm nghiệp vụ trong `cuoc_taxi.py` chỉ nhận tham số và trả kết quả hoặc phát sinh `ValueError`; không gọi `input()` hay `print()`. Việc nhập và hiển thị được xử lý ở `main.py`.

## 3. Chọn `bisect_left` hay `bisect_right`

`LIMITS = [10, 100, 300]` là các ngưỡng theo đơn vị 0.1 km, lần lượt tương ứng 1, 10, 30 km. Vì ngưỡng thuộc bậc dưới (ví dụ đúng 10 km vẫn là bậc 2), chọn **`bisect_left`**. Hàm trả vị trí chèn ở bên trái phần tử bằng giá trị tìm kiếm; nhờ vậy giá trị đúng ngưỡng không bị đẩy sang bậc kế tiếp.

| Quãng đường | Giá trị lưu | `bisect_left` | Bậc với `bisect_left` | `bisect_right` | Bậc với `bisect_right` |
|---:|---:|---:|---:|---:|---:|
| 1.0 km | 10 | 0 | 1 | 1 | 2 |
| 1.1 km | 11 | 1 | 2 | 1 | 2 |
| 10.0 km | 100 | 1 | 2 | 2 | 3 |
| 10.1 km | 101 | 2 | 3 | 2 | 3 |
| 30.0 km | 300 | 2 | 3 | 3 | 4 |
| 30.1 km | 301 | 3 | 4 | 3 | 4 |

Như vậy `bisect_right` sai tại cả ba giá trị đúng ngưỡng 1.0, 10.0 và 30.0 km. `tier_of()` dùng `bisect_left(LIMITS, tenths)` và trả chỉ số bậc từ 0 đến 3; khi in cho người dùng thì cộng thêm 1.

## 4. Cước lũy tiến và chạy tay chuyến 12.5 km

Với `tenths = 125` (12.5 km), lần lượt lấy phần quãng đường thuộc mỗi bậc rồi nhân với đơn giá bậc đó:

| Bậc | Phần quãng đường | Đơn giá xe 4 chỗ | Thành tiền |
|---:|---:|---:|---:|
| 1 | 1.0 km | 12.000đ/km | 12.000đ |
| 2 | 9.0 km | 15.800đ/km | 142.200đ |
| 3 | 2.5 km | 13.600đ/km | 34.000đ |
| 4 | 0 km | 11.000đ/km | 0đ |
| **Tổng** | **12.5 km** | | **188.200đ** |

Công thức cho từng bậc là `số phần mười km trong bậc * đơn giá / 10`. Trong code, `distance` là số phần mười km nên tiền được tính bằng `distance * rate // 10`. Chuyến 12.5 km có tổng `12.000 + 142.200 + 34.000 = 188.200đ`.

Không lấy toàn bộ 12.5 km nhân đơn giá của bậc cuối, vì đây là tính lũy tiến. Lưu quãng đường dưới dạng số nguyên phần mười giúp so sánh ngưỡng chính xác và không gặp sai số số thực; ví dụ 10.0 km được lưu là `100`, bằng đúng ngưỡng thứ hai.

## 5. Thêm bậc mới và độ phức tạp

Khi thêm một bậc, cập nhật:

- Thêm ngưỡng mới vào `LIMITS` đúng thứ tự tăng dần.
- Thêm một đơn giá tương ứng vào danh sách của **mỗi loại xe** trong `RATES`.

Các hàm tra bậc, tính cước và in bảng cước đều dựa trên các danh sách này nên không phải viết thêm một nhánh `if ... elif` cho bậc mới. Số đơn giá của mỗi xe luôn bằng số ngưỡng cộng một.

Với `m` ngưỡng, `bisect_left` tra bậc trong **O(log m)** thời gian. Tính cước duyệt các bậc nên là **O(m)**. Với `n` chuyến, xử lý danh sách là **O(n * m)**; trong bài này số bậc cố định (4), nên thời gian thực tế tăng tuyến tính theo số chuyến, tức **O(n)**. `tier_of()` không tự duyệt list và không dùng `if`, `for` hoặc `while`.
