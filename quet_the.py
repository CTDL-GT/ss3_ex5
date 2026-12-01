"""Các thao tác nghiệp vụ cho nhật ký quẹt thẻ Viettel Tower."""

from __future__ import annotations

import re
import statistics
import timeit
from typing import Iterable


LOI_GIO = "Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59"
LOI_THE = "Lỗi: Mã thẻ phải gồm VT và 4 chữ số"
LOI_K = "Lỗi: Số lượt phải là số nguyên dương"


def make_logs() -> list[list[object]]:
    """Trả về bản sao nhật ký mẫu gồm tám lượt, theo thứ tự thời gian."""
    return [
        ["VT1024", 470],  # 07:50
        ["VT1024", 480],  # 08:00
        ["VT3001", 485],  # 08:05
        ["VT1024", 510],  # 08:30
        ["VT2048", 545],  # 09:05
        ["VT2048", 600],  # 10:00
        ["VT3001", 725],  # 12:05
        ["VT4096", 810],  # 13:30
    ]


def make_big_logs(n: int) -> list[list[object]]:
    """Tạo nhật ký giả lập xác định với n lượt để đo hiệu năng."""
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError("n phải là số nguyên không âm")
    return [[f"VT{i % 5000:04d}", i % 1440] for i in range(n)]


def parse_time(time_text: str) -> int:
    """Kiểm tra HH:MM nghiêm ngặt và đổi thành số phút từ nửa đêm."""
    if not isinstance(time_text, str) or re.fullmatch(r"[0-9]{2}:[0-9]{2}", time_text) is None:
        raise ValueError(LOI_GIO)
    hour, minute = (int(part) for part in time_text.split(":"))
    if hour > 23 or minute > 59:
        raise ValueError(LOI_GIO)
    return hour * 60 + minute


def format_time(minutes: int) -> str:
    """Đổi số phút trong ngày thành HH:MM."""
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def validate_card(card_id: str) -> str:
    """Chuẩn hóa mã thẻ về chữ hoa hoặc báo lỗi định dạng."""
    if not isinstance(card_id, str) or re.fullmatch(r"VT[0-9]{4}", card_id, re.IGNORECASE) is None:
        raise ValueError(LOI_THE)
    return card_id.upper()


def latest_logs(logs: list[list[object]], k: int) -> list[list[object]]:
    """Trả tối đa k lượt mới nhất, theo thứ tự mới nhất trước."""
    if not isinstance(k, int) or isinstance(k, bool) or k <= 0:
        raise ValueError(LOI_K)
    return [row[:] for row in reversed(logs[-k:])]


def add_log(logs: list[list[object]], card_id: str, time_text: str) -> None:
    """Kiểm tra và ghi lượt hợp lệ vào cuối nhật ký."""
    normalized_card = validate_card(card_id)
    minutes = parse_time(time_text)
    if logs and minutes < int(logs[-1][1]):
        raise ValueError(
            f"Lỗi: Giờ quẹt không được sớm hơn lượt trước ({format_time(int(logs[-1][1]))})"
        )
    logs.append([normalized_card, minutes])


def count_by_card(logs: Iterable[list[object]], card_id: str) -> int:
    """Đếm số lượt của một mã thẻ bằng một lần duyệt nhật ký."""
    normalized_card = validate_card(card_id)
    return sum(1 for row in logs if str(row[0]).upper() == normalized_card)


def busiest_hour(logs: Iterable[list[object]]) -> tuple[int, int]:
    """Trả (giờ, số lượt) đông nhất; nếu hòa chọn giờ sớm hơn."""
    counts = [0] * 24
    for row in logs:
        counts[int(row[1]) // 60] += 1
    busiest = max(range(24), key=lambda hour: counts[hour])
    return busiest, counts[busiest]


def benchmark() -> list[tuple[int, float, float]]:
    """Đo một lần gọi mỗi thao tác trên các nhật ký tăng gấp đôi và in bảng."""
    sizes = (20_000, 40_000, 80_000)
    results: list[tuple[int, float, float]] = []
    previous_card_ms: float | None = None
    previous_hour_ms: float | None = None
    print("n | đếm lượt một thẻ (ms) | giờ đông nhất (ms)")
    for size in sizes:
        logs = make_big_logs(size)
        # Mỗi mẫu là một lần gọi; lấy trung vị của 5 mẫu để giảm nhiễu hệ thống.
        card_ms = statistics.median(
            timeit.repeat(lambda: count_by_card(logs, "VT1024"), number=1, repeat=5)
        ) * 1000
        hour_ms = statistics.median(
            timeit.repeat(lambda: busiest_hour(logs), number=1, repeat=5)
        ) * 1000
        results.append((size, card_ms, hour_ms))
        card_cell = f"{card_ms:.2f}"
        hour_cell = f"{hour_ms:.2f}"
        if previous_card_ms is not None and previous_hour_ms is not None:
            card_ratio = card_ms / previous_card_ms if previous_card_ms else 0.0
            hour_ratio = hour_ms / previous_hour_ms if previous_hour_ms else 0.0
            card_cell += f" (x{card_ratio:.1f})"
            hour_cell += f" (x{hour_ratio:.1f})"
        print(f"{size} | {card_cell} | {hour_cell}")
        previous_card_ms, previous_hour_ms = card_ms, hour_ms
    return results


# Tên tiếng Việt giúp lời gọi trong bài tập dễ đọc; các hàm chính vẫn dùng tên
# tiếng Anh nhất quán để tiện tái sử dụng.
xem_gan_nhat = latest_logs
ghi_luot = add_log
dem_luot_the = count_by_card
gio_dong_nhat = busiest_hour

