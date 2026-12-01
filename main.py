"""Giao diện dòng lệnh cho Viettel Tower Access Log CLI."""

from quet_the import (
    LOI_K,
    add_log,
    benchmark,
    busiest_hour,
    count_by_card,
    format_time,
    latest_logs,
    make_logs,
    parse_time,
)


def print_menu() -> None:
    print("===== VIETTEL TOWER - NHẬT KÝ QUẸT THẺ =====")
    print("1. Xem các lượt quẹt gần nhất")
    print("2. Ghi lượt quẹt mới")
    print("3. Tra cứu")
    print("4. Đo hiệu năng")
    print("5. Thoát")


def show_recent(logs: list[list[object]]) -> None:
    try:
        k = int(input("Số lượt cần xem: "))
        rows = latest_logs(logs, k)
    except ValueError as error:
        print(str(error) if str(error) == LOI_K else LOI_K)
        return
    for index, (card_id, minutes) in enumerate(rows, start=1):
        print(f"{index}. {format_time(int(minutes))} | {card_id}")


def record_log(logs: list[list[object]]) -> None:
    card_id = input("Mã thẻ: ")
    time_text = input("Giờ quẹt (HH:MM): ")
    try:
        add_log(logs, card_id, time_text)
    except ValueError as error:
        print(error)
        return
    print(f"Đã ghi lượt quẹt: {card_id.upper()} lúc {time_text}.")


def lookup(logs: list[list[object]]) -> None:
    print("1. Số lượt của một thẻ  2. Giờ đông nhất")
    choice = input("Chọn tra cứu: ").strip()
    if choice == "1":
        card_id = input("Mã thẻ: ")
        try:
            normalized_card = card_id.upper()
            count = count_by_card(logs, card_id)
        except ValueError as error:
            print(error)
            return
        print(f"Thẻ {normalized_card} quẹt {count} lượt.")
    elif choice == "2":
        hour, count = busiest_hour(logs)
        print(f"Giờ đông nhất: {hour:02d}:00-{hour:02d}:59 với {count} lượt.")
    else:
        print("Lựa chọn không hợp lệ.")


def main() -> None:
    logs = make_logs()
    while True:
        print_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            show_recent(logs)
        elif choice == "2":
            record_log(logs)
        elif choice == "3":
            lookup(logs)
        elif choice == "4":
            benchmark()
        elif choice == "5":
            print("Đã lưu nhật ký. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        print()


if __name__ == "__main__":
    main()

