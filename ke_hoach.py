"""Lập kế hoạch tiết kiệm góp tăng dần cho tính năng "Heo đất" của ví MoMo."""


def money(amount):
    """Có sẵn. Số tiền có dấu chấm ngăn cách hàng nghìn, ví dụ 1234567 thành "1.234.567"."""
    if amount < 0:
        return "-" + money(-amount)
    if amount < 1000:
        return str(amount)
    return money(amount // 1000) + "." + str(amount % 1000).zfill(3)


LIMIT_MONTHS = 600


def _build_schedule(month, balance, goal, monthly, step, schedule):
    """Hàm phụ đệ quy xây dựng lịch tiết kiệm từ tháng `month` trở đi.

    Cơ sở:
      - balance >= goal: đã đạt mục tiêu, trả về schedule.
      - month > LIMIT_MONTHS: vượt 600 tháng vẫn chưa đạt, trả về None.
    Độ phức tạp: thời gian O(m), bộ nhớ phụ O(m) (gồm list kết quả và call stack), với m <= 600.
    """
    if balance >= goal:
        return schedule
    if month > LIMIT_MONTHS:
        return None
    deposit = monthly + (month - 1) * step
    new_balance = balance + (deposit if deposit > 0 else 0)
    schedule.append((month, new_balance))
    return _build_schedule(month + 1, new_balance, goal, monthly, step, schedule)


def savings_schedule(balance, goal, monthly, step):
    """List các bộ (tháng, số dư cuối tháng) từ tháng 1 tới tháng đầu tiên số dư đạt goal; mức góp tăng step sau mỗi tháng; đã đủ thì []; quá 600 tháng thì None.

    Độ phức tạp: thời gian O(m), bộ nhớ phụ O(m), với m là số tháng thực tế (m <= 600).
    """
    return _build_schedule(1, balance, goal, monthly, step, [])


def months_needed(balance, goal, monthly, step):
    """Số tháng cần góp; đã đủ thì 0; không đạt trong 600 tháng thì None.

    Dùng lại savings_schedule. Độ phức tạp: thời gian O(m), bộ nhớ phụ O(m).
    """
    schedule = savings_schedule(balance, goal, monthly, step)
    if schedule is None:
        return None
    return len(schedule)


def plan_message(balance, goal, monthly, step):
    """Thông báo trên màn hình Heo đất.

    Dùng lại savings_schedule và money. Độ phức tạp: thời gian O(m), bộ nhớ phụ O(m).
    """
    if goal <= 0 or balance < 0:
        return "Dữ liệu không hợp lệ."
    schedule = savings_schedule(balance, goal, monthly, step)
    if schedule is None:
        return "Không đạt mục tiêu trong 600 tháng, hãy tăng mức góp."
    if not schedule:
        return "Đã đủ mục tiêu."
    last_month, final_balance = schedule[-1]
    last_deposit = monthly + (last_month - 1) * step
    if last_deposit < 0:
        last_deposit = 0
    return (
        f"Cần {last_month} tháng, tháng cuối góp {money(last_deposit)}đ, "
        f"số dư {money(final_balance)}đ."
    )


if __name__ == "__main__":
    print(plan_message(1000000, 5000000, 800000, 0))
    print(plan_message(0, 10000000, 500000, 100000))
    print(savings_schedule(0, 2000000, 500000, 100000))
    print(plan_message(6000000, 5000000, 800000, 0))
    print(plan_message(0, 3000000, -200000, 100000))
    print(plan_message(0, 5000000, 0, 0))
    print(plan_message(0, 500000000, 100000, 0))
    print(plan_message(0, 0, 100000, 0))
