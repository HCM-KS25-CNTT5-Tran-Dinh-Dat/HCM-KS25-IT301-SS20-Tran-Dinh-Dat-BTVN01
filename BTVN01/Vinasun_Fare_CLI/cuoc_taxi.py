"""Tính cước taxi Vinasun theo bậc quãng đường: tra bậc bằng bisect, cước lũy tiến theo từng bậc."""
from bisect import bisect_left

LIMITS = [10, 100, 300]  # Ngưỡng theo đơn vị 0,1 km
RATES = {"4": [12000, 15800, 13600, 11000], "7": [13000, 17600, 15000, 12400]}  # Đồng/km
NAMES = {"4": "xe 4 chỗ", "7": "xe 7 chỗ"}


def money(value):
    """Có sẵn. 188200 -> "188.200đ"."""
    return "{:,}".format(value).replace(",", ".") + "đ"


def show_km(tenths):
    """Có sẵn. 125 -> "12.5 km"."""
    return "%d.%d km" % (tenths // 10, tenths % 10)


def check_car(text):
    """Kiểm tra loại xe và trả về chuỗi đã bỏ khoảng trắng."""
    car = text.strip()
    if car not in RATES:
        raise ValueError("Loại xe phải là 4 hoặc 7")
    return car


def parse_km(text):
    """Đổi quãng đường sang số nguyên theo đơn vị 0,1 km."""
    value = text.strip()
    parts = value.split(".")

    # Chỉ nhận số nguyên hoặc số có đúng một chữ số thập phân.
    if not parts[0].isdigit() or len(parts) > 2:
        raise ValueError("Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân")
    if len(parts) == 2 and (len(parts[1]) != 1 or not parts[1].isdigit()):
        raise ValueError("Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân")

    decimal = parts[1] if len(parts) == 2 else "0"
    tenths = int(parts[0]) * 10 + int(decimal)
    if tenths < 1 or tenths > 9999:
        raise ValueError("Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân")
    return tenths


def tier_of(tenths):
    """Trả về chỉ số bậc từ 0 đến 3; ngưỡng thuộc bậc dưới."""
    return bisect_left(LIMITS, tenths)


def fare(car, tenths):
    """Tính cước lũy tiến, chỉ tính phần quãng đường nằm trong từng bậc."""
    total = 0
    lower = 0
    rates = RATES[car]

    for index, rate in enumerate(rates):
        upper = LIMITS[index] if index < len(LIMITS) else tenths
        distance = max(0, min(tenths, upper) - lower)
        total += distance * rate // 10
        lower = upper

    return total


def many_trips(car, text):
    """Trả danh sách (quãng đường, chỉ số bậc, cước); báo lỗi kèm số thứ tự chuyến."""
    car = check_car(car)
    trips = [part.strip() for part in text.split(";") if part.strip()]
    if not trips:
        raise ValueError("Chưa nhập chuyến nào")

    results = []
    for number, trip in enumerate(trips, 1):
        try:
            tenths = parse_km(trip)
        except ValueError as error:
            raise ValueError("Chuyến thứ %d: %s" % (number, error))
        results.append((tenths, tier_of(tenths), fare(car, tenths)))

    return results
