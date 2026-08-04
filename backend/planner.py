"""核心规划引擎 - 多约束条件旅行路线规划"""
import math
import random
from models import (
    TripConstraints, Attraction, Hotel, GasStation,
    DayPlan, TripPlan
)
from data.cities import CITIES, ATTRACTIONS
from data.hotels import HOTELS
from data.gas_stations import GAS_STATIONS


def haversine_km(lat1, lng1, lat2, lng2):
    """计算两点间球面距离（km）"""
    R = 6371.0
    lat1_r, lat2_r = math.radians(lat1), math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = math.sin(dlat/2)**2 + math.cos(lat1_r)*math.cos(lat2_r)*math.sin(dlng/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))


def score_attraction(attr, preferences, visited_ids):
    """对景点评分：偏好匹配 + 评分 + 多样性"""
    if attr["id"] in visited_ids:
        return -1  # 已去过，跳过

    score = attr["rating"] * 10  # 基础评分

    # 偏好加分
    if preferences and attr["category"] in preferences:
        score += 20

    # 免费景点微加分（性价比）
    if attr["ticket_adult"] == 0:
        score += 5

    # 随机扰动避免每次完全一样
    score += random.uniform(-3, 3)
    return score


def pick_hotel(city, remaining_budget, nights):
    """根据剩余预算选酒店"""
    candidates = [h for h in HOTELS if h["city"] == city]
    affordable = []
    for h in candidates:
        total_cost = h["price_per_night"] * nights
        if total_cost <= remaining_budget * 0.4:  # 酒店不超过剩余预算40%
            affordable.append((h, total_cost))
    if not affordable:
        # 选最便宜的
        candidates.sort(key=lambda h: h["price_per_night"])
        h = candidates[0]
        return h, h["price_per_night"] * nights
    # 在可承受范围内选评分最高的
    affordable.sort(key=lambda x: x[0]["rating"], reverse=True)
    return affordable[0][0], affordable[0][1]


