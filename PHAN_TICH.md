# Phân tích và thiết kế: hợp nhất đơn flash sale Shopee

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem đơn của hai máy chủ | Không có | In lần lượt `Máy chủ A:` và `Máy chủ B:` cùng các đơn dạng `STT. thời điểm \| mã đơn \| số lượng sp` | Không có |
| 2. Chọn giải pháp hợp nhất | Lựa chọn giải pháp (`str`: `"1"` hoặc `"2"`) | `Đang dùng giải pháp <g>` | `Lỗi: Giải pháp phải là 1 hoặc 2` |
| 3. Xem danh sách đơn hợp nhất | Không có | Danh sách đơn đã hợp nhất và dòng `Giải pháp <g>: <n> đơn, <c> phép so sánh` | Không làm thay đổi dữ liệu gốc; máy chủ rỗng vẫn trả list mới |
| 4. Phân bổ hàng | Số hàng trong kho (`str`) | Từng dòng `<mã đơn> nhận <k> sp` (với `k = min(số lượng, hàng còn lại)`) và `Giao cho <n> đơn` | `Lỗi: Số hàng phải là số nguyên từ 1 đến 100000`; hết hàng giữa một đơn thì đơn cuối nhận phần còn lại, các đơn sau dừng |
| 5. Đo so sánh hai giải pháp | Không có | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms) \| so sánh 1 \| so sánh 2` cho `n = 2000, 4000, 8000` | Không có |
| 6. Thoát | Lựa chọn menu `6` | `Tạm biệt!` và kết thúc chương trình | Nhập menu ngoài `1-6`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

1. Khởi tạo `server_a, server_b = make_servers()`, đặt mặc định `solution = "2"` và `merge_fn = choose("2")`.
2. Lặp vô hạn:
   - In menu chính (`show_menu()`).
   - Đọc `choice = input("Chọn chức năng (1-6): ").strip()`.
   - Trong khối `try ... except ValueError as error`:
     - `1`: in đơn máy chủ A và máy chủ B.
     - `2`: in menu phụ 2 giải pháp, gọi `choose(selected)` để cập nhật `merge_fn` và `solution`.
     - `3`: gọi `merged, comparisons = merge_fn(server_a, server_b)`, in danh sách và số phép so sánh.
     - `4`: đọc số hàng trong kho, hợp nhất bằng `merge_fn`, gọi `allocate(merged, stock_text)`, in từng đơn được giao và tổng số đơn giao.
     - `5`: gọi `benchmark()` và in bảng so sánh.
     - `6`: in `Tạm biệt!` và `break`.
     - Khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`.
   - Nếu có `ValueError`, in `Lỗi: <thông báo>` và quay lại menu.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

### Giải pháp 1 (`merge_v1`): Nối rồi Merge sort

- **Ý tưởng:** Nối `server_a` trước, `server_b` sau thành một list mới rồi chạy Merge sort đệ quy theo thời điểm.
- **Mã giả:**
  ```text
  function merge_v1(A, B):
      items = copy(A) + copy(B)
      return sort_rec(items)

  function sort_rec(arr):
      if len(arr) <= 1: return (arr, 0)
      mid = len(arr) // 2
      left, c_left = sort_rec(arr[:mid])
      right, c_right = sort_rec(arr[mid:])
      merged, c_merge = merge_v2(left, right)
      return (merged, c_left + c_right + c_merge)
  ```

### Giải pháp 2 (`merge_v2`): Trộn hai danh sách đã xếp (hai con trỏ)

- **Ý tưởng:** Vì `server_a` và `server_b` đều đã xếp tăng dần theo thời điểm, chỉ cần hai con trỏ `i`, `j` đi một lượt từ đầu đến cuối; tại mỗi bước chọn đơn có thời điểm nhỏ hơn hoặc bằng (ưu tiên `A` khi bằng).
- **Hình hợp nhất 8 đơn mẫu:**
  ```text
  A: [10:00:01 SP10001] [10:00:03 SP10004] [10:00:03 SP10005] [10:00:07 SP10008]
  B: [10:00:02 SP10002] [10:00:03 SP10003] [10:00:05 SP10006] [10:00:06 SP10007]

  Kết quả:
  1. 10:00:01 | SP10001 (A)
  2. 10:00:02 | SP10002 (B)
  3. 10:00:03 | SP10004 (A)
  4. 10:00:03 | SP10005 (A)
  5. 10:00:03 | SP10003 (B)
  6. 10:00:05 | SP10006 (B)
  7. 10:00:06 | SP10007 (B)
  8. 10:00:07 | SP10008 (A)
  ```
