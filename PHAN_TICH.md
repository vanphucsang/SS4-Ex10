# Phân tích và thiết kế: định dạng số tiền trên biên lai

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `format_money` | `amount`: `int` (có thể âm) | `str` có dấu chấm mỗi ba chữ số từ phải sang, ví dụ `1234567` ra `"1.234.567"` | Bẫy 1: `0`, `7`, `950` ra `"0"`, `"7"`, `"950"`. Bẫy 2: `1005` ra `"1.005"`, `1000005` ra `"1.000.005"`. Bẫy 3: `-1500000` ra `"-1.500.000"`, `-999` ra `"-999"`. Bẫy 4: `2500000000` ra `"2.500.000.000"` |
| `receipt_line` | `name`: `str`, `amount`: `int` | `str` dạng `Chuyển tiền cho <tên>: <số tiền>đ`, tên đã gọn khoảng trắng | Bẫy 5: tên chỉ có dấu cách (hoặc rỗng) ra `Chuyển tiền cho Không rõ người nhận: <số tiền>đ` |

## 2. Ba câu hỏi kiểm tra cho format_money

1. Trường hợp cơ sở: `amount // 1000 == 0` (số dưới 1.000), trả `str(amount)`.
2. Phần ghép: `format_money(amount // 1000) + "." + ba chữ số cuối`, ba chữ số cuối là `str(amount % 1000)` bù số 0 bên trái cho đủ ba chữ số.
3. Tiến về cơ sở: mỗi lần gọi `amount` bị chia cho 1000 nên nhỏ đi và sẽ chạm số dưới 1.000. Số âm được đổi thành số dương trước khi đệ quy nên không bị lặp vô hạn.

## 3. Chạy tay format_money(1005000)

| Lời gọi | amount | Phần đầu | Ba chữ số cuối | Trả về |
|---|---|---|---|---|
| 1 | 1005000 | 1005 | 000 | `"1.005" + "." + "000"` = `"1.005.000"` |
| 2 | 1005 | 1 | 005 | `"1" + "." + "005"` = `"1.005"` |
| 3 | 1 | 0 (cơ sở) | không có | `"1"` |

Quay lên: lời gọi 3 trả `"1"`, lời gọi 2 trả `"1.005"`, lời gọi 1 trả `"1.005.000"`.

Bước làm cách viết nhanh ra 1.5.0: dùng `str(amount % 1000)` mà không bù số 0. Ở lời gọi 1, `1005000 % 1000 = 0` nên ra `"0"` thay vì `"000"`. Ở lời gọi 2, `1005 % 1000 = 5` nên ra `"5"` thay vì `"005"`. Ghép lại: `"1" + "." + "5" + "." + "0"` = `"1.5.0"`. Số nguyên mất các chữ số 0 ở đầu nhóm, nên phải bù lại bằng `.zfill(3)`.

## 4. Xử lý số âm ở đâu

Xử lý trước khi đệ quy: nếu `amount < 0` thì trả `"-" + format_money(-amount)`.

- Nếu xử lý trong phần ghép, mỗi lời gọi sẽ tự gắn dấu "-" nên dấu "-" chen vào giữa các nhóm.
- Nếu xử lý trong cơ sở, phép chia và lấy dư của số âm trong Python (`//` làm tròn xuống, `%` ra số dương) cho kết quả sai, ví dụ `-1500000 // 1000 = -1500` nhưng `-1 // 1000 = -1` nên không bao giờ chạm cơ sở `== 0`.
- Xử lý trước: dấu "-" chỉ gắn một lần ở ngoài cùng, phần còn lại là số dương như bình thường, và `-999` ra `"-999"` đúng yêu cầu.

## 5. Số lời gọi với số có d chữ số

Mỗi lời gọi bỏ ba chữ số, nên số có d chữ số cần ceil(d / 3) lời gọi (số âm thêm 1 lời gọi để xử lý dấu). Ví dụ `2500000000` có 10 chữ số cần 4 lời gọi.

Không cần lo `RecursionError`: giới hạn mặc định của Python là 1000 lời gọi, phải có khoảng 3000 chữ số mới chạm tới, trong khi số tiền chỉ có vài chục chữ số. Đã thử `format_money(10**300)` vẫn chạy tốt.

## 6. Độ phức tạp

- Theo d: O(d) lời gọi, mỗi lời gọi làm việc cỡ hằng số. Bộ nhớ ngăn xếp O(d).
- Theo giá trị n: d = log10(n) + 1 nên thời gian là O(log n).
- Hai cách ghi đều đúng vì d và log n tỉ lệ với nhau (d chính là số chữ số, bằng log10(n) + 1).
- Chi tiết nhỏ: mỗi bước nối chuỗi sao chép chuỗi đang có nên chặt chẽ hơn là O(d²) ký tự, nhưng d rất nhỏ (tối đa vài chục) nên không đáng kể.

### Cách str(amount) rồi chèn dấu chấm từ phải sang

Cách này không cần đệ quy (dùng vòng lặp hoặc cắt chuỗi).

- Ưu điểm: không có giới hạn đệ quy và không tốn thêm ngăn xếp lời gọi, ít lời gọi hàm hơn.
- Nhược điểm: phải tự tính vị trí chèn dấu chấm (chữ số đầu có thể là 1, 2 hoặc 3 chữ số), dễ sai ở số dài 3, 6, 9 chữ số, và phải tách riêng dấu "-" của số âm. Cách chia cho 1000 thì ý tưởng đúng với từng nhóm và giống cách người đọc số tiền.

## 7. Bộ dữ liệu thử

| Đầu vào | Bẫy | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---|---|---|---|
| `format_money(0)` | 1 | `"0"` | `"0"` |
| `format_money(950)` | 1 | `"950"` | `"950"` |
| `format_money(1005)` | 2 | `"1.005"` | `"1.005"` |
| `format_money(1000005)` | 2 | `"1.000.005"` | `"1.000.005"` |
| `format_money(-1500000)` | 3 | `"-1.500.000"` | `"-1.500.000"` |
| `format_money(-999)` | 3 | `"-999"` | `"-999"` |
| `format_money(2500000000)` | 4 | `"2.500.000.000"` | `"2.500.000.000"` |
| `receipt_line("   ", 20000)` | 5 | `Chuyển tiền cho Không rõ người nhận: 20.000đ` | `Chuyển tiền cho Không rõ người nhận: 20.000đ` |
| `receipt_line("  Nguyễn   Văn An ", 1005000)` | tên thừa dấu cách | `Chuyển tiền cho Nguyễn Văn An: 1.005.000đ` | `Chuyển tiền cho Nguyễn Văn An: 1.005.000đ` |
