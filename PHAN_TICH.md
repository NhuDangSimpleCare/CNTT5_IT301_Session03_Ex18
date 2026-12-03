# Phân tích và thiết kế: kế hoạch tiết kiệm góp tăng dần

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `savings_schedule(balance, goal, monthly, step)` | `balance: int`, `goal: int`, `monthly: int`, `step: int` | `list[tuple[int, int]]` gồm các bộ `(tháng, số dư cuối tháng)` từ tháng `1` tới tháng đầu tiên `số dư >= goal` | - Bẫy 1 (`balance >= goal`): trả về `[]`.<br>- Bẫy 2 (`monthly <= 0`, `step > 0`): các tháng mức góp `<= 0` không cộng tiền (số dư giữ nguyên) nhưng vẫn ghi nhận vào lịch.<br>- Bẫy 3 (`monthly <= 0`, `step <= 0`, ví dụ `0, 0`): dừng ở hết tháng 600, trả về `None`.<br>- Bẫy 4: đúng 600 tháng vẫn trả về list 600 phần tử; vượt 600 tháng (kể cả mục tiêu 1.000 tỷ) dừng ngay ở 600 tháng và trả về `None`. |
| `months_needed(balance, goal, monthly, step)` | `balance: int`, `goal: int`, `monthly: int`, `step: int` | `int` là số tháng cần góp (`len(schedule)`) | - Bẫy 1 (`balance >= goal`): trả về `0`.<br>- Bẫy 2 (`0, 3_000_000, -200_000, 100_000`): trả về `11` (tính cả 3 tháng nghỉ góp).<br>- Bẫy 3 & Bẫy 4 (vượt 600 tháng): trả về `None`.<br>- Bẫy 4 (đúng 600 tháng): trả về `600`. |
| `plan_message(balance, goal, monthly, step)` | `balance: int`, `goal: int`, `monthly: int`, `step: int` | `str` dạng `"Cần <N> tháng, tháng cuối góp <X>đ, số dư <Y>đ."` (định dạng tiền bằng `money()`) | - Bẫy 1 (`balance >= goal`): `"Đã đủ mục tiêu."`.<br>- Bẫy 2: `"Cần 11 tháng, tháng cuối góp 800.000đ, số dư 3.600.000đ."`.<br>- Bẫy 3 & Bẫy 4 (vượt 600 tháng): `"Không đạt mục tiêu trong 600 tháng, hãy tăng mức góp."`.<br>- Bẫy 5 (`goal <= 0` hoặc `balance < 0`): `"Dữ liệu không hợp lệ."`. |

## 2. Ba câu hỏi kiểm tra; độ sâu call stack; hàm viết bằng vòng lặp

| Hàm | Cơ sở | Phần ghép | Tiến về cơ sở | Độ sâu lớn nhất |
|---|---|---|---|---|
| `money(amount)` *(có sẵn)* | `amount < 1000` trả về `str(amount)` | Nếu `amount < 0`: `"-"` + `money(-amount)`; ngược lại ghép `money(amount // 1000) + "." + str(amount % 1000).zfill(3)` | `amount` chia nguyên cho `1000` ở mỗi bước nên giảm nhanh về `< 1000` | $\lfloor \log_{1000}(|amount|) \rfloor + 2$ (với số dư vài trăm tỷ chỉ ~5 khung) |
| `_build_schedule` (hàm phụ đệ quy của `savings_schedule`) | 1) `balance >= goal`: trả về `schedule`<br>2) `month > 600`: trả về `None` | Tính mức góp tháng `month` là `monthly + (month - 1) * step`; nếu dương thì cộng vào `balance`, thêm `(month, new_balance)` vào `schedule`, rồi **trả về** kết quả gọi đệ quy cho tháng `month + 1` | Tham số `month` luôn tăng thêm `1` ở mỗi lời gọi, bắt đầu từ `1`, nên chắc chắn chạm `month > 600` sau tối đa 600 bước (ngay cả khi `balance` không tăng) | `601` khung của `_build_schedule` (tổng `602` tính cả `savings_schedule`) |

