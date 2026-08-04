# 🌍 Trip Planner - 多约束条件旅行规划器

输入约束条件（人数、预算、天数、目的地、偏好），自动生成最优旅行路线，包含景点安排、酒店推荐、加油站规划和预算明细。

## ✨ 功能

- **多约束输入**：人数/人群类型、总预算、天数、目的地、偏好类型
- **智能景点推荐**：按偏好匹配 + 评分 + 性价比排序
- **每日行程安排**：时间段分配、游玩时长、门票费用计算
- **酒店推荐**：根据预算自动选性价比最高的酒店
- **加油站规划**：沿路线推荐加油站
- **预算分配**：酒店/门票/油费/餐饮/备用金分类预算，超支预警
- **地图可视化**：Leaflet 地图绘制路线、标记景点/酒店/加油站

## 🚀 快速启动

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

浏览器打开 http://localhost:8000

## 📂 项目结构

```
trip-planner/
├── backend/
│   ├── main.py              # FastAPI 入口
│   ├── models.py            # 数据模型
│   ├── planner.py           # 核心规划引擎
│   ├── requirements.txt
│   └── data/
│       ├── cities.py        # 城市景点数据
│       ├── hotels.py        # 酒店数据
│       └── gas_stations.py  # 加油站数据
├── frontend/
│   ├── index.html           # 主页面
│   ├── style.css            # 样式
│   └── app.js               # 交互逻辑 + 地图
└── README.md
```

## 🏙️ 支持城市

杭州、成都、苏州、南京

## 📝 API

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/cities` | GET | 获取支持的城市列表 |
| `/api/plan` | POST | 生成旅行计划 |
| `/api/health` | GET | 健康检查 |
```