def pick_gas_stations(city, route_points):
    """沿路选择加油站（简化：选城市内离路线中点最近的）"""
    stations = [g for g in GAS_STATIONS if g["city"] == city]
    if not stations:
        return []

    # 每天选1个加油站
    chosen = []
    if route_points:
        mid = route_points[len(route_points)//2]
        stations.sort(key=lambda g: haversine_km(mid[0], mid[1], g["lat"], g["lng"]))
        chosen.append(stations[0])
    else:
        chosen.append(stations[0])
    return chosen


def compute_fuel_cost(distance_km, fuel_price, consumption_per_100km=8.0):
    """计算油费"""
    liters = distance_km / 100 * consumption_per_100km
    return round(liters * fuel_price, 2)


def estimate_meals(num_adults, num_children, day):
    """估算每日餐费"""
    adult_meal = 60  # 成人每餐约60元
    child_meal = 35  # 儿童每餐约35元
    meals_per_day = 3
    cost = (num_adults * adult_meal + num_children * child_meal) * meals_per_day
    return round(cost, 2)


def plan_trip(constraints: TripConstraints) -> TripPlan:
    """主规划函数"""
    city = constraints.destination
    days = constraints.days
    budget = constraints.budget
    preferences = constraints.preferences

    # 统计人数
    num_adults = sum(1 for t in constraints.travelers if t.type == "adult")
    num_children = sum(1 for t in constraints.travelers if t.type == "child")

    # 筛选目的地城市的景点
    city_attractions = [Attraction(**a) for a in ATTRACTIONS if a["city"] == city]
    if not city_attractions:
        return TripPlan(
            destination=city,
            summary={"total_cost": 0, "budget": budget, "remaining": budget,
                     "days": days, "travelers": num_adults + num_children},
            days=[],
            route_coordinates=[],
            warnings=[f"暂无「{city}」的景点数据，请选择：杭州、成都、苏州、南京"]
        )

    # ---- 预算分配 ----
    # 酒店：总预算的 30%-35%
    hotel_budget = budget * 0.33
    # 门票：总预算的 20%
    ticket_budget = budget * 0.20
    # 餐饮：总预算的 20%
    meals_budget = budget * 0.20
    # 油费：总预算的 15%
    fuel_budget = budget * 0.15
    # 备用金：10%
    reserve_budget = budget * 0.10

    # 选酒店
    nights = days - 1  # 3天2晚
    hotel, hotel_total = pick_hotel(city, budget, nights)

    # ---- 每日行程规划 ----
    visited_ids = set()
    day_plans = []
    all_route_coords = []
    warnings = []

    total_ticket_cost = 0
    total_fuel_cost = 0
    total_meals_cost = 0

    city_center = CITIES.get(city, {"lat": 0, "lng": 0})

    for day_num in range(1, days + 1):
        # 每天选2-3个景点
        candidates = []
        for attr in city_attractions:
            s = score_attraction(
                {"id": attr.id, "category": attr.category,
                 "rating": attr.rating, "ticket_adult": attr.ticket_adult},
                preferences, visited_ids
            )
            if s > 0:
                candidates.append((attr, s))

        candidates.sort(key=lambda x: x[1], reverse=True)

        # 每天选2-3个景点，总时间不超过8小时
        day_attractions = []
        day_hours = 0
        day_ticket_cost = 0
        max_attractions = min(3, len(candidates))

        for attr, _ in candidates:
            if len(day_attractions) >= max_attractions:
                break
            if day_hours + attr.suggested_hours > 8:
                continue
            day_attractions.append(attr)
            day_hours += attr.suggested_hours
            ticket = attr.ticket_adult * num_adults + attr.ticket_child * num_children
            day_ticket_cost += ticket
            visited_ids.add(attr.id)

        # 计算当天路线距离（景点之间）
        route_points = []
        if day_attractions:
            route_points.append([city_center["lat"], city_center["lng"]])
            for attr in day_attractions:
                route_points.append([attr.lat, attr.lng])
            route_points.append([city_center["lat"], city_center["lng"]])

        # 计算驾车距离
        driving_km = 0
        for i in range(len(route_points) - 1):
            driving_km += haversine_km(
                route_points[i][0], route_points[i][1],
                route_points[i+1][0], route_points[i+1][1]
            )
        driving_km = round(driving_km, 1)

        # 油费
        fuel_cost = compute_fuel_cost(driving_km, constraints.fuel_price)

        # 餐费
        meals_cost = estimate_meals(num_adults, num_children, day_num)

        # 加油站
        gas_stations = pick_gas_stations(city, route_points)

        # 时间段分配
        time_slots = ["09:00-12:00", "13:30-16:00", "16:30-18:30"]
        attractions_with_time = []
        for i, attr in enumerate(day_attractions):
            ticket = attr.ticket_adult * num_adults + attr.ticket_child * num_children
            attractions_with_time.append({
                "attraction": attr.model_dump(),
                "time_slot": time_slots[i] if i < len(time_slots) else "自由活动",
                "estimated_cost": ticket,
            })

        daily_total = day_ticket_cost + fuel_cost + meals_cost
        if day_num <= nights:
            daily_total += hotel["price_per_night"]

        day_plan = DayPlan(
            day=day_num,
            attractions=attractions_with_time,
            hotel={"hotel": hotel, "cost": hotel["price_per_night"]} if day_num <= nights else None,
            gas_stations=[{"station": g, "reason": f"Day {day_num} 路线加油点"} for g in gas_stations],
            driving_km=driving_km,
            fuel_cost=fuel_cost,
            ticket_cost=day_ticket_cost,
            hotel_cost=hotel["price_per_night"] if day_num <= nights else 0,
            meals_cost=meals_cost,
            daily_total=round(daily_total, 2),
        )
        day_plans.append(day_plan)
        all_route_coords.extend(route_points)

        total_ticket_cost += day_ticket_cost
        total_fuel_cost += fuel_cost
        total_meals_cost += meals_cost

    # 汇总
    total_cost = round(hotel_total + total_ticket_cost + total_fuel_cost + total_meals_cost, 2)
    remaining = round(budget - total_cost, 2)

    if remaining < 0:
        warnings.append(f"⚠️ 预算超支 {abs(remaining)} 元，建议调整行程或增加预算")
    elif remaining < budget * 0.1:
        warnings.append("剩余预算较少，注意控制开支")
    else:
        warnings.append(f"预算充足，剩余 {remaining} 元可用于购物或备用")

    # 油费超预算检查
    if total_fuel_cost > fuel_budget:
        warnings.append(f"油费 {total_fuel_cost} 元超出油费预算 {fuel_budget:.0f} 元")

    # 门票超预算检查
    if total_ticket_cost > ticket_budget:
        warnings.append(f"门票 {total_ticket_cost} 元超出门票预算 {ticket_budget:.0f} 元，可考虑增加免费景点")

    summary = {
        "total_cost": total_cost,
        "budget": budget,
        "remaining": remaining,
        "days": days,
        "travelers": num_adults + num_children,
        "num_adults": num_adults,
        "num_children": num_children,
        "hotel_total": round(hotel_total, 2),
        "ticket_total": round(total_ticket_cost, 2),
        "fuel_total": round(total_fuel_cost, 2),
        "meals_total": round(total_meals_cost, 2),
        "reserve": round(reserve_budget, 2),
    }

    return TripPlan(
        destination=city,
        summary=summary,
        days=day_plans,
        route_coordinates=all_route_coords,
        warnings=warnings,
    )
