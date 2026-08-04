"""淡旺季/节假日/周末定价引擎

价格系数规则：
  - 基础系数 1.0
  - 旺季 ×1.3~1.8（热门城市旺季）
  - 淡季 ×0.7~0.85
  - 法定节假日 ×1.5~2.0（春节/国庆）
  - 周末 ×1.1~1.2
  - 暑假（7-8月）×1.2~1.4
系数可叠加，但有上限保护
"""
from datetime import date, timedelta
from enum import Enum


class Season(str, Enum):
    PEAK = "peak"        # 旺季
    SHOULDER = "shoulder"  # 平季
    LOW = "low"          # 淡季


# 2024-2026 年法定节假日（含调休）
PUBLIC_HOLIDAYS = {
    # 2024
    date(2024, 1, 1), date(2024, 2, 10), date(2024, 2, 11), date(2024, 2, 12),
    date(2024, 2, 13), date(2024, 2, 14), date(2024, 2, 15), date(2024, 2, 16),
    date(2024, 2, 17), date(2024, 4, 4), date(2024, 4, 5), date(2024, 4, 6),
    date(2024, 5, 1), date(2024, 5, 2), date(2024, 5, 3), date(2024, 5, 4),
    date(2024, 5, 5), date(2024, 6, 8), date(2024, 6, 9), date(2024, 6, 10),
    date(2024, 9, 15), date(2024, 9, 16), date(2024, 9, 17),
    date(2024, 10, 1), date(2024, 10, 2), date(2024, 10, 3), date(2024, 10, 4),
    date(2024, 10, 5), date(2024, 10, 6), date(2024, 10, 7),
    # 2025
    date(2025, 1, 1),
    date(2025, 1, 28), date(2025, 1, 29), date(2025, 1, 30), date(2025, 1, 31),
    date(2025, 2, 1), date(2025, 2, 2), date(2025, 2, 3), date(2025, 2, 4),
    date(2025, 4, 4), date(2025, 4, 5), date(2025, 4, 6),
    date(2025, 5, 1), date(2025, 5, 2), date(2025, 5, 3), date(2025, 5, 4), date(2025, 5, 5),
    date(2025, 5, 31), date(2025, 6, 1), date(2025, 6, 2),
    date(2025, 10, 1), date(2025, 10, 2), date(2025, 10, 3), date(2025, 10, 4),
    date(2025, 10, 5), date(2025, 10, 6), date(2025, 10, 7), date(2025, 10, 8),
    # 2026
    date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 3),
    date(2026, 2, 17), date(2026, 2, 18), date(2026, 2, 19), date(2026, 2, 20),
    date(2026, 2, 21), date(2026, 2, 22), date(2026, 2, 23),
    date(2026, 4, 5), date(2026, 4, 6), date(2026, 4, 7),
    date(2026, 5, 1), date(2026, 5, 2), date(2026, 5, 3), date(2026, 5, 4), date(2026, 5, 5),
    date(2026, 6, 19), date(2026, 6, 20), date(2026, 6, 21),
    date(2026, 9, 25), date(2026, 9, 26), date(2026, 9, 27),
    date(2026, 10, 1), date(2026, 10, 2), date(2026, 10, 3), date(2026, 10, 4),
    date(2026, 10, 5), date(2026, 10, 6), date(2026, 10, 7),
}

# 特殊节假日名称（用于前端展示）
HOLIDAY_NAMES = {
    "元旦": [date(2024, 1, 1), date(2025, 1, 1), date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 3)],
    "春节": [
        date(2024, 2, 10), date(2024, 2, 11), date(2024, 2, 12), date(2024, 2, 13), date(2024, 2, 14),
        date(2025, 1, 29), date(2025, 1, 30), date(2025, 1, 31), date(2025, 2, 1), date(2025, 2, 2),
        date(2026, 2, 17), date(2026, 2, 18), date(2026, 2, 19), date(2026, 2, 20), date(2026, 2, 21),
    ],
    "清明": [date(2024, 4, 4), date(2024, 4, 5), date(2024, 4, 6),
             date(2025, 4, 4), date(2025, 4, 5), date(2025, 4, 6),
             date(2026, 4, 5), date(2026, 4, 6), date(2026, 4, 7)],
    "劳动节": [date(2024, 5, 1), date(2024, 5, 2), date(2024, 5, 3),
               date(2025, 5, 1), date(2025, 5, 2), date(2025, 5, 3),
               date(2026, 5, 1), date(2026, 5, 2), date(2026, 5, 3)],
    "端午": [date(2024, 6, 8), date(2024, 6, 9), date(2024, 6, 10),
             date(2025, 5, 31), date(2025, 6, 1), date(2025, 6, 2),
             date(2026, 6, 19), date(2026, 6, 20), date(2026, 6, 21)],
    "中秋国庆": [date(2024, 9, 15), date(2024, 9, 16), date(2024, 9, 17),
                date(2024, 10, 1), date(2024, 10, 2), date(2024, 10, 3),
                date(2025, 10, 1), date(2025, 10, 2), date(2025, 10, 3),
                date(2026, 10, 1), date(2026, 10, 2), date(2026, 10, 3)],
}

