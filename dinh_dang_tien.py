"""Định dạng số tiền hiển thị trên biên lai chuyển tiền ví MoMo."""


def format_money(amount):
    """Chuỗi số tiền nguyên amount có dấu chấm ngăn cách hàng nghìn, ví dụ 1234567 thành "1.234.567"; số âm có dấu "-" ở đầu."""
    if amount < 0:
        # Số âm: đặt dấu "-" rồi định dạng số dương, để dấu chấm không chen giữa "-" và chữ số
        return "-" + format_money(-amount)
    match amount // 1000:
        case 0:
            # Cơ sở: số dưới 1.000 giữ nguyên
            return str(amount)
        case _:
            # Phần ghép: phần đầu đã định dạng + "." + ba chữ số cuối (bù số 0 cho đủ ba chữ số)
            last_three = str(amount % 1000).zfill(3)
            return format_money(amount // 1000) + "." + last_three


def receipt_line(name, amount):
    """Dòng biên lai: tên người nhận đã bỏ khoảng trắng thừa và số tiền kèm "đ"; tên trống ghi "Không rõ người nhận"."""
    clean_name = " ".join(name.split())
    match clean_name:
        case "":
            clean_name = "Không rõ người nhận"
    return f"Chuyển tiền cho {clean_name}: {format_money(amount)}đ"


if __name__ == "__main__":
    for amount in (0, 950, 1000, 1005, 45000, 1234567, 1000005, 2500000000):
        print(format_money(amount))
    print(format_money(-1500000))
    print(receipt_line("  Nguyễn   Văn An ", 1005000))
    print(receipt_line("   ", 20000))
