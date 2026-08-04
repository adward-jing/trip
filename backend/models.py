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
    transport: str = Field(default="driving", description="交通方式: driving/public/transit")
    preferences: list[str] = Field(default=[], description="偏好类型: nature/history/food/amusement/relaxation")
    vehicle_range_km: float = Field(default=400, description="满油续航里程（km）")
    fuel_tank_capacity: float = Field(default=50, description="油箱容量（L）")
    fuel_price: float = Field(default=8.0, description="油价（元/L）")


class Attraction(BaseModel):
    """景点"""
    id: str
    name: str
    city: str
    category: str  # nature/history/food/amusement/relaxation
    ticket_adult: float = 0
    ticket_child: float = 0
    suggested_hours: float = 2  # 建议游玩时长（小时）
    rating: float = 4.0  # 评分 1-5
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
    price: float = 8.0  # 油价（元/L）
    lat: float
    lng: float
    address: str = ""


class DayPlan(BaseModel):
    """单日行程"""
    day: int
    attractions: list[dict]  # [{attraction: Attraction, time_slot: str, estimated_cost: float}]
    hotel: Optional[dict] = None  # {hotel: Hotel, cost: float}
    gas_stations: list[dict] = []  # [{station: GasStation, reason: str}]
    driving_km: float = 0
    fuel_cost: float = 0
    ticket_cost: float = 0
    hotel_cost: float = 0
    meals_cost: float = 0
    daily_total: float = 0


class TripPlan(BaseModel):
    """完整旅行计划"""
    destination: str
    summary: dict  # {total_cost, budget, remaining, days, travelers}
    days: list[DayPlan]
    route_coordinates: list[list[float]]  # [[lat, lng], ...] 用于地图绘制
    warnings: list[str] = []
