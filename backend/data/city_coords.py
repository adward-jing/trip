"""全国主要城市坐标及城际交通费用估算"""

# 全国主要城市坐标 (lat, lng)
CITY_COORDS = {
    # 直辖市
    "北京": (39.9042, 116.4074),
    "上海": (31.2304, 121.4737),
    "天津": (39.3434, 117.3616),
    "重庆": (29.5630, 106.5516),
    # 华东
    "杭州": (30.2741, 120.1551),
    "南京": (32.0603, 118.7969),
    "苏州": (31.2989, 120.5853),
    "合肥": (31.8206, 117.2272),
    "济南": (36.6512, 117.1201),
    "青岛": (36.0671, 120.3826),
    "宁波": (29.8683, 121.5440),
    "厦门": (24.4798, 118.0894),
    "福州": (26.0745, 119.2965),
    # 华南
    "广州": (23.1291, 113.2644),
    "深圳": (22.5431, 114.0579),
    "珠海": (22.2710, 113.5767),
    "三亚": (18.2528, 109.5119),
    "海口": (20.0440, 110.1990),
    "南宁": (22.8170, 108.3669),
    # 华中
    "武汉": (30.5928, 114.3055),
    "长沙": (28.2282, 112.9388),
    "郑州": (34.7466, 113.6253),
    "洛阳": (34.6197, 112.4540),
    # 华北
    "石家庄": (38.0428, 114.5149),
    "太原": (37.8706, 112.5489),
    "呼和浩特": (40.8426, 111.7511),
    # 东北
    "沈阳": (41.8057, 123.4315),
    "大连": (38.9140, 121.6147),
    "长春": (43.8171, 125.3235),
    "哈尔滨": (45.8038, 126.5350),
    # 西南
    "成都": (30.5728, 104.0668),
    "昆明": (24.8801, 102.8329),
    "贵阳": (26.6470, 106.6302),
    "拉萨": (29.6500, 91.1409),
    # 西北
    "西安": (34.3416, 108.9398),
    "兰州": (36.0611, 103.8343),
    "银川": (38.4872, 106.2309),
    "西宁": (36.6171, 101.7782),
    "乌鲁木齐": (43.8256, 87.6168),
    # 其他热门旅游城市
    "桂林": (25.2736, 110.2907),
    "丽江": (26.8721, 100.2263),
    "大理": (25.6065, 100.2679),
    "黄山": (29.7147, 118.3375),
    "张家界": (29.1170, 110.4793),
    "西双版纳": (22.0074, 100.7974),
}


def get_city_coord(city: str):
    """获取城市坐标，返回 (lat, lng) 或 None"""
    return CITY_COORDS.get(city)


def estimate_intercity_transport(from_city: str, to_city: str, num_adults: int, num_children: int,
                                  price_factor: dict = None):
    """估算城际交通费用（机票/高铁）

    Args:
        price_factor: 淡旺季价格系数 dict，来自 pricing.compute_price_factor()
                      如果提供，交通票价会乘以系数
    """
    from_coord = get_city_coord(from_city)
    to_coord = get_city_coord(to_city)

    if not from_coord or not to_coord:
        return {
            "from_city": from_city,
            "to_city": to_city,
            "type": "unknown",
            "type_label": "未知",
            "distance_km": 0,
            "adult_price": 0,
            "child_price": 0,
            "total_cost": 0,
            "duration_hours": 0,
            "description": f"暂无「{from_city}」到「{to_city}」的交通数据",
            "round_trip": True,
            "price_factor": price_factor,
        }

    import math
    R = 6371.0
    lat1, lng1 = from_coord
    lat2, lng2 = to_coord
    lat1_r, lat2_r = math.radians(lat1), math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = math.sin(dlat/2)**2 + math.cos(lat1_r)*math.cos(lat2_r)*math.sin(dlng/2)**2
    distance = R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

    # 价格系数
    mult = price_factor["factor"] if price_factor else 1.0

    # 按距离选择交通方式
    if distance > 800:
        # 飞机：基础票价 = 距离 * 0.6 + 机建燃油50元
        base_price = distance * 0.6 + 50
        # 机建燃油费不随淡旺季浮动，只有票价部分浮动
        fuel_surcharge = 50
        ticket_part = (base_price - fuel_surcharge) * mult + fuel_surcharge
        adult_price = round(ticket_part, 0)
        child_price = round(ticket_part * 0.5, 0)
        transport_type = "flight"
        type_label = "飞机"
        duration = round(distance / 800, 1)
        description = f"{from_city} ✈ {to_city}，约 {duration} 小时"
    else:
        # 高铁：二等座票价 ≈ 距离 * 0.45
        base_price = distance * 0.45
        adult_price = round(base_price * mult, 0)
        child_price = round(base_price * mult * 0.5, 0)
        transport_type = "high_speed_rail"
        type_label = "高铁"
        duration = round(distance / 250, 1)
        description = f"{from_city} 🚄 {to_city}，约 {duration} 小时"

    # 往返费用
    total_cost = (adult_price * num_adults + child_price * num_children) * 2

    # 在描述中加上价格系数说明
    if mult != 1.0 and price_factor:
        direction = "上浮" if mult > 1.0 else "下调"
        pct = round((mult - 1.0) * 100)
        description += f"（{price_factor['label']}，票价{direction}{abs(pct)}%）"

    return {
        "from_city": from_city,
        "to_city": to_city,
        "type": transport_type,
        "type_label": type_label,
        "distance_km": round(distance, 0),
        "adult_price": adult_price,
        "child_price": child_price,
        "total_cost": round(total_cost, 2),
        "duration_hours": duration,
        "description": description,
        "round_trip": True,
        "price_factor": price_factor,
    }
