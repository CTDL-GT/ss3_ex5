"""Bộ kiểm tra gọn cho bảy nhóm yêu cầu của bài tập."""

from contextlib import redirect_stdout
from io import StringIO
import os
import subprocess
import sys

from quet_the import (
    LOI_GIO,
    LOI_K,
    LOI_THE,
    add_log,
    busiest_hour,
    count_by_card,
    latest_logs,
    make_big_logs,
    make_logs,
    parse_time,
)


def expect_error(expected: str, action) -> None:
    try:
        action()
    except ValueError as error:
        assert str(error) == expected, (str(error), expected)
    else:
        raise AssertionError(f"Không phát sinh lỗi mong đợi: {expected}")


def run_checks() -> None:
    # 1. Dữ liệu mẫu độc lập và đúng kích thước.
    logs = make_logs()
    assert len(logs) == 8 and logs[0] == ["VT1024", 470]
    logs[0][0] = "VT0000"
    assert make_logs()[0][0] == "VT1024"

    # 2. Xem k lượt mới nhất, k quá lớn và k không hợp lệ.
    logs = make_logs()
    assert latest_logs(logs, 3) == [["VT4096", 810], ["VT3001", 725], ["VT2048", 600]]
    assert len(latest_logs(logs, 100)) == 8
    expect_error(LOI_K, lambda: latest_logs(logs, 0))

    # 3. Ghi mới, xác thực giờ/mã thẻ và thứ tự thời gian.
    add_log(logs, "vt5555", "13:30")
    assert logs[-1] == ["VT5555", 810]
    for bad_time in ("7:05", "24:00", "08:60", "08-30"):
        expect_error(LOI_GIO, lambda value=bad_time: parse_time(value))
    expect_error(LOI_THE, lambda: add_log(logs, "VT12A4", "13:31"))
    expect_error(
        "Lỗi: Giờ quẹt không được sớm hơn lượt trước (13:30)",
        lambda: add_log(logs, "VT5555", "13:29"),
    )

    # 4. Tra cứu và quy tắc chọn giờ sớm hơn khi hòa.
    logs = make_logs()
    assert count_by_card(logs, "vt1024") == 3
    assert busiest_hour(logs) == (8, 3)
    assert busiest_hour([["VT0001", 60], ["VT0002", 120]]) == (1, 1)

    # 5. Dữ liệu lớn xử lý tuyến tính, không cần lưu bảng theo từng lượt.
    big_logs = make_big_logs(200_000)
    assert count_by_card(big_logs, "VT0001") == 40
    assert busiest_hour(big_logs)[1] > 0

    # 6. Đo benchmark có đủ ba cỡ dữ liệu và in tiêu đề bảng.
    from quet_the import benchmark

    output = StringIO()
    with redirect_stdout(output):
        measurements = benchmark()
    assert [row[0] for row in measurements] == [20_000, 40_000, 80_000]
    assert "n | đếm lượt một thẻ (ms) | giờ đông nhất (ms)" in output.getvalue()

    # 7. Chạy main.py như người dùng và kiểm tra thông báo bắt buộc.
    scripted_input = "\n".join(
        ["1", "0", "2", "VT5555", "7:05", "2", "VT5555", "13:29", "3", "x", "3", "1", "bad", "3", "2", "x", "5", ""]
    )
    process = subprocess.run(
        [sys.executable, "main.py"],
        input=scripted_input,
        text=True,
        capture_output=True,
        cwd=os.path.dirname(__file__),
        timeout=15,
        check=True,
    )
    for message in (
        LOI_K,
        LOI_THE,
        LOI_GIO,
        "Lỗi: Giờ quẹt không được sớm hơn lượt trước (13:30)",
        "Lựa chọn không hợp lệ.",
        "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.",
        "Đã lưu nhật ký. Tạm biệt!",
    ):
        assert message in process.stdout, message


if __name__ == "__main__":
    run_checks()
    print("Đạt cả 7 mục kiểm tra.")