# 城市淡旺季月份映射
# key: 城市, value: {月份: Season}
CITY_SEASONALITY = {
    # 三亚：冬季旺季，夏季淡季
    "三亚": {1: Season.PEAK, 2: Season.PEAK, 3: Season.PEAK, 11: Season.PEAK, 12: Season.PEAK,
             6: Season.LOW, 7: Season.LOW, 8: Season.LOW, 9: Season.LOW},
    "海口": {1: Season.PEAK, 2: Season.PEAK, 11: Season.PEAK, 12: Season.PEAK,
             6: Season.LOW, 7: Season.LOW, 8: Season.LOW},
    # 哈尔滨：冬季冰雪季旺季
    "哈尔滨": {1: Season.PEAK, 2: Season.PEAK, 12: Season.PEAK,
               6: Season.LOW, 7: Season.LOW},
    # 丽江/大理/桂林：秋冬旺季
    "丽江": {3: Season.PEAK, 4: Season.PEAK, 10: Season.PEAK, 11: Season.PEAK,
             6: Season.LOW, 7: Season.LOW},
    "大理": {3: Season.PEAK, 4: Season.PEAK, 10: Season.PEAK, 11: Season.PEAK,
             6: Season.LOW, 7: Season.LOW},
    "桂林": {4: Season.PEAK, 5: Season.PEAK, 9: Season.PEAK, 10: Season.PEAK,
             6: Season.LOW, 7: Season.LOW},
    # 青岛/大连/厦门：夏季旺季
    "青岛": {7: Season.PEAK, 8: Season.PEAK, 9: Season.PEAK,
             1: Season.LOW, 2: Season.LOW},
    "大连": {7: Season.PEAK, 8: Season.PEAK,
             1: Season.LOW, 2: Season.LOW},
    "厦门": {3: Season.PEAK, 4: Season.PEAK, 10: Season.PEAK, 11: Season.PEAK,
             7: Season.LOW, 8: Season.LOW},
    # 西藏：夏季旺季
    "拉萨": {6: Season.PEAK, 7: Season.PEAK, 8: Season.PEAK, 9: Season.PEAK,
             1: Season.LOW, 2: Season.LOW, 12: Season.LOW},
    # 黄山：春秋旺季
    "黄山": {3: Season.PEAK, 4: Season.PEAK, 10: Season.PEAK, 11: Season.PEAK,
             1: Season.LOW, 2: Season.LOW},
    # 张家界：春秋旺季
    "张家界": {4: Season.PEAK, 5: Season.PEAK, 9: Season.PEAK, 10: Season.PEAK,
               1: Season.LOW, 2: Season.LOW},
    # 杭州/苏州/南京/成都/西安：春秋为平季旺季，夏季暑假
    "杭州": {3: Season.PEAK, 4: Season.PEAK, 10: Season.PEAK, 11: Season.PEAK},
    "苏州": {3: Season.PEAK, 4: Season.PEAK, 10: Season.PEAK, 11: Season.PEAK},
    "南京": {3: Season.PEAK, 4: Season.PEAK, 10: Season.PEAK, 11: Season.PEAK},
    "成都": {3: Season.PEAK, 4: Season.PEAK, 10: Season.PEAK, 11: Season.PEAK},
    "西安": {3: Season.PEAK, 4: Season.PEAK, 9: Season.PEAK, 10: Season.PEAK},
    "北京": {4: Season.PEAK, 5: Season.PEAK, 9: Season.PEAK, 10: Season.PEAK,
             1: Season.LOW, 2: Season.LOW},
    "西双版纳": {1: Season.PEAK, 2: Season.PEAK, 11: Season.PEAK, 12: Season.PEAK,
                 6: Season.LOW, 7: Season.LOW, 8: Season.LOW},
}

# 旺季/淡季价格系数
SEASON_MULTIPLIERS = {
    Season.PEAK: 1.35,       # 旺季 +35%
    Season.SHOULDER: 1.0,   # 平季 不变
    Season.LOW: 0.80,       # 淡季 -20%
}

# 暑假系数 (7-8月)
SUMMER_VACATION_MULT = 1.15  # 暑假 +15%

# 周末系数
WEEKEND_MULT = 1.12  # 周末 +12%

# 节假日系数
HOLIDAY_MULT = 1.60  # 法定节假日 +60%

# 价格系数上限（防止叠加过高）
MAX_PRICE_MULT = 2.5


def get_holiday_name(d: date) -> str:
    """获取节假日名称"""
    for name, dates in HOLIDAY_NAMES.items():
        if d in dates:
            return name
    return ""