**Các hàm không dùng đệ quy (`months_needed`, `plan_message`):**
- `months_needed` và `plan_message` không cần đệ quy hay vòng lặp riêng vì đề bài yêu cầu tái sử dụng kết quả của `savings_schedule`: chỉ cần kiểm tra đầu vào hợp lệ (ở `plan_message`), gọi `savings_schedule(...)` một lần, rồi lấy `len(schedule)` hoặc phần tử cuối `schedule[-1]` để dựng thông báo. Việc tách trách nhiệm như vậy giúp tránh lặp code và dễ bảo trì.

## 3. Đệ quy hay vòng lặp cho `savings_schedule`; giới hạn 600 tháng

- **Các trường hợp cơ sở khi viết `savings_schedule` bằng đệ quy theo tháng (`_build_schedule`):**
  1. `balance >= goal`: đã đạt hoặc vượt mục tiêu -> dừng và trả về danh sách `schedule` đã tích lũy (nếu ngay tháng 1 đã đủ thì trả về `[]`).
  2. `month > LIMIT_MONTHS` (`month > 600`): đã đi hết 600 tháng mà vẫn chưa đạt mục tiêu -> dừng và trả về `None`.
- **Tham số tiến về cơ sở:** Tham số `month` tăng chặt thêm `1` (`month + 1`) ở mỗi lời gọi đệ quy. Nhờ vậy, kể cả trong bẫy 3 (`monthly = 0, step = 0`) hoặc bẫy 4 (mục tiêu 1.000 tỷ), `balance` không đạt `goal` nhưng `month` vẫn chắc chắn vượt `600` sau đúng 600 bước, bảo đảm hàm luôn kết thúc.
- **Độ sâu call stack lớn nhất:** Tối đa `601` lời gọi `_build_schedule` (từ `month = 1` đến `month = 601`), tổng cộng `602` khung ngăn xếp tính cả `savings_schedule`.
- **Ảnh hưởng của giới hạn 600 tháng tới lựa chọn đệ quy hay vòng lặp:**
  - Giới hạn đệ quy mặc định của Python là `1000` (thực tế chạy được ~997 khung). Vì `602 < 997`, cài đặt `savings_schedule` bằng đệ quy với giới hạn 600 tháng là **an toàn**, không gây `RecursionError`, đồng thời phù hợp để thực hành cấu trúc đệ quy (trường hợp cơ sở kép, bước tiến đơn điệu, không quên `return`).
  - Tuy nhiên, nếu giới hạn tháng tăng lên trên ~950 (ví dụ 5.000 tháng), đệ quy sẽ lập tức vỡ ngăn xếp; khi đó vòng lặp (`for month in range(1, limit + 1)`) sẽ vượt trội hơn vì chỉ dùng $O(1)$ không gian call stack.

## 4. Chạy tay bẫy 2

Dữ liệu: `balance = 0`, `goal = 3.000.000`, `monthly = -200.000`, `step = 100.000`.
Công thức mức góp tháng $k$: $\text{monthly} + (k - 1) \times \text{step}$.

| Tháng | Mức góp | Có góp? | Số dư |
|---|---|---|---|
| 1 | $-200.000 + 0 \times 100.000 = -200.000$ | Không (mức góp $\le 0$) | `0` |
| 2 | $-200.000 + 1 \times 100.000 = -100.000$ | Không (mức góp $\le 0$) | `0` |
| 3 | $-200.000 + 2 \times 100.000 = 0$ | Không (mức góp $\le 0$) | `0` |
| 4 | $-200.000 + 3 \times 100.000 = 100.000$ | Có (`+100.000đ`) | `100.000` |

*(Tiếp tục các tháng 5..11 lần lượt góp 200k, 300k, 400k, 500k, 600k, 700k, 800k -> số dư cuối tháng 11 là `3.600.000 >= 3.000.000`, dừng ở tháng 11.)*

## 5. Độ phức tạp

Gọi $m$ là số tháng thực tế cần chạy ($0 \le m \le 600$).

| Hàm | Thời gian | Bộ nhớ |
|---|---|---|
| `savings_schedule` | $O(m)$ (mỗi tháng chỉ thực hiện phép cộng và `append` $O(1)$, không nối list bằng `+`) | $O(m)$ — gồm $O(m)$ cho danh sách `schedule` và $O(m)$ cho call stack đệ quy (tối đa 602 khung) |
| `months_needed` | $O(m)$ (gọi `savings_schedule` một lần và lấy `len()` trong $O(1)$) | $O(m)$ (kế thừa từ `savings_schedule`) |
| `plan_message` | $O(m)$ (gọi `savings_schedule` một lần, lấy phần tử cuối $O(1)$ và gọi `money()` tốn $O(\log_{1000}(\text{số dư}))$) | $O(m)$ (kế thừa từ `savings_schedule`) |

