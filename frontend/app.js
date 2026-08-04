// 旅行规划器前端逻辑
let mapInstance = null;

// 默认出发日期为今天
function setDefaultDate() {
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('startDate').value = today;
}

// 加载城市列表
async function loadCities() {
    const resp = await fetch('/api/cities');
    const cities = await resp.json();
    const select = document.getElementById('destination');
    cities.forEach(c => {
        const opt = document.createElement('option');
        opt.value = c.name;
        opt.textContent = `${c.name} - ${c.description}`;
        select.appendChild(opt);
    });
}

// 生成旅行计划
async function generatePlan() {
    const preferences = Array.from(document.querySelectorAll('.checkbox-group input:checked'))
        .map(cb => cb.value);

    const numAdults = parseInt(document.getElementById('numAdults').value);
    const numChildren = parseInt(document.getElementById('numChildren').value);
    const travelers = [];
    for (let i = 0; i < numAdults; i++) travelers.push({ type: 'adult' });
    for (let i = 0; i < numChildren; i++) travelers.push({ type: 'child' });

    const payload = {
        travelers,
        budget: parseFloat(document.getElementById('budget').value),
        days: parseInt(document.getElementById('days').value),
        destination: document.getElementById('destination').value,
        start_location: document.getElementById('startLocation').value,
        start_date: document.getElementById('startDate').value,
        transport: 'driving',
        preferences,
        vehicle_range_km: 400,
        fuel_tank_capacity: parseFloat(document.getElementById('fuelTank').value),
        fuel_price: parseFloat(document.getElementById('fuelPrice').value),
        need_rental_car: document.getElementById('needRentalCar').checked,
    };

    document.getElementById('loading').style.display = 'block';
    document.getElementById('results').style.display = 'none';

    try {
        const resp = await fetch('/api/plan', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
        });
        if (!resp.ok) {
            const err = await resp.json();
            alert(`错误: ${err.detail}`);
            return;
        }
        const plan = await resp.json();
        renderPlan(plan);
    } catch (e) {
        alert(`请求失败: ${e.message}`);
    } finally {
        document.getElementById('loading').style.display = 'none';
        document.getElementById('results').style.display = 'block';
    }
}

// 渲染价格系数标签
function renderFactorBadge(pf) {
    if (!pf) return '';
    const mult = pf.factor;
    const isUp = mult > 1.05;
    const isDown = mult < 0.95;
    const cls = isUp ? 'factor-up' : (isDown ? 'factor-down' : 'factor-normal');
    const arrow = isUp ? '📈' : (isDown ? '📉' : '➖');
    const pct = Math.round(Math.abs(mult - 1) * 100);
    const desc = isUp ? `上浮${pct}%` : (isDown ? `下调${pct}%` : '无浮动');
    return `<span class="factor-badge ${cls}">${arrow} ${pf.label} · ${desc}</span>`;
}