def compute_price_factor(target_date: date, city: str = "") -> dict:
    """计算指定日期+城市的价格系数

    返回:
        {
            "factor": float,         # 最终价格系数
            "season": str,           # 旺季/平季/淡季
            "is_weekend": bool,      # 是否周末
            "is_holiday": bool,      # 是否法定节假日
            "is_summer_vacation": bool,  # 是否暑假
            "holiday_name": str,     # 节假日名称（如有）
            "factors": list[str],   # 价格因素描述列表
            "label": str,           # 综合标签（如"春节旺季·周末"）
        }
    """
    factors = []
    labels = []

    # 1. 淡旺季
    month = target_date.month
    city_seasons = CITY_SEASONALITY.get(city, {})
    season = city_seasons.get(month, Season.SHOULDER)
    season_mult = SEASON_MULTIPLIERS[season]

    if season == Season.PEAK:
        factors.append(f"旺季 ×{season_mult}")
        labels.append("旺季")
    elif season == Season.LOW:
        factors.append(f"淡季 ×{season_mult}")
        labels.append("淡季")
    else:
        factors.append(f"平季 ×{season_mult}")

    # 2. 暑假 (7-8月)
    is_summer = month in (7, 8)
    if is_summer:
        factors.append(f"暑假 ×{SUMMER_VACATION_MULT}")
        if "旺季" not in labels and "淡季" not in labels:
            labels.append("暑假")

    # 3. 周末
    is_weekend = target_date.weekday() >= 5  # 周六=5, 周日=6
    if is_weekend:
        factors.append(f"周末 ×{WEEKEND_MULT}")
        labels.append("周末")

    # 4. 法定节假日
    is_holiday = target_date in PUBLIC_HOLIDAYS
    holiday_name = ""
    if is_holiday:
        holiday_name = get_holiday_name(target_date)
        factors.append(f"节假日({holiday_name}) ×{HOLIDAY_MULT}")
        labels.append(f"节假日·{holiday_name}")

    # 系数叠加
    factor = season_mult
    if is_summer:
        factor *= SUMMER_VACATION_MULT
    if is_weekend:
        factor *= WEEKEND_MULT
    if is_holiday:
        factor *= HOLIDAY_MULT

    # 上限保护
    factor = min(factor, MAX_PRICE_MULT)
    factor = round(factor, 2)

    label = "·".join(labels) if labels else "平季"

    return {
        "factor": factor,
        "season": season.value,
        "is_weekend": is_weekend,
        "is_holiday": is_holiday,
        "is_summer_vacation": is_summer,
        "holiday_name": holiday_name,
        "factors": factors,
        "label": label,
    }


def get_trip_date_range(start_date_str: str, days: int) -> list[date]:
    """获取旅行日期范围"""
    try:
        start = date.fromisoformat(start_date_str)
    except (ValueError, TypeError):
        # 默认用今天
        start = date.today()
    return [start + timedelta(days=i) for i in range(days)]


def compute_avg_price_factor(date_list: list[date], city: str = "") -> dict:
    """计算旅行期间的平均价格系数（用于交通等按整体计价的场景）

    返回 compute_price_factor 的结果，factor 取平均值
    """
    if not date_list:
        return compute_price_factor(date.today(), city)

    results = [compute_price_factor(d, city) for d in date_list]
    avg_factor = round(sum(r["factor"] for r in results) / len(results), 2)

    # 合并因素描述
    all_factors = []
    seen = set()
    for r in results:
        for f in r["factors"]:
            if f not in seen:
                all_factors.append(f)
                seen.add(f)

    # 取最旺季的 label
    label_parts = []
    if any(r["is_holiday"] for r in results):
        holiday_names = set(r["holiday_name"] for r in results if r["holiday_name"])
        label_parts.append(f"节假日·{'/'.join(holiday_names)}")
    if any(r["is_summer_vacation"] for r in results):
        label_parts.append("暑假")
    if any(r["is_weekend"] for r in results):
        label_parts.append("周末")
    seasons = set(r["season"] for r in results)
    if "peak" in seasons:
        label_parts.append("旺季")
    elif "low" in seasons and "peak" not in seasons:
        label_parts.append("淡季")
    elif not label_parts:
        label_parts.append("平季")

    return {
        "factor": avg_factor,
        "season": "peak" if "peak" in seasons else ("low" if "low" in seasons else "shoulder"),
        "is_weekend": any(r["is_weekend"] for r in results),
        "is_holiday": any(r["is_holiday"] for r in results),
        "is_summer_vacation": any(r["is_summer_vacation"] for r in results),
        "holiday_name": "/".join(set(r["holiday_name"] for r in results if r["holiday_name"])),
        "factors": all_factors,
        "label": "·".join(label_parts),
    }