- **Mã giả:**
  ```text
  function merge_v2(A, B):
      result = []; i = 0; j = 0; comparisons = 0
      while i < len(A) and j < len(B):
          comparisons += 1
          if A[i].time <= B[j].time:
              result.append(A[i]); i += 1
          else:
              result.append(B[j]); j += 1
      result.extend(A[i:])
      result.extend(B[j:])
      return (result, comparisons)
  ```

## 4. Số phép so sánh; tính ổn định của giải pháp 1

- **Trên 8 đơn mẫu:**
  - `merge_v1`: **15** phép so sánh.
  - `merge_v2`: **7** phép so sánh.
- **Theo `n` (với tổng `n` đơn):**
  - `merge_v1`: $O(n \log n)$ (mỗi tầng chia đôi trộn mất tối đa ~`n` phép so sánh, có $\log_2 n$ tầng).
  - `merge_v2`: $O(n)$ (tối đa `n - 1` phép so sánh, vì mỗi lần so sánh thêm ít nhất 1 phần tử vào kết quả).
- **Vì sao giải pháp 1 giữ quy định "cùng thời điểm thì máy chủ A trước":**
  - Nối `server_a` trước `server_b` đảm bảo mọi đơn của `A` có chỉ số nhỏ hơn mọi đơn của `B`.
  - Khi trộn trong Merge sort dùng phép so sánh `<=` (`left[i][0] <= right[j][0]`), phần tử bên trái luôn được ưu tiên khi bằng nhau → Merge sort **ổn định**, giữ nguyên thứ tự tương đối ban đầu nên đơn của `A` luôn đứng trước đơn của `B` khi cùng thời điểm.

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 (`merge_v1`) | Giải pháp 2 (`merge_v2`) |
|---|---|---|
| Tốc độ | Chậm hơn: $O(n \log n)$ | Nhanh hơn rõ rệt: $O(n)$ |
| Bộ nhớ | Tốn thêm bộ nhớ đệ quy và cắt mảng con `arr[:mid]`, `arr[mid:]` | Chỉ tạo 1 list kết quả `result` độ dài `n` |
| Độ dễ đọc | Khá phức tạp hơn do đệ quy chia để trị | Rất đơn giản, dễ hiểu với hai con trỏ |
| Dễ bảo trì | Cần đảm bảo tính ổn định (`<=`) khi sửa hàm trộn | Ngắn gọn, ít chỗ dễ phát sinh lỗi |
| Phù hợp bối cảnh | Không tận dụng được việc hai máy chủ đã xếp sẵn | Phù hợp hoàn toàn vì từng máy chủ đã ghi đơn theo thứ tự thời gian |

Phiên bản Python, máy đo: `Python 3.11.9` (Windows).

| n | giải pháp 1 (ms) | giải pháp 2 (ms) | so sánh 1 | so sánh 2 |
|---|---|---|---|---|
| 2000 | 5.9 | 0.6 | 11795 | 1931 |
| 4000 | 5.5 | 0.5 | 25699 | 3971 |
| 8000 | 12.2 | 0.9 | 55451 | 7995 |

## 6. Lựa chọn

- **Chọn Giải pháp 2 (`merge_v2`)** làm mặc định vì:
  - Ít phép so sánh hơn khoảng 6–7 lần ở `n = 8000` (`7995` so với `55451`).
  - Nhanh hơn hơn 10 lần ở `n = 8000` (`0.9 ms` so với `12.2 ms`), đáp ứng tốt 200.000 đơn trong 2 giây.
  - Code ngắn, dễ đọc, ít tốn bộ nhớ trung gian.
- **Khi nào giải pháp 1 vẫn cần:** Khi dữ liệu từ máy chủ gửi về **chưa được sắp xếp** theo thời điểm (ví dụ mất thứ tự do độ trễ mạng hoặc ghi song song nhiều luồng), khi đó `merge_v2` sẽ cho kết quả sai còn `merge_v1` vẫn sắp xếp đúng.
