"""Sổ lượt dùng mã khuyến mãi Xanh SM: mỗi mã có số lượt tối đa, mỗi khách chỉ dùng một mã một lần."""


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, chữ in hoa."""
    return text.strip().upper()


class PromoBook:
    def __init__(self):
        # dict ánh xạ mã đã chuẩn hóa -> số lượt còn lại; tra cứu và cập nhật O(1) trung bình
        self._remaining = {}
        # set lưu cặp tuple (khách đã chuẩn hóa, mã đã chuẩn hóa); kiểm tra trùng O(1) trung bình
        self._used = set()

    def add_code(self, code, max_uses):
        """Thêm mã với số lượt tối đa; trả dòng thông báo."""
        norm_code = normalize(code)
        if norm_code in self._remaining:
            return f"Mã đã tồn tại: {norm_code}"
        if max_uses < 1:
            return f"Số lượt không hợp lệ: {max_uses}"
        self._remaining[norm_code] = max_uses
        return f"Đã thêm mã {norm_code} ({max_uses} lượt)"

    def use(self, customer, code):
        """Khách dùng mã; trả dòng thông báo. Chỉ trừ lượt khi áp dụng thành công."""
        norm_customer = normalize(customer)
        norm_code = normalize(code)

        # 1. Kiểm tra mã có tồn tại không — O(1) trung bình
        if norm_code not in self._remaining:
            return f"Mã không tồn tại: {norm_code}"

        # 2. Kiểm tra khách đã dùng mã này chưa — O(1) trung bình
        pair = (norm_customer, norm_code)
        if pair in self._used:
            return f"{norm_customer} đã dùng mã {norm_code}"

        # 3. Kiểm tra mã còn lượt không — O(1) trung bình
        if self._remaining[norm_code] <= 0:
            return f"Mã {norm_code} đã hết lượt"

        # Áp dụng thành công: đồng thời trừ lượt và ghi nhận cặp (khách, mã)
        self._remaining[norm_code] -= 1
        self._used.add(pair)
        return f"Áp dụng {norm_code} cho {norm_customer} (còn {self._remaining[norm_code]} lượt)"

    def remaining(self, code):
        """Số lượt còn lại của mã; mã không có thì trả -1."""
        norm_code = normalize(code)
        return self._remaining.get(norm_code, -1)


if __name__ == "__main__":
    book = PromoBook()
    print(book.add_code("XANH50", 2))
    print(book.add_code("xanh50 ", 5))
    print(book.add_code("SANBAY", 0))
    print(book.use("KH001", "XANH50"))
    print(book.use("kh001", " xanh50"))
    print(book.use("KH002", "XANH50"))
    print(book.use("KH003", "XANH50"))
    print(book.use("KH003", "TET2026"))
    print("Còn lại:", book.remaining("XANH50"), book.remaining("TET2026"))