"""Nghiên cứu mở rộng: đo độ sâu đệ quy lớn nhất chạy được với giới hạn mặc định
và với sys.setrecursionlimit(5000).
Chạy: python nghien_cuu.py
"""
import platform
import sys


def measure_max_depth():
    """Tìm độ sâu đệ quy lớn nhất đạt được trước khi gặp RecursionError."""
    max_depth = 0

    def dive(depth):
        nonlocal max_depth
        max_depth = depth
        dive(depth + 1)

    try:
        dive(1)
    except RecursionError:
        pass
    return max_depth


def main():
    print(f"Phiên bản Python: {sys.version.split()[0]} ({platform.system()} {platform.release()})")

    default_limit = sys.getrecursionlimit()
    default_depth = measure_max_depth()
    print(f"Giới hạn mặc định ({default_limit}): độ sâu chạy được = {default_depth}")

    sys.setrecursionlimit(5000)
    custom_limit = sys.getrecursionlimit()
    custom_depth = measure_max_depth()
    print(f"Giới hạn {custom_limit:,}      : độ sâu chạy được = {custom_depth}")


if __name__ == "__main__":
    main()
