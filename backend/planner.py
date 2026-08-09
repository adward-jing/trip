"""核心规划引擎 - 多约束条件旅行路线规划"""
import math
import random
from datetime import date, timedelta
from models import (
    TripConstraints, Attraction, Hotel, GasStation,
    DayPlan, TripPlan, TransportInfo
)
from data.cities import CITIES, ATTRACTIONS
from data.hotels import HOTELS
from data.gas_stations import GAS_STATIONS
from data.city_coords import estimate_intercity_transport, get_city_coord
from data.pricing import (
    compute_price_factor, compute_avg_price_factor,
    get_trip_date_range
)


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
        return -1
    score = attr["rating"] * 10
    if preferences and attr["category"] in preferences:
        score += 20
    if attr["ticket_adult"] == 0:
        score += 5
    score += random.uniform(-3, 3)
    return score


def pick_hotel(city, remaining_budget, nights, price_factor=None):
    """根据剩余预算选酒店，价格随淡旺季浮动"""
    candidates = [h for h in HOTELS if h["city"] == city]
    mult = price_factor["factor"] if price_factor else 1.0

    affordable = []
    for h in candidates:
        adjusted_price = round(h["price_per_night"] * mult, 0)
        total_cost = adjusted_price * nights
        if total_cost <= remaining_budget * 0.4:
            affordable.append((h, adjusted_price, total_cost))

    if not affordable:
        candidates.sort(key=lambda h: h["price_per_night"])
        h = candidates[0]
        adjusted_price = round(h["price_per_night"] * mult, 0)
        return h, adjusted_price, adjusted_price * nights

    affordable.sort(key=lambda x: x[0]["rating"], reverse=True)
    return affordable[0][0], affordable[0][1], affordable[0][2]


def pick_gas_stations(city, route_points):
    """沿路选择加油站"""
    stations = [g for g in GAS_STATIONS if g["city"] == city]
    if not stations:
        return []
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


def estimate_local_transport(num_attractions, num_adults, num_children):
    """估算市内交通费（不租车时：打车/地铁/公交混合）

    规则：
      - 每个景点往返约 40 元打车（基础）
      - 每人每天公交/地铁约 15 元
      - 有儿童时略减（可能共享打车）
    """
    taxi_per_attraction = 40  # 单程~20元，往返~40元
    transit_per_person = 15   # 每人每天地铁/公交
    total_travelers = num_adults + num_children
    cost = taxi_per_attraction * max(num_attractions, 1) + transit_per_person * total_travelers
    return round(cost, 2)


def estimate_meals(num_adults, num_children, day):
    """估算每日餐费"""
    adult_meal = 60
    child_meal = 35
    meals_per_day = 3
    cost = (num_adults * adult_meal + num_children * child_meal) * meals_per_day
    return round(cost, 2)


