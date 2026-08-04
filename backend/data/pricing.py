"""淡旺季/节假日/周末定价引擎

价格系数规则（数据来自 pricing_config.yaml，可自定义覆盖）：
  - 基础系数 1.0
  - 旺季 ×1.35（城市特定月份）
  - 淡季 ×0.80（城市特定月份）
  - 暑假 ×1.15（7-8月，可配置）
  - 周末 ×1.12（代码判断，基于公历）
  - 法定节假日 ×1.60（配置文件指定具体日期）
  - 系数可叠加，有上限保护（默认 ×2.5）

配置优先级：
  1. 运行目录下的 pricing_config.yaml（用户自定义）
  2. backend/data/pricing_config.yaml（默认配置）
"""
from datetime import date, timedelta
from pathlib import Path
from enum import Enum
import yaml


class Season(str, Enum):
    PEAK = "peak"
    SHOULDER = "shoulder"
    LOW = "low"


# ========== 配置加载 ==========

_config = None
_default_config_path = Path(__file__).parent / "pricing_config.yaml"
_user_config_path = Path.cwd() / "pricing_config.yaml"


def load_config():
    """加载配置文件

    优先级：
      1. 运行目录下的 pricing_config.yaml（用户自定义，可覆盖）
      2. data/pricing_config.yaml（默认配置）
    """
    if _user_config_path.exists():
        with open(_user_config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    with open(_default_config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_config():
    """获取配置（懒加载 + 缓存）"""
    global _config
    if _config is None:
        _config = load_config()
    return _config


def reload_config():
    """重新加载配置（修改配置文件后调用）"""
    global _config
    _config = None
    return get_config()


# ========== 节假日 ==========

_holiday_date_map = None  # {date: holiday_name} 缓存


def _build_holiday_map():
    """从配置构建 节假日日期→名称 的映射"""
    global _holiday_date_map
    if _holiday_date_map is not None:
        return _holiday_date_map

    config = get_config()
    mapping = {}
    for holiday in config.get("public_holidays", []):
        name = holiday.get("name", "")
        for date_str in holiday.get("dates", []):
            try:
                d = date.fromisoformat(date_str)
                mapping[d] = name
            except ValueError:
                pass
    _holiday_date_map = mapping
    return mapping


def get_holiday_name(d: date) -> str:
    """获取某天的节假日名称（如"春节"），非节假日返回空字符串"""
    return _build_holiday_map().get(d, "")


def is_public_holiday(d: date) -> bool:
    """判断某天是否为法定节假日"""
    return d in _build_holiday_map()


# ========== 价格系数计算 ==========

def compute_price_factor(target_date: date, city: str = "") -> dict:
    """计算指定日期+城市的价格系数

    返回:
        {
            "factor": float,              # 最终价格系数
            "season": str,                # "peak" / "shoulder" / "low"
            "is_weekend": bool,           # 是否周末
            "is_holiday": bool,           # 是否法定节假日
            "is_summer_vacation": bool,   # 是否暑假
            "holiday_name": str,          # 节假日名称（如有）
            "factors": list[str],         # 价格因素描述列表
            "label": str,                 # 综合标签
        }
    """
    config = get_config()
    multipliers = config.get("multipliers", {})

    peak_mult = multipliers.get("peak_season", 1.35)
    low_mult = multipliers.get("low_season", 0.80)
    summer_mult = multipliers.get("summer_vacation", 1.15)
    weekend_mult = multipliers.get("weekend", 1.12)
    holiday_mult = multipliers.get("public_holiday", 1.60)
    max_factor = multipliers.get("max_factor", 2.5)

    factors = []
    labels = []

    # 1. 城市淡旺季（从配置读取）
    month = target_date.month
    city_seasons = config.get("city_seasonality", {}).get(city, {})
    peak_months = city_seasons.get("peak_months", [])
    low_months = city_seasons.get("low_months", [])

    if month in peak_months:
        season = Season.PEAK
        factors.append(f"旺季 ×{peak_mult}")
        labels.append("旺季")
    elif month in low_months:
        season = Season.LOW
        factors.append(f"淡季 ×{low_mult}")
        labels.append("淡季")
    else:
        season = Season.SHOULDER
        factors.append(f"平季 ×1.0")

    # 2. 暑假（从配置读取月份）
    summer_months = config.get("summer_vacation", {}).get("months", [7, 8])
    is_summer = month in summer_months
    if is_summer:
        factors.append(f"暑假 ×{summer_mult}")
        if "旺季" not in labels and "淡季" not in labels:
            labels.append("暑假")

    # 3. 周末（代码判断，基于公历）
    is_weekend = target_date.weekday() >= 5
    if is_weekend:
        factors.append(f"周末 ×{weekend_mult}")
        labels.append("周末")

    # 4. 法定节假日（从配置读取日期）
    holiday_name = get_holiday_name(target_date)
    is_holiday = bool(holiday_name)
    if is_holiday:
        factors.append(f"节假日({holiday_name}) ×{holiday_mult}")
        labels.append(f"节假日·{holiday_name}")

    # 系数叠加
    factor = 1.0
    if season == Season.PEAK:
        factor *= peak_mult
    elif season == Season.LOW:
        factor *= low_mult
    if is_summer:
        factor *= summer_mult
    if is_weekend:
        factor *= weekend_mult
    if is_holiday:
        factor *= holiday_mult

    # 上限保护
    factor = min(factor, max_factor)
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
        start = date.today()
    return [start + timedelta(days=i) for i in range(days)]


def compute_avg_price_factor(date_list: list[date], city: str = "") -> dict:
    """计算旅行期间的平均价格系数（用于交通等按整体计价的场景）"""
    if not date_list:
        return compute_price_factor(date.today(), city)

    results = [compute_price_factor(d, city) for d in date_list]
    avg_factor = round(sum(r["factor"] for r in results) / len(results), 2)

    # 合并因素描述（去重保序）
    all_factors = []
    seen = set()
    for r in results:
        for f in r["factors"]:
            if f not in seen:
                all_factors.append(f)
                seen.add(f)

    # 综合标签
    label_parts = []
    if any(r["is_holiday"] for r in results):
        holiday_names = []
        for r in results:
            if r["holiday_name"] and r["holiday_name"] not in holiday_names:
                holiday_names.append(r["holiday_name"])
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
        "holiday_name": "/".join(
            sorted(set(r["holiday_name"] for r in results if r["holiday_name"]))
        ),
        "factors": all_factors,
        "label": "·".join(label_parts),
    }
