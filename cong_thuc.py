"""Nghiệp vụ công thức giá khuyến mãi dạng hậu tố trên Haravan.

Công thức viết dạng hậu tố (toán tử đứng sau hai toán hạng, không cần ngoặc), các phần cách nhau bằng khoảng trắng:
số nguyên không âm, biến gia (giá gốc), toán tử + - * / (/ là chia lấy phần nguyên //).
Ví dụ "gia 90 * 100 /" là giảm 10%; "gia 20000 -" là giảm 20.000đ.
"""
import timeit

OPS = ("+", "-", "*", "/")
INVALID = "Biểu thức không hợp lệ"
DIV_ZERO = "Không chia được cho 0"


def to_tokens(text, price):
    """Có sẵn. Tách công thức thành list: số (int) hoặc toán tử (str); gia thay bằng price. Phần lạ hoặc công thức trống báo
    ValueError(INVALID)."""
    parts = text.split()
    if not parts:
        raise ValueError(INVALID)
    tokens = []
    for part in parts:
        if part == "gia":
            tokens.append(price)
        elif part.isdigit():
            tokens.append(int(part))
        elif part in OPS:
            tokens.append(part)
        else:
            raise ValueError(INVALID)
    return tokens


def apply(op, a, b):
    """Có sẵn. a op b; chia cho 0 báo ValueError(DIV_ZERO)."""
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if b == 0:
        raise ValueError(DIV_ZERO)
    return a // b


def eval_v1(text, price):
    """Giải pháp 1: lặp lại "tìm toán tử đầu tiên, tính với hai toán hạng đứng trước, ghép lại danh sách".

    Đúng và dễ hiểu nhưng mỗi lượt tính phải duyệt lại từ đầu rồi chép cả danh sách,
    nên công thức n toán tử tốn O(n^2) thời gian.
    """
    items = list(to_tokens(text, price))
    while True:
        # tìm toán tử đầu tiên trong danh sách
        i = 0
        while i < len(items) and not isinstance(items[i], str):
            i += 1
        if i == len(items):
            break                       # không còn toán tử
        if i < 2 or isinstance(items[i - 1], str) or isinstance(items[i - 2], str):
            raise ValueError(INVALID)   # thiếu toán hạng trước toán tử
        # tính rồi ghép lại danh sách: hai toán hạng và toán tử thay bằng một số
        items[i - 2:i + 1] = [apply(items[i], items[i - 2], items[i - 1])]
    if len(items) != 1 or isinstance(items[0], str):
        raise ValueError(INVALID)       # thừa toán hạng hoặc công thức chỉ có toán tử
    return items[0]


def eval_v2(text, price):
    """Giải pháp 2: duyệt một lượt bằng ngăn xếp (O(n)).

    Gặp số thì đẩy vào ngăn xếp; gặp toán tử thì lấy hai số trên đỉnh ra tính rồi
    đẩy kết quả trở lại. Cuối cùng ngăn xếp phải còn đúng một số. Vì mỗi phần chỉ
    được đẩy và lấy ra mỗi lần một lần nên nhanh hơn hẳn giải pháp 1.
    """
    stack = []
    for token in to_tokens(text, price):
        if isinstance(token, str):
            if len(stack) < 2:
                raise ValueError(INVALID)   # thiếu toán hạng cho toán tử
            b = stack.pop()
            a = stack.pop()
            stack.append(apply(token, a, b))
        else:
            stack.append(token)
    if len(stack) != 1 or isinstance(stack[0], str):
        raise ValueError(INVALID)           # thừa toán hạng
    return stack[0]


class Shop:
    """Có sẵn. Sản phẩm (mã, tên, giá gốc) và công thức đang áp dụng."""

    def __init__(self):
        self.products = [("SP01", "Áo thun", 250000), ("SP02", "Quần jean", 480000), ("SP03", "Mũ lưỡi trai", 120000)]
        self.formula = "gia"


def money(value):
    """Có sẵn. 225000 -> "225.000đ"."""
    return ("-" if value < 0 else "") + f"{abs(value):,}".replace(",", ".") + "đ"


def set_formula(shop, text):
    """Đổi công thức (bỏ khoảng trắng thừa): phải tính được (eval_v2) cho mọi sản phẩm và không ra giá âm, không thì báo lỗi của
    eval_v2 hoặc ValueError("Giá sau khuyến mãi của <mã> bị âm") (sản phẩm đầu tiên bị âm) và giữ công thức cũ. Trả về công thức."""
    formula = " ".join(text.split())          # bỏ khoảng trắng thừa
    for code, _, old_price in shop.products:
        try:
            new_price = eval_v2(formula, old_price)
        except ValueError:
            raise                              # giữ nguyên lỗi của eval_v2
        if new_price < 0:
            raise ValueError("Giá sau khuyến mãi của " + code + " bị âm")
    shop.formula = formula                     # mọi sản phẩm đều đạt mới ghi nhận
    return formula


def promo_prices(shop):
    """List (mã, tên, giá gốc, giá khuyến mãi) theo công thức hiện tại."""
    rows = []
    for code, name, old_price in shop.products:
        rows.append((code, name, old_price, eval_v2(shop.formula, old_price)))
    return rows


def benchmark(sizes):
    """Với từng n: công thức "gia" + n lần " 1 +"; đo (ms) eval_v1 và eval_v2 với giá 100. Trả về list bộ (n, ms 1, ms 2)."""
    rows = []
    for n in sizes:
        formula = "gia" + " 1 +" * n
        ms_v1 = timeit.timeit(lambda: eval_v1(formula, 100), number=1) * 1000
        ms_v2 = timeit.timeit(lambda: eval_v2(formula, 100), number=1) * 1000
        if ms_v2 == 0:
            ms_v2 = 0.0001                     # quá nhanh thì vẫn ghi một số dương
        rows.append((n, ms_v1, ms_v2))
    return rows
