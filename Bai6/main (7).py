"""Chương trình menu dòng lệnh lệnh chuyển tiền chờ Agribank. Chạy: python main.py"""
from lenh_cho import make_line, money, submit, pending_total, process, bench_drain, memory_per_item

SIZES = (10000, 20000, 40000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== AGRIBANK - LỆNH CHUYỂN TIỀN CHỜ XỬ LÝ =====")
    print("1. Xem lệnh chờ")
    print("2. Nhập lệnh")
    print("3. Xử lý lệnh")
    print("4. Đo so sánh với list")
    print("5. Thoát")

def show_pending(line):
    """Hiển thị các lệnh đang chờ và tổng số tiền."""
    current = line.head
    while current is not None:
        code, account, amount = current.value
        print(code, "|", account, "|", money(amount))
        current = current.next
    print(
        "Tổng:",
        line.size,
        "lệnh,",
        money(pending_total(line))
    )


def show_benchmark():
    """Đo thời gian và bộ nhớ của list với danh sách liên kết."""
    print("n | pop(0) (ms) | remove_first (ms)")
    results = bench_drain(SIZES)
    for n, list_ms, linked_ms in results:
        print(f"{n} | {list_ms:.1f} | {linked_ms:.1f}")
    list_bytes, node_bytes = memory_per_item()
    print(
        f"Bộ nhớ mỗi phần tử: list {list_bytes:g} byte, "
        f"node {node_bytes:g} byte"
    )

def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    line = make_line()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        try:
            if choice == "1":
                show_pending(line)
            elif choice == "2":
                account_text = input("Tài khoản nhận: ").strip()
                amount_text = input("Số tiền: ").strip()
                order = submit(line, account_text, amount_text)
                code, account, amount = order
                print(
                    f"Đã nhập {code}: {money(amount)}. "
                    f"Còn {line.size} lệnh chờ."
                )
            elif choice == "3":
                k_text = input("Số lệnh cần xử lý: ").strip()
                processed = process(line, k_text)
                for order in processed:
                    code, account, amount = order
                    print(
                        f"Đã xử lý {code} | {account} | {money(amount)}"
                    )
                print(f"Đã xử lý {len(processed)} lệnh.")
                print(f"Còn {line.size} lệnh chờ.")
            elif choice == "4":
                show_benchmark()
            elif choice == "5":
                print("Đã thoát chương trình.")
                break
            else:
                print("Lỗi: Lựa chọn không hợp lệ")
        except (ValueError, IndexError) as error:
            print("Lỗi:", error)


if __name__ == "__main__":
    main()