def plan_trip(constraints: TripConstraints) -> TripPlan:
    """主规划函数"""
    city = constraints.destination
    days = constraints.days
    budget = constraints.budget
    preferences = constraints.preferences
    start_location = constraints.start_location.strip()
    need_car = constraints.need_rental_car

    # 统计人数
    num_adults = sum(1 for t in constraints.travelers if t.type == "adult")
    num_children = sum(1 for t in constraints.travelers if t.type == "child")

    # 计算旅行日期范围
    trip_dates = get_trip_date_range(constraints.start_date, days)

    # 计算整体价格系数
    avg_price_factor = compute_avg_price_factor(trip_dates, city)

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

    # ---- 城际交通费用 ----
    transport_info = None
    transport_total = 0
    if start_location and start_location != city:
        transport_info = estimate_intercity_transport(
            start_location, city, num_adults, num_children,
            price_factor=avg_price_factor
        )
        transport_total = transport_info["total_cost"]

    # ---- 预算分配 ----
    remaining_after_transport = budget - transport_total
    if remaining_after_transport <= 0:
        return TripPlan(
            destination=city,
            summary={"total_cost": transport_total, "budget": budget, "remaining": budget - transport_total,
                     "days": days, "travelers": num_adults + num_children,
                     "num_adults": num_adults, "num_children": num_children,
                     "hotel_total": 0, "ticket_total": 0, "fuel_total": 0, "meals_total": 0,
                     "transport_total": round(transport_total, 2), "reserve": 0},
            days=[],
            route_coordinates=[],
            transport=transport_info,
            price_factor=avg_price_factor,
            warnings=[f"⚠️ 仅城际交通费用 {transport_total} 元就已超出总预算 {budget} 元，请增加预算或更换近距离目的地"]
        )

    hotel_budget = remaining_after_transport * 0.33
    ticket_budget = remaining_after_transport * 0.20
    meals_budget = remaining_after_transport * 0.20
    if need_car:
        fuel_budget = remaining_after_transport * 0.15
    else:
        fuel_budget = 0  # 不租车，无油费
    local_transport_budget = remaining_after_transport * 0.15 if not need_car else 0
    reserve_budget = remaining_after_transport * 0.10

    # 选酒店
    nights = days - 1
    hotel, hotel_adjusted_price, hotel_total = pick_hotel(
        city, remaining_after_transport, nights, avg_price_factor
    )

    # ---- 每日行程规划 ----
    visited_ids = set()
    day_plans = []
    all_route_coords = []
    warnings = []

    total_ticket_cost = 0
    total_fuel_cost = 0
    total_local_transport_cost = 0
    total_meals_cost = 0

    city_center = CITIES.get(city, {"lat": 0, "lng": 0})
    weekday_names = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

    # 景点总数 vs 需求量预估
    total_attractions = len(city_attractions)
    estimated_needed = days * 2  # 每天约 2 个景点
    if total_attractions < estimated_needed:
        warnings.append(
            f"📍 {city}目前有 {total_attractions} 个景点，{days} 天行程约需 {estimated_needed} 个，"
            f"部分日程将安排自由活动或重游推荐景点"
        )

    for day_num in range(1, days + 1):
        trip_date = trip_dates[day_num - 1] if day_num <= len(trip_dates) else date.today()
        date_str = trip_date.isoformat()
        weekday = weekday_names[trip_date.weekday()]
        day_price_factor = compute_price_factor(trip_date, city)

        # 尝试选未去过的景点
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

        # ---- 兜底策略：景点耗尽 ----
        is_free_day = False
        day_note = ""

        if not candidates:
            # 景点全部去过了，按评分选 top 景点重游
            reranked = sorted(city_attractions, key=lambda a: a.rating, reverse=True)
            # 偏好优先
            if preferences:
                reranked.sort(
                    key=lambda a: (a.category in preferences, a.rating),
                    reverse=True
                )
            candidates = [(reranked[0], 0)]  # score=0 标记为重游
            is_free_day = True
            day_note = f"📰 {city}的景点已游遍，今日推荐重游「{reranked[0].name}」或自由探索城市、品尝当地美食"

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
            if not is_free_day:
                visited_ids.add(attr.id)

        # 如果连兜底景点都因时间不够没选上，强制选 1 个评分最高的
        if not day_attractions and city_attractions:
            best = max(city_attractions, key=lambda a: a.rating)
            day_attractions.append(best)
            day_ticket_cost = best.ticket_adult * num_adults + best.ticket_child * num_children
            is_free_day = True
            day_note = f"📰 今日推荐游览「{best.name}」或自由活动"

        # 计算路线距离
        route_points = []
        if day_attractions:
            route_points.append([city_center["lat"], city_center["lng"]])
            for attr in day_attractions:
                route_points.append([attr.lat, attr.lng])
            route_points.append([city_center["lat"], city_center["lng"]])

        driving_km = 0
        for i in range(len(route_points) - 1):
            driving_km += haversine_km(
                route_points[i][0], route_points[i][1],
                route_points[i+1][0], route_points[i+1][1]
            )
        driving_km = round(driving_km, 1)

        if need_car:
            fuel_cost = compute_fuel_cost(driving_km, constraints.fuel_price)
            local_transport_cost = 0
            gas_stations = pick_gas_stations(city, route_points)
        else:
            fuel_cost = 0
            local_transport_cost = estimate_local_transport(len(day_attractions), num_adults, num_children)
            gas_stations = []

        meals_cost = estimate_meals(num_adults, num_children, day_num)

        # 时间段分配
        time_slots = ["09:00-12:00", "13:30-16:00", "16:30-18:30"]
        attractions_with_time = []
        for i, attr in enumerate(day_attractions):
            ticket = attr.ticket_adult * num_adults + attr.ticket_child * num_children
            attractions_with_time.append({
                "attraction": attr.model_dump(),
                "time_slot": time_slots[i] if i < len(time_slots) else "自由活动",
                "estimated_cost": ticket,
                "is_rerun": is_free_day,  # 标记是否为重游
            })

        # 城际交通费用分摊
        day_transport_cost = 0
        day_transport_info = None
        if transport_info and transport_info["total_cost"] > 0:
            half_transport = round(transport_info["total_cost"] / 2, 2)
            if days == 1:
                day_transport_cost = transport_info["total_cost"]
                day_transport_info = {
                    **transport_info,
                    "description": f"往返: {transport_info['description']}",
                }
            elif day_num == 1:
                day_transport_cost = half_transport
                day_transport_info = {
                    **transport_info,
                    "total_cost": half_transport,
                    "description": f"去程: {transport_info['description']}",
                }
            elif day_num == days:
                day_transport_cost = half_transport
                # 返程方向反转：from_city/to_city 互换
                return_from = transport_info["to_city"]
                return_to = transport_info["from_city"]
                # 重建 description 中的城市方向
                orig_from = transport_info["from_city"]
                orig_to = transport_info["to_city"]
                return_desc = transport_info["description"]
                return_desc = return_desc.replace(orig_from, "\x00")
                return_desc = return_desc.replace(orig_to, orig_from)
                return_desc = return_desc.replace("\x00", orig_to)
                day_transport_info = {
                    **transport_info,
                    "from_city": return_from,
                    "to_city": return_to,
                    "total_cost": half_transport,
                    "description": f"返程: {return_desc}",
                }

        daily_total = day_ticket_cost + fuel_cost + local_transport_cost + meals_cost + day_transport_cost
        if day_num <= nights:
            daily_total += hotel_adjusted_price

        day_label = f"{date_str} {weekday}"
        if day_price_factor["is_holiday"]:
            day_label += f" · {day_price_factor['holiday_name']}"

        day_plan = DayPlan(
            day=day_num,
            date=day_label,
            attractions=attractions_with_time,
            hotel={
                "hotel": hotel,
                "cost": hotel_adjusted_price,
                "original_price": hotel["price_per_night"],
                "price_adjusted": hotel_adjusted_price != hotel["price_per_night"],
            } if day_num <= nights else None,
            gas_stations=[{"station": g, "reason": f"Day {day_num} 路线加油点"} for g in gas_stations],
            driving_km=driving_km,
            fuel_cost=fuel_cost,
            local_transport_cost=local_transport_cost,
            ticket_cost=day_ticket_cost,
            hotel_cost=hotel_adjusted_price if day_num <= nights else 0,
            meals_cost=meals_cost,
            transport_cost=day_transport_cost,
            transport_info=day_transport_info,
            price_factor=day_price_factor,
            is_free_day=is_free_day,
            day_note=day_note,
            daily_total=round(daily_total, 2),
        )
        day_plans.append(day_plan)
        all_route_coords.extend(route_points)

        total_ticket_cost += day_ticket_cost
        total_fuel_cost += fuel_cost
        total_local_transport_cost += local_transport_cost
        total_meals_cost += meals_cost

    # 汇总
    total_cost = round(hotel_total + total_ticket_cost + total_fuel_cost + total_local_transport_cost + total_meals_cost + transport_total, 2)
    remaining = round(budget - total_cost, 2)

    if remaining < 0:
        warnings.append(f"⚠️ 预算超支 {abs(remaining)} 元，建议调整行程或增加预算")
    elif remaining < budget * 0.1:
        warnings.append("剩余预算较少，注意控制开支")
    else:
        warnings.append(f"预算充足，剩余 {remaining} 元可用于购物或备用")

    if need_car and total_fuel_cost > fuel_budget:
        warnings.append(f"油费 {total_fuel_cost} 元超出油费预算 {fuel_budget:.0f} 元")
    if not need_car and total_local_transport_cost > local_transport_budget:
        warnings.append(f"市内交通 {total_local_transport_cost} 元超出交通预算 {local_transport_budget:.0f} 元")

    if total_ticket_cost > ticket_budget:
        warnings.append(f"门票 {total_ticket_cost} 元超出门票预算 {ticket_budget:.0f} 元，可考虑增加免费景点")

    if transport_total > 0 and transport_total > budget * 0.4:
        warnings.append(f"城际交通费用 {transport_total} 元占预算比例较高（{transport_total/budget*100:.0f}%），可考虑更换近距离目的地")

    mult = avg_price_factor["factor"]
    if mult > 1.2:
        warnings.append(f"📅 当前为{avg_price_factor['label']}，交通及酒店价格上浮约{(mult-1)*100:.0f}%，错峰出行可节省开支")
    elif mult < 0.95:
        warnings.append(f"📅 当前为{avg_price_factor['label']}，交通及酒店价格下调约{(1-mult)*100:.0f}%，是出行好时机")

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
        "local_transport_total": round(total_local_transport_cost, 2),
        "meals_total": round(total_meals_cost, 2),
        "transport_total": round(transport_total, 2),
        "reserve": round(reserve_budget, 2),
    }

    return TripPlan(
        destination=city,
        summary=summary,
        days=day_plans,
        route_coordinates=all_route_coords,
        transport=transport_info,
        price_factor=avg_price_factor,
        warnings=warnings,
    )
