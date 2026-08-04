"""FastAPI 入口 - 旅行规划服务"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from models import TripConstraints, TripPlan
from planner import plan_trip
from data.cities import CITIES

app = FastAPI(title="Trip Planner API", description="多约束条件旅行规划服务", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/cities")
def get_cities():
    """获取支持的城市列表"""
    return [
        {"name": name, "lat": info["lat"], "lng": info["lng"], "description": info["description"]}
        for name, info in CITIES.items()
    ]

@app.post("/api/plan", response_model=TripPlan)
def create_plan(constraints: TripConstraints):
    """根据约束条件生成旅行计划"""
    if constraints.destination not in CITIES:
        raise HTTPException(status_code=400, detail=f"暂不支持「{constraints.destination}」，请选择：{', '.join(CITIES.keys())}")
    result = plan_trip(constraints)
    return result

@app.get("/api/health")
def health():
    return {"status": "ok"}

# 挂载前端静态文件
frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/", StaticFiles(directory=str(frontend_path), html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
