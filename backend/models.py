"""数据模型定义"""
from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class TravelerType(str, Enum):
    ADULT = "adult"
    CHILD = "child"


class Traveler(BaseModel):
    type: TravelerType
    age: Optional[int] = None


class TripConstraints(BaseModel):
    """旅行约束条件"""
    travelers: list[Traveler] = Field(..., description="出行人员列表")
    budget: float = Field(..., description="总预算（元）")
    days: int = Field(..., ge=1, description="旅行天数")
    destination: str = Field(..., description="目的地城市")
    start_location: str = Field(default="", description="出发地")
    start_date: str = Field(default="", description="出发日期 (YYYY-MM-DD)")
    transport: str = Field(default="driving", description="交通方式")
    preferences: list[str] = Field(default=[], description="偏好类型")
    vehicle_range_km: float = Field(default=400, description="满油续航里程（km）")
    fuel_tank_capacity: float = Field(default=50, description="油箱容量（L）")
    fuel_price: float = Field(default=8.0, description="油价（元/L）")
    need_rental_car: bool = Field(default=True, description="是否在目的地租车")


class Attraction(BaseModel):
    """景点"""
    id: str
    name: str
    city: str
    category: str
    ticket_adult: float = 0
    ticket_child: float = 0
    suggested_hours: float = 2
    rating: float = 4.0
    lat: float
    lng: float
    description: str = ""


class Hotel(BaseModel):
    """酒店"""
    id: str
    name: str
    city: str
    price_per_night: float
    rating: float = 4.0
    lat: float
    lng: float
    address: str = ""


class GasStation(BaseModel):
    """加油站"""
    id: str
    name: str
    city: str
    price: float = 8.0
    lat: float
    lng: float
    address: str = ""


class TransportInfo(BaseModel):
    """城际交通信息"""
    from_city: str = ""
    to_city: str = ""
    type: str = "unknown"
    type_label: str = "未知"
    distance_km: float = 0
    adult_price: float = 0
    child_price: float = 0
    total_cost: float = 0
    duration_hours: float = 0
    description: str = ""
    round_trip: bool = True
    price_factor: Optional[dict] = None


class DayPlan(BaseModel):
    """单日行程"""
    day: int
    date: str = ""
    attractions: list[dict]
    hotel: Optional[dict] = None
    gas_stations: list[dict] = []
    driving_km: float = 0
    fuel_cost: float = 0
    local_transport_cost: float = 0       # 市内交通费（不租车时：打车/地铁/公交）
    ticket_cost: float = 0
    hotel_cost: float = 0
    meals_cost: float = 0
    transport_cost: float = 0
    transport_info: Optional[dict] = None
    price_factor: Optional[dict] = None
    is_free_day: bool = False          # 是否为自由活动日（景点耗尽时的兜底）
    day_note: str = ""                 # 当日备注/提示
    daily_total: float = 0


class TripPlan(BaseModel):
    """完整旅行计划"""
    destination: str
    summary: dict
    days: list[DayPlan]
    route_coordinates: list[list[float]]
    transport: Optional[dict] = None
    price_factor: Optional[dict] = None
    warnings: list[str] = []
