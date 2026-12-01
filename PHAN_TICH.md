# Phân tích và thiết kế — Viettel Tower Access Log CLI

## Input / Output

| Chức năng | Input | Output và trường hợp thường | Bẫy / cách xử lý |
|---|---|---|---|
| 1. Xem lượt gần nhất | Số nguyên dương `k` | In tối đa `k` lượt, mới nhất trước theo mẫu `<i>. <HH:MM> | <mã thẻ>`; nếu `k > n`, in cả nhật ký | `k` không phải số nguyên dương: `Lỗi: Số lượt phải là số nguyên dương` |
| 2. Ghi lượt mới | Mã thẻ, giờ `HH:MM` | Chuẩn hóa mã thẻ thành chữ hoa, thêm lượt ở cuối; giờ bằng giờ cuối vẫn hợp lệ | Mã sai: `Lỗi: Mã thẻ phải gồm VT và 4 chữ số`. Giờ không đúng mẫu hoặc ngoài ngày: `Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59`. Giờ sớm hơn lượt cuối: `Lỗi: Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)`. Lỗi không làm thay đổi nhật ký |
| 3.1. Đếm lượt thẻ | Mã thẻ, không phân biệt hoa thường | In `Thẻ <MÃ> quẹt <số lượt> lượt.` | Mã thẻ sai dùng thông báo mã thẻ nêu trên |
| 3.2. Giờ đông nhất | Không cần thêm dữ liệu | In khung giờ và số lượt; nếu hòa chọn giờ sớm nhất | Mảng đếm 24 ô cố định; nhật ký rỗng cho kết quả giờ `00` với 0 lượt |
| 4. Đo hiệu năng | Không cần input; tạo nhật ký 20.000, 40.000, 80.000 lượt | In thời gian mỗi lần gọi theo ms và tỉ lệ so với cỡ ngay trước | Không phụ thuộc dữ liệu người dùng; mỗi số đo là trung vị của 5 lần chạy `timeit` để giảm nhiễu |
| 5. Thoát | Lựa chọn `5` | In `Đã lưu nhật ký. Tạm biệt!` rồi kết thúc | Lựa chọn menu chính khác `1`–`5`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`. Lựa chọn menu phụ khác `1`–`2`: `Lựa chọn không hợp lệ.` |

## Luồng chương trình

1. Khởi tạo nhật ký mới bằng `make_logs()`.
2. Hiển thị menu chính và đọc lựa chọn. Mỗi chức năng xử lý lỗi đầu vào tại giao diện; chương trình quay lại menu thay vì dừng.
3. Chức năng xem lấy lát cuối của nhật ký rồi đảo thứ tự để in.
4. Chức năng ghi kiểm tra mã, giờ và thứ tự thời gian trước khi thêm phần tử.
5. Tra cứu thẻ duyệt nhật ký để đếm; tra cứu giờ duyệt nhật ký và tăng một trong 24 bộ đếm.
6. Benchmark tạo nhật ký cho từng `n`, dùng `timeit` đo riêng hai thao tác, rồi in thời gian và tỉ lệ.
7. Lựa chọn 5 in lời chào tạm biệt và kết thúc vòng lặp.

## Độ phức tạp

Với `n` lượt hiện có và yêu cầu xem `k` lượt (thực tế lấy `min(k, n)`):

| Thao tác | Thời gian | Bộ nhớ phụ | Lý do |
|---|---:|---:|---|
| Xem `k` lượt gần nhất | `O(k)` | `O(k)` | Sao chép tối đa `k` bản ghi để trả kết quả theo thứ tự đảo |
| Ghi lượt mới | `O(1)` khấu hao | `O(1)` | Kiểm tra vài trường và append vào cuối list (bỏ qua phần tăng dung lượng nội bộ của list) |
| Đếm theo thẻ | `O(n)` | `O(1)` | Duyệt và cộng biến đếm |
| Tìm giờ đông nhất | `O(n + 24) = O(n)` | `O(24) = O(1)` | Duyệt nhật ký; bộ đếm luôn chỉ có 24 ô, không tăng theo số lượt |

## Đo hiệu năng

Máy đo: **Python 3.14.5**. Mỗi ô thời gian là trung vị của 5 phép đo, mỗi phép đo gọi thao tác đúng một lần. Số cụ thể thay đổi theo CPU, tải nền và phiên bản Python.

| n | Đếm lượt một thẻ (ms) | Tỉ lệ | Giờ đông nhất (ms) | Tỉ lệ |
|---:|---:|---:|---:|---:|
| 20.000 | 1.00 | — | 1.09 | — |
| 40.000 | 1.85 | x1.9 | 1.92 | x1.8 |
| 80.000 | 3.61 | x1.9 | 4.12 | x2.1 |

Khi `n` tăng gấp đôi, hai thao tác tuyến tính dự kiến mất xấp xỉ gấp đôi thời gian, phù hợp với `O(n)`. Sai khác đến từ chi phí cố định, lập lịch CPU, bộ nhớ đệm và nhiễu đo, nhất là khi thời gian thao tác ngắn. Không kết luận độ phức tạp từ một lần chạy vì một phép đo có thể bị nhiễu; benchmark lặp nhiều lần, dùng trung vị và so sánh nhiều cỡ dữ liệu giúp nhận ra xu hướng ổn định hơn. Đây vẫn là đo thực nghiệm trên một máy, không thay thế phân tích Big-O.