*(Vì $m$ bị chặn trên bởi hằng số `LIMIT_MONTHS = 600`, thời gian thực thi tối đa luôn dưới vài mili giây ngay cả khi `goal` là 1.000 tỷ.)*

## Nghiên cứu mở rộng

**Giới hạn độ sâu đệ quy, rủi ro khi nâng giới hạn:**
- `sys.getrecursionlimit()` trả về giới hạn độ sâu tối đa của ngăn xếp lời gọi Python (mặc định là `1000` trong CPython), còn `sys.setrecursionlimit(n)` cho phép thay đổi ngưỡng này.
- **Giới hạn này bảo vệ chương trình khỏi điều gì?** Trong CPython, mỗi lời gọi hàm Python sử dụng bộ nhớ trên ngăn xếp C (C call stack) hoặc khung thực thi bị giới hạn bởi hệ điều hành. Nếu hàm đệ quy sai điều kiện dừng (đệ quy vô hạn) hoặc gọi quá sâu, giới hạn mặc định `1000` sẽ chủ động ném ra ngoại lệ `RecursionError` một cách an toàn trước khi tiến trình dùng cạn bộ nhớ ngăn xếp của hệ điều hành.
- **Hậu quả khi tăng giới hạn quá cao mà `RecursionError` không báo trước:** `sys.setrecursionlimit()` chỉ thay đổi ngưỡng kiểm tra của trình thông dịch Python chứ **không** mở rộng kích thước ngăn xếp thật của hệ điều hành (trên Windows mặc định kích thước stack của luồng chính thường chỉ khoảng 1 MB). Nếu đặt giới hạn quá cao (ví dụ hàng chục nghìn hoặc hàng trăm nghìn), bộ nhớ C stack sẽ bị tràn trước khi chạm ngưỡng của Python, dẫn đến **tràn ngăn xếp ở mức hệ điều hành (Stack Overflow / Segmentation Fault)** làm tiến trình Python **sập đột ngột (crash)**, không ném `RecursionError` và không thể bắt bằng `try...except`.

**Kết quả thực nghiệm từ `nghien_cuu.py`:**

| Giới hạn | Độ sâu chạy được |
|---|---|
| mặc định (`1.000`) | `997` |
| `5.000` | `4.997` |

*(Sở dĩ nhỏ hơn giới hạn đúng 3 đơn vị là vì đã có 3 khung đang nằm sẵn trên ngăn xếp: `<module>`, `main()`, và `measure_max_depth()`.)*

**Phiên bản Python:** Python 3.14.6 trên Windows 11.

**Đề xuất khi nâng giới hạn kế hoạch lên 5.000 tháng:**
Không nên dùng `sys.setrecursionlimit()` để cố giữ phiên bản đệ quy, vì phụ thuộc vào kích thước stack của từng hệ điều hành/luồng và tiềm ẩn nguy cơ crash tiến trình. Thay vào đó, nên **chuyển `savings_schedule` sang viết bằng vòng lặp `for`**:

```python
def savings_schedule(balance, goal, monthly, step):
    if balance >= goal:
        return []
    schedule = []
    for month in range(1, LIMIT_MONTHS + 1):
        deposit = monthly + (month - 1) * step
        if deposit > 0:
            balance += deposit
        schedule.append((month, balance))
        if balance >= goal:
            return schedule
    return None
```

Cách viết bằng vòng lặp giữ nguyên thời gian $O(m)$, giảm bộ nhớ call stack từ $O(m)$ xuống $O(1)$, chạy an toàn cho 5.000 hay thậm chí hàng triệu tháng mà không bao giờ gặp `RecursionError` hay tràn C stack.

**Nguồn đã đọc:**

1. Python Standard Library Documentation — `sys.getrecursionlimit()` & `sys.setrecursionlimit()`: https://docs.python.org/3/library/sys.html#sys.setrecursionlimit
2. Python Design and History FAQ — Why is there a limit on recursion depth?: https://docs.python.org/3/faq/design.html
