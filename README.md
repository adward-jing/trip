# 🌍 Trip Planner - 多约束条件旅行规划器

输入约束条件（人数、预算、天数、目的地、出发地、日期、偏好），自动生成最优旅行路线，包含景点安排、酒店推荐、加油站规划、城际交通费用估算和预算明细。

## ✨ 功能

- **多约束输入**：人数/人群类型（成人/儿童）、总预算、天数、目的地、出发地、出发日期、偏好类型、油价
- **智能景点推荐**：按偏好匹配 + 评分 + 性价比排序
- **每日行程安排**：时间段分配、游玩时长、门票费用计算
- **酒店推荐**：根据预算自动选性价比最高的酒店
- **加油站规划**：沿路线推荐加油站
- **城际交通费用估算**：根据出发地与目的地距离自动选择飞机/高铁，计算往返票价（成人/儿童分价）
- **淡旺季定价引擎**：根据旅行日期和城市自动计算价格系数，酒店及交通票价随淡旺季、暑假、周末、法定节假日浮动
- **可自定义定价配置**：通过 `pricing_config.yaml` 自定义淡旺季月份、节假日日期、价格系数等
- **预算分配**：交通/酒店/门票/油费/餐饮/备用金分类预算，超支预警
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
│   ├── main.py                      # FastAPI 入口
│   ├── models.py                    # 数据模型（约束/景点/酒店/行程/交通等）
│   ├── planner.py                   # 核心规划引擎
│   ├── requirements.txt
│   └── data/
│       ├── cities.py                # 城市景点数据
│       ├── hotels.py                # 酒店数据
│       ├── gas_stations.py           # 加油站数据
│       ├── city_coords.py            # 全国主要城市坐标 + 城际交通费用估算
│       ├── pricing.py                # 淡旺季/节假日/周末定价引擎
│       └── pricing_config.yaml       # 定价配置（价格系数、节假日、城市淡旺季）
├── frontend/
│   ├── index.html                   # 主页面
│   ├── style.css                    # 样式
│   └── app.js                       # 交互逻辑 + 地图
└── README.md
```

## 🏙️ 支持城市

杭州、成都、苏州、南京、北京、上海、西安、重庆、广州、三亚、厦门、桂林、昆明、哈尔滨、长沙、青岛

> 城际交通估算支持全国 40+ 主要城市坐标（见 `city_coords.py`），可从任意城市出发。

## 💰 定价引擎说明

价格系数规则（数据来自 `pricing_config.yaml`，可自定义覆盖）：

| 因素 | 系数 | 说明 |
|------|------|------|
| 旺季 | ×1.35 | 城市特定月份（旅游高峰） |
| 淡季 | ×0.80 | 城市特定月份（旅游低谷） |
| 暑假 | ×1.15 | 7-8 月（可配置） |
| 周末 | ×1.12 | 代码判断，基于公历 |
| 法定节假日 | ×1.60 | 配置文件指定具体日期 |
| 系数上限 | ×2.5 | 防止价格过高 |

配置优先级：
1. 运行目录下的 `pricing_config.yaml`（用户自定义，可覆盖）
2. `backend/data/pricing_config.yaml`（默认配置）

## 📝 API

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/cities` | GET | 获取支持的城市列表 |
| `/api/plan` | POST | 生成旅行计划 |
| `/api/health` | GET | 健康检查 |

### `/api/plan` 请求参数

```json
{
  "travelers": [
    {"type": "adult"},
    {"type": "child", "age": 8}
  ],
  "budget": 5000,
  "days": 3,
  "destination": "杭州",
  "start_location": "北京",
  "start_date": "2026-08-10",
  "preferences": ["nature", "food"],
  "fuel_price": 8.0
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `travelers` | list | ✅ | 出行人员列表（adult/child） |
| `budget` | float | ✅ | 总预算（元） |
| `days` | int | ✅ | 旅行天数 |
| `destination` | str | ✅ | 目的地城市 |
| `start_location` | str | | 出发地（用于城际交通费用估算） |
| `start_date` | str | | 出发日期 YYYY-MM-DD（用于淡旺季定价） |
| `preferences` | list | | 偏好类型（nature/food/history/amusement/relaxation） |
| `fuel_price` | float | | 油价（元/L），默认 8.0 |