// 渲染旅行计划
function renderPlan(plan) {
    const s = plan.summary;
    const remainingClass = s.remaining < 0 ? 'danger' : 'success';

    // 价格系数提示
    const pfPanel = document.getElementById('priceFactorPanel');
    if (plan.price_factor) {
        const pf = plan.price_factor;
        const mult = pf.factor;
        const isUp = mult > 1.05;
        const isDown = mult < 0.95;
        const bgClass = isUp ? 'pf-high' : (isDown ? 'pf-low' : 'pf-normal');

        let factorsHtml = '';
        if (pf.factors && pf.factors.length) {
            factorsHtml = pf.factors.map(f => `<span class="pf-tag">${f}</span>`).join('');
        }

        pfPanel.innerHTML = `
            <h2>📅 出行时段分析</h2>
            <div class="pf-info ${bgClass}">
                <div class="pf-label">${pf.label}</div>
                <div class="pf-mult">综合价格系数: ×${mult}</div>
                <div class="pf-factors">${factorsHtml}</div>
            </div>
        `;
        pfPanel.style.display = 'block';
    } else {
        pfPanel.style.display = 'none';
    }

    // 预算概览
    let summaryCards = `
        <div class="summary-card"><div class="label">总预算</div><div class="value">¥${s.budget}</div></div>
        <div class="summary-card"><div class="label">预计花费</div><div class="value">¥${s.total_cost}</div></div>
        <div class="summary-card ${remainingClass}"><div class="label">剩余</div><div class="value">¥${s.remaining}</div></div>
        <div class="summary-card"><div class="label">天数</div><div class="value">${s.days}天</div></div>
        <div class="summary-card"><div class="label">人数</div><div class="value">${s.travelers}人</div></div>
        <div class="summary-card"><div class="label">酒店</div><div class="value">¥${s.hotel_total}</div></div>
        <div class="summary-card"><div class="label">门票</div><div class="value">¥${s.ticket_total}</div></div>
        ${s.fuel_total > 0 ? '<div class="summary-card"><div class="label">⛽ 油费</div><div class="value">¥' + s.fuel_total + '</div></div>' : ''}
        ${s.local_transport_total > 0 ? '<div class="summary-card"><div class="label">🚕 市内交通</div><div class="value">¥' + s.local_transport_total + '</div></div>' : ''}
        <div class="summary-card"><div class="label">🍽️ 餐饮</div><div class="value">¥${s.meals_total}</div></div>
    `;
    if (s.transport_total > 0) {
        summaryCards += `<div class="summary-card"><div class="label">🚄/✈ 城际交通</div><div class="value">¥${s.transport_total}</div></div>`;
    }
    document.getElementById('summaryGrid').innerHTML = summaryCards;

    // 城际交通信息
    let transportHtml = '';
    if (plan.transport && plan.transport.total_cost > 0) {
        const t = plan.transport;
        const icon = t.type === 'flight' ? '✈️' : '🚄';
        const factorBadge = t.price_factor ? renderFactorBadge(t.price_factor) : '';
        transportHtml = `
            <div class="transport-info">
                <h3>${icon} 城际交通 - ${t.type_label}（往返） ${factorBadge}</h3>
                <div class="transport-detail">
                    <span>📍 ${t.from_city} → ${t.to_city}</span>
                    <span>📏 ${t.distance_km} km</span>
                    <span>⏱️ 约 ${t.duration_hours} 小时</span>
                    <span>👤 成人 ¥${t.adult_price}/人</span>
                    ${t.child_price > 0 ? `<span>🧒 儿童 ¥${t.child_price}/人</span>` : ''}
                    <span>💰 往返合计 ¥${t.total_cost}</span>
                </div>
            </div>
        `;
    }

    // 警告
    const warnDiv = document.getElementById('warnings');
    if (plan.warnings && plan.warnings.length) {
        warnDiv.innerHTML = plan.warnings.map(w => {
            const isDanger = w.includes('超支') || w.includes('超出');
            return `<div class="warning-item ${isDanger ? 'danger' : ''}">${w}</div>`;
        }).join('');
    } else {
        warnDiv.innerHTML = '';
    }

    // 每日行程
    const dayDiv = document.getElementById('dayPlans');
    dayDiv.innerHTML = plan.days.map(day => {
        const attractionsHtml = day.attractions.map(a => `
            <div class="attraction-item${a.is_rerun ? ' rerun-item' : ''}">
                <div class="attraction-info">
                    <div class="attraction-time">⏰ ${a.time_slot}${a.is_rerun ? ' 🔄 重游推荐' : ''}</div>
                    <div class="attraction-name">📍 ${a.attraction.name}</div>
                    <div class="attraction-meta">
                        ${a.attraction.description} |
                        评分 ${'⭐'.repeat(Math.round(a.attraction.rating))} |
                        建议游玩 ${a.attraction.suggested_hours}h |
                        门票 ¥${a.attraction.ticket_adult}/成人 ¥${a.attraction.ticket_child}/儿童
                    </div>
                </div>
                <div class="attraction-cost">¥${a.estimated_cost}</div>
            </div>
        `).join('');

        const dayNoteHtml = day.day_note ? `<div class="day-note">📰 ${day.day_note}</div>` : '';
        const freeDayBadge = day.is_free_day ? '<span class="factor-badge factor-normal">🆓 自由活动日</span>' : '';

        // 酒店信息（展示原价 vs 调整后价格）
        let hotelHtml = '';
        if (day.hotel) {
            const h = day.hotel;
            const hotel = h.hotel;
            let priceDisplay = `¥${h.cost}/晚`;
            if (h.price_adjusted && h.original_price) {
                priceDisplay = `<span class="price-original">¥${h.original_price}</span> → <span class="price-adjusted">¥${h.cost}</span>/晚`;
            }
            hotelHtml = `<div class="hotel-info">🏨 ${hotel.name} - ${hotel.address} | ${priceDisplay} | 评分 ${'⭐'.repeat(Math.round(hotel.rating))}</div>`;
        }

        const gasHtml = day.gas_stations.map(g => `
            <div class="gas-info">⛽ ${g.station.name} - ${g.station.address} | 油价 ¥${g.station.price}/L | ${g.reason}</div>
        `).join('');

        // 城际交通信息（首末天）
        const dayTransportHtml = day.transport_info ? `
            <div class="day-transport-info">
                ${day.transport_info.type === 'flight' ? '✈️' : '🚄'}
                ${day.transport_info.description} | ¥${day.transport_info.total_cost}
            </div>
        ` : '';

        // 当日价格系数
        const factorBadge = day.price_factor ? renderFactorBadge(day.price_factor) : '';

        const dayMetaItems = [
        ];
        if (day.fuel_cost > 0) {
            dayMetaItems.push(`<span>🚗 驾车 ${day.driving_km} km</span>`);
            dayMetaItems.push(`<span>⛽ 油费 ¥${day.fuel_cost}</span>`);
        }
        if (day.local_transport_cost > 0) {
            dayMetaItems.push(`<span>🚕 市内交通 ¥${day.local_transport_cost}</span>`);
        }
        dayMetaItems.push(`<span>🎫 门票 ¥${day.ticket_cost}</span>`);
        dayMetaItems.push(`<span>🍽️ 餐饮 ¥${day.meals_cost}</span>`);
        if (day.hotel_cost > 0) dayMetaItems.push(`<span>🏨 酒店 ¥${day.hotel_cost}</span>`);
        if (day.transport_cost > 0) dayMetaItems.push(`<span>✈️/🚄 交通 ¥${day.transport_cost}</span>`);

        return `
            <div class="day-card">
                <h3>Day ${day.day} - 第${day.day}天 ${day.date ? `· ${day.date}` : ''} ${factorBadge} ${freeDayBadge}</h3>
                ${dayTransportHtml}
                ${dayNoteHtml}
                ${attractionsHtml}
                ${hotelHtml}
                ${gasHtml}
                <div class="day-meta">${dayMetaItems.join('')}</div>
                <div class="day-total">当日合计: ¥${day.daily_total}</div>
            </div>
        `;
    }).join('');

    // 在每日行程上方插入交通信息
    if (transportHtml) {
        dayDiv.insertAdjacentHTML('beforebegin', transportHtml);
    }

    // 渲染地图
    renderMap(plan);
}

