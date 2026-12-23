"""Hợp nhất đơn flash sale từ hai máy chủ của Shopee: hai giải pháp cùng kết quả, đổi giải pháp, đo so sánh."""
import random
import timeit


def make_servers():
    """Có sẵn. Dữ liệu mẫu: hai máy chủ, mỗi máy chủ là list (thời điểm, mã đơn, số lượng) đã xếp theo thời điểm."""
    server_a = [("10:00:01", "SP10001", 2), ("10:00:03", "SP10004", 1), ("10:00:03", "SP10005", 3), ("10:00:07", "SP10008", 1)]
    server_b = [("10:00:02", "SP10002", 1), ("10:00:03", "SP10003", 2), ("10:00:05", "SP10006", 2), ("10:00:06", "SP10007", 1)]
    return server_a, server_b


def merge_v1(server_a, server_b):
    """Giải pháp 1: nối hai máy chủ (A trước) rồi Merge sort tự viết theo thời điểm; trả (list MỚI, số phép so sánh).

    Cùng thời điểm thì đơn của máy chủ A trước; không sửa hai máy chủ.
    """
    items = list(server_a) + list(server_b)

    def sort_rec(arr):
        if len(arr) <= 1:
            return arr, 0
        mid = len(arr) // 2
        left, c_left = sort_rec(arr[:mid])
        right, c_right = sort_rec(arr[mid:])
        merged, c_merge = merge_v2(left, right)
        return merged, c_left + c_right + c_merge

    return sort_rec(items)


def merge_v2(server_a, server_b):
    """Giải pháp 2: cùng kết quả với merge_v1 nhưng chỉ đi qua hai máy chủ một lần (không xếp lại); trả (list MỚI, số phép so sánh)."""
    result = []
    i = 0
    j = 0
    comparisons = 0
    len_a = len(server_a)
    len_b = len(server_b)
    while i < len_a and j < len_b:
        comparisons += 1
        if server_a[i][0] <= server_b[j][0]:
            result.append(server_a[i])
            i += 1
        else:
            result.append(server_b[j])
            j += 1
    if i < len_a:
        result.extend(server_a[i:])
    if j < len_b:
        result.extend(server_b[j:])
    return result, comparisons


def choose(which):
    """Trả hàm hợp nhất của giải pháp which ("1" hoặc "2")."""
    w = which.strip()
    if w == "1":
        return merge_v1
    if w == "2":
        return merge_v2
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def allocate(merged, stock_text):
    """Phân bổ stock sản phẩm theo thứ tự đơn: mỗi đơn nhận min(số lượng, hàng còn lại); trả list (mã đơn, số nhận) của các đơn được giao."""
    s = stock_text.strip()
    if not s.isdigit() or not 1 <= int(s) <= 100000:
        raise ValueError("Số hàng phải là số nguyên từ 1 đến 100000")
    remaining = int(s)
    result = []
    for _, code, quantity in merged:
        if remaining <= 0:
            break
        given = quantity if quantity < remaining else remaining
        result.append((code, given))
        remaining -= given
    return result


def benchmark(sizes=(2000, 4000, 8000)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2, so sánh giải pháp 1, so sánh giải pháp 2); hai máy chủ n/2 đơn, hạt giống 18."""
    rows = []
    for n in sizes:
        rng = random.Random(18)
        half = n // 2
        server_a = make_fake_server(rng, half, "A")
        server_b = make_fake_server(rng, half, "B")
        t0 = timeit.default_timer()
        _, c1 = merge_v1(server_a, server_b)
        ms1 = (timeit.default_timer() - t0) * 1000
        t0 = timeit.default_timer()
        _, c2 = merge_v2(server_a, server_b)
        ms2 = (timeit.default_timer() - t0) * 1000
        rows.append((n, ms1, ms2, c1, c2))
    return rows


def make_fake_server(rng, count, prefix):
    """Có sẵn. Máy chủ giả: count đơn, thời điểm tăng dần (mỗi đơn cách đơn trước 0 đến 2 giây)."""
    second, out = 36000, []
    for k in range(count):
        second += rng.randint(0, 2)
        out.append(("%02d:%02d:%02d" % (second // 3600, second // 60 % 60, second % 60), prefix + "%06d" % k, rng.randint(1, 3)))
    return out
