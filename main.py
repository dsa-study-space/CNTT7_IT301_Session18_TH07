"""Chương trình menu dòng lệnh hợp nhất đơn flash sale Shopee. Chạy: python main.py"""
from flash_sale import make_servers, choose, allocate, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== SHOPEE - FLASH SALE 10:00 =====")
    print("1. Xem đơn của hai máy chủ")
    print("2. Chọn giải pháp hợp nhất")
    print("3. Xem danh sách đơn hợp nhất")
    print("4. Phân bổ hàng")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def show_orders(rows):
    """Có sẵn. In từng dòng "1. 10:00:01 | SP10001 | 2 sp"."""
    for k, (time, code, quantity) in enumerate(rows, 1):
        print("%d. %s | %s | %d sp" % (k, time, code, quantity))


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    server_a, server_b = make_servers()
    solution = "2"
    merge_fn = choose(solution)
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()
        try:
            if choice == "1":
                print("Máy chủ A:")
                show_orders(server_a)
                print("Máy chủ B:")
                show_orders(server_b)
            elif choice == "2":
                print("1. Nối rồi Merge sort")
                print("2. Trộn hai danh sách đã xếp")
                selected = input("Chọn giải pháp (1-2): ")
                merge_fn = choose(selected)
                solution = selected.strip()
                print(f"Đang dùng giải pháp {solution}")
            elif choice == "3":
                merged, comparisons = merge_fn(server_a, server_b)
                show_orders(merged)
                print(f"Giải pháp {solution}: {len(merged)} đơn, {comparisons} phép so sánh")
            elif choice == "4":
                stock_text = input("Nhập số hàng trong kho: ")
                merged, _ = merge_fn(server_a, server_b)
                delivered = allocate(merged, stock_text)
                for code, given in delivered:
                    print(f"{code} nhận {given} sp")
                print(f"Giao cho {len(delivered)} đơn")
            elif choice == "5":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms) | so sánh 1 | so sánh 2")
                for n, ms1, ms2, c1, c2 in benchmark():
                    print(f"{n} | {ms1:.1f} | {ms2:.1f} | {c1} | {c2}")
            elif choice == "6":
                print("Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as error:
            print("Lỗi:", error)


if __name__ == "__main__":
    main()
