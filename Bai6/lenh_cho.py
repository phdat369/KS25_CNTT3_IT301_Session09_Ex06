"""Nghiệp vụ lệnh chuyển tiền chờ xử lý tại Agribank.

Lệnh là tuple (mã lệnh, số tài khoản nhận, số tiền). Lệnh được xử lý theo thứ tự nhập: lấy ở head, nhập ở tail.
Danh sách lệnh là danh sách liên kết đơn có head, tail, size. Không dùng list Python để lưu danh sách lệnh.
"""
import sys
import timeit


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class OrderLine:
    """Danh sách liên kết đơn có head, tail, size; issued là số lệnh đã cấp mã."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0
        self.issued = 0

    def add_last(self, value):
        """Thêm value sau tail, tăng size."""
        node = Node(value)
        if self.head is None:
            self.head = node
            self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1

    def remove_first(self):
        """Lấy và trả về giá trị ở head, giảm size; rỗng báo IndexError("danh sách rỗng, không có phần tử để lấy")."""
        if self.head is None:
            raise IndexError("danh sách rỗng, không có phần tử để lấy")
        value = self.head.value
        self.head = self.head.next
        self.size -= 1
        if self.head is None:
            self.tail = None
        return value


def money(value):
    """Có sẵn. 2500000 -> "2.500.000đ"."""
    return f"{value:,}".replace(",", ".") + "đ"


def submit(line, account_text, amount_text):
    """Nhập lệnh: tài khoản đủ 13 chữ số, số tiền là số nguyên 10.000 đến 500.000.000. Mã lệnh "LC" + số lệnh đã cấp (4 chữ số).
    Lỗi: "Số tài khoản phải gồm 13 chữ số", "Số tiền phải là số nguyên từ 10.000 đến 500.000.000". Trả về lệnh vừa nhập."""
    if (
        not isinstance(account_text, str)
        or len(account_text) != 13
        or not account_text.isdigit()
    ):
        raise ValueError("Số tài khoản phải gồm 13 chữ số")
    if not isinstance(amount_text, str) or not amount_text.isdigit():
        raise ValueError(
            "Số tiền phải là số nguyên từ 10.000 đến 500.000.000"
        )
    amount = int(amount_text)
    if amount < 10000 or amount > 500000000:
        raise ValueError(
            "Số tiền phải là số nguyên từ 10.000 đến 500.000.000"
        )
    line.issued += 1
    order_code = "LC" + str(line.issued).zfill(4)
    order = (order_code, account_text, amount)
    line.add_last(order)
    return order


def make_line():
    """Có sẵn. Danh sách mẫu 4 lệnh."""
    line = OrderLine()
    for account, amount in [("1500201234567", "2500000"), ("3100205551234", "15000000"),
                            ("1500209876543", "750000"), ("5400201112223", "120000000")]:
        submit(line, account, amount)
    return line


def pending_total(line):
    """Tổng số tiền các lệnh đang chờ, duyệt từ head."""
    total = 0
    current = line.head
    while current is not None:
        total += current.value[2]
        current = current.next
    return total


def process(line, k_text):
    """Xử lý tối đa k lệnh (k nguyên dương) theo thứ tự, trả về list lệnh đã xử lý.
    Lỗi: "Số lệnh phải là số nguyên dương"; không còn lệnh: "Không có lệnh chờ xử lý"."""
    if (
        not isinstance(k_text, str)
        or not k_text.isdigit()
        or int(k_text) <= 0
    ):
        raise ValueError("Số lệnh phải là số nguyên dương")
    if line.size == 0:
        raise ValueError("Không có lệnh chờ xử lý")
    k = int(k_text)
    processed = []
    count = 0
    while count < k and line.size > 0:
        processed.append(line.remove_first())
        count += 1
    return processed


def bench_drain(sizes, number=1):
    """Với từng n: dựng sẵn list và OrderLine n phần tử (không tính giờ), đo (ms) lấy hết từ đầu bằng pop(0) và bằng remove_first.
    Trả về list bộ (n, ms list, ms danh sách liên kết)."""
    results = []
    for n in sizes:
        list_data = [i for i in range(n)]
        linked_line = OrderLine()
        for i in range(n):
            linked_line.add_last(i)
        list_time = timeit.timeit(
            lambda: drain_list(list_data.copy()),
            number=number
        )
        linked_time = timeit.timeit(
            lambda: drain_linked(make_linked_copy(n)),
            number=number
        )
        list_ms = list_time * 1000 / number
        linked_ms = linked_time * 1000 / number
        results.append((n, list_ms, linked_ms))
    return results


def drain_list(data):
    """Lấy hết phần tử đầu của list."""
    while data:
        data.pop(0)


def make_linked_copy(n):
    """Tạo danh sách liên kết gồm n phần tử để đo thời gian."""
    line = OrderLine()
    for i in range(n):
        line.add_last(i)
    return line


def drain_linked(line):
    """Lấy hết phần tử đầu của danh sách liên kết."""
    while line.size > 0:
        line.remove_first()

def memory_per_item():
    """Byte cho mỗi phần tử: list = (getsizeof([0] * 1000) - getsizeof([])) / 1000; node = getsizeof(Node(0)) + getsizeof(Node(0).__dict__).
    Không tính bộ nhớ của chính giá trị. Trả về (byte mỗi ô list, byte mỗi node)."""
    list_bytes = (
        sys.getsizeof([0] * 1000) - sys.getsizeof([])
    ) / 1000
    node = Node(0)
    node_bytes = (
        sys.getsizeof(node) + sys.getsizeof(node.__dict__)
    )
    return list_bytes, node_bytes