// 渲染地图
function renderMap(plan) {
    if (mapInstance) {
        mapInstance.remove();
    }
    mapInstance = L.map('map').setView([30, 115], 8);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap',
        maxZoom: 18,
    }).addTo(mapInstance);

    if (plan.route_coordinates.length === 0) return;

    const routeLatLngs = plan.route_coordinates.map(c => [c[0], c[1]]);
    const routeLine = L.polyline(routeLatLngs, {
        color: '#764ba2',
        weight: 3,
        opacity: 0.7,
        dashArray: '10, 8',
    }).addTo(mapInstance);

    plan.days.forEach((day, dayIdx) => {
        day.attractions.forEach((a, i) => {
            const attr = a.attraction;
            const marker = L.circleMarker([attr.lat, attr.lng], {
                radius: 8,
                color: '#e74c3c',
                fillColor: '#e74c3c',
                fillOpacity: 0.8,
            }).addTo(mapInstance);
            marker.bindPopup(`
                <b>Day ${day.day} - ${attr.name}</b><br>
                ${attr.description}<br>
                门票: ¥${attr.ticket_adult}/成人<br>
                时段: ${a.time_slot}
            `);
        });

        if (day.hotel) {
            const h = day.hotel.hotel;
            L.marker([h.lat, h.lng], {
                icon: L.divIcon({ html: '🏨', className: 'hotel-marker', iconSize: [28, 28] })
            }).addTo(mapInstance)
              .bindPopup(`<b>${h.name}</b><br>¥${h.price_per_night}/晚`);
        }

        day.gas_stations.forEach(g => {
            const s = g.station;
            L.marker([s.lat, s.lng], {
                icon: L.divIcon({ html: '⛽', className: 'gas-marker', iconSize: [24, 24] })
            }).addTo(mapInstance)
              .bindPopup(`<b>${s.name}</b><br>油价: ¥${s.price}/L`);
        });
    });

    mapInstance.fitBounds(routeLine.getBounds(), { padding: [40, 40] });
}

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    setDefaultDate();
    loadCities();
    document.getElementById('planBtn').addEventListener('click', generatePlan);

    // 租车选项联动
    const rentalCheckbox = document.getElementById('needRentalCar');
    const fuelTankGroup = document.getElementById('fuelTankGroup');
    const fuelPriceGroup = document.getElementById('fuelPriceGroup');

    function toggleFuelFields() {
        const show = rentalCheckbox.checked;
        fuelTankGroup.style.display = show ? '' : 'none';
        fuelPriceGroup.style.display = show ? '' : 'none';
    }

    rentalCheckbox.addEventListener('change', toggleFuelFields);
    toggleFuelFields(); // 初始状态
});
