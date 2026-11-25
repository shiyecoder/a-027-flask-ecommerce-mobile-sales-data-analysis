/**
 * 数据大屏页面渲染模块
 * 包含3个数据大屏页面的渲染逻辑
 * 大屏1：销售总览  大屏2：品牌竞争  大屏3：渠道与用户分析
 */

/* 大屏通用样式（内联注入） */
const screenStyle = `
<style>
.screen-page {
    background: #0a1628; color: #fff; overflow-y: auto; overflow-x: hidden;
    min-height: calc(100vh - 56px); display: flex; flex-direction: column; padding: 12px 20px 10px;
}
@media (min-height: 900px) {
    .screen-page { height: calc(100vh - 56px); overflow: hidden; }
}
.screen-title {
    text-align: center; font-size: 22px; font-weight: 700; padding: 8px 0 10px;
    background: linear-gradient(90deg, transparent, rgba(26,115,232,0.3), transparent);
    letter-spacing: 6px; color: #e0eaff; margin-bottom: 10px;
    border-bottom: 1px solid rgba(255,255,255,0.08); flex-shrink: 0;
}
.screen-cards {
    display: grid; grid-template-columns: repeat(6, 1fr); gap: 10px; margin-bottom: 10px; flex-shrink: 0;
}
.screen-stat {
    background: rgba(26,115,232,0.12); border: 1px solid rgba(26,115,232,0.25);
    border-radius: 6px; padding: 10px 8px; text-align: center;
}
.screen-stat .label { font-size: 11px; color: rgba(255,255,255,0.55); margin-bottom: 3px; }
.screen-stat .value { font-size: 18px; font-weight: 700; color: #4fc3f7; word-break: break-all; }
.screen-grid {
    flex: 1; min-height: 0;
    display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px;
}
.screen-grid.rows-2 { grid-template-rows: 1fr 1fr; }
.screen-grid.rows-3 { grid-template-rows: 1fr 1fr 1fr; }
@media (max-height: 899px) {
    .screen-grid.rows-2, .screen-grid.rows-3 { grid-template-rows: auto; }
}
.screen-grid .screen-chart {
    background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.06);
    border-radius: 6px; padding: 10px 12px 8px; display: flex; flex-direction: column;
    min-height: 280px; overflow: hidden;
}
.screen-grid .screen-chart.full { grid-column: 1 / -1; }
.screen-chart-title {
    font-size: 13px; color: rgba(255,255,255,0.7); margin-bottom: 6px; padding-left: 8px;
    border-left: 3px solid #1a73e8; flex-shrink: 0; line-height: 1.2;
}
.screen-chart-box { flex: 1; min-height: 240px; }
</style>`;

/**
 * 进入大屏模式：header/sidebar切换深色主题，page-content无padding
 */
function enterScreenMode() {
    document.body.classList.add('screen-mode');
    if (!document.getElementById('screenModeStyle')) {
        const style = document.createElement('style');
        style.id = 'screenModeStyle';
        style.textContent = `
            body.screen-mode { background: #0a1628; }
            body.screen-mode .top-header {
                background: #0d1b2a; border-bottom: 1px solid rgba(255,255,255,0.06);
                box-shadow: none;
            }
            body.screen-mode .top-header .user-name { color: rgba(255,255,255,0.8); }
            body.screen-mode .top-header .user-info span { color: rgba(255,255,255,0.6); }
            body.screen-mode .top-header .user-avatar {
                border-color: rgba(255,255,255,0.15); background: rgba(26,115,232,0.3); color: #4fc3f7;
            }
            body.screen-mode .sidebar { background: #070e18; }
            body.screen-mode .page-content { padding: 0; background: #0a1628; overflow: hidden; }
        `;
        document.head.appendChild(style);
    }
}

/**
 * 退出大屏模式：恢复正常主题
 */
function exitScreenMode() {
    document.body.classList.remove('screen-mode');
}

/* 大屏图表的深色主题配置 */
const darkTheme = {
    textStyle: { color: 'rgba(255,255,255,0.65)' },
    legend: { textStyle: { color: 'rgba(255,255,255,0.65)' } },
    categoryAxis: { axisLine: { lineStyle: { color: 'rgba(255,255,255,0.15)' } }, axisLabel: { color: 'rgba(255,255,255,0.55)' } },
    valueAxis: { axisLine: { lineStyle: { color: 'rgba(255,255,255,0.15)' } }, axisLabel: { color: 'rgba(255,255,255,0.55)' }, splitLine: { lineStyle: { color: 'rgba(255,255,255,0.06)' } } }
};
const screenColors = ['#1a73e8', '#4fc3f7', '#00bcd4', '#26a69a', '#2196f3', '#03a9f4', '#0097a7', '#00796b', '#1565c0'];

/**
 * 初始化大屏ECharts实例（透明背景）
 */
function initScreenChart(el) {
    const chart = echarts.init(el, null, { renderer: 'canvas' });
    chartInstances.push(chart);
    return chart;
}

/**
 * 等待DOM渲染完成后再初始化ECharts（确保容器有正确尺寸）
 */
function nextTick(fn) {
    return new Promise(resolve => {
        requestAnimationFrame(() => {
            requestAnimationFrame(() => { fn(); resolve(); });
        });
    });
}


/**
 * ============================
 * 大屏1：销售总览大屏
 * ============================
 */
async function renderScreen1() {
    const content = document.getElementById('pageContent');
    content.innerHTML = screenStyle + `
        <div class="screen-page">
            <div class="screen-title">📊 京东手机销售数据 · 销售总览大屏</div>
            <div class="screen-cards" id="s1Cards"></div>
            <div class="screen-grid rows-2">
                <div class="screen-chart"><div class="screen-chart-title">月度销量与销售额趋势</div><div class="screen-chart-box" id="s1c1"></div></div>
                <div class="screen-chart"><div class="screen-chart-title">价格区间销售额分布</div><div class="screen-chart-box" id="s1c2"></div></div>
                <div class="screen-chart full"><div class="screen-chart-title">每日销量走势</div><div class="screen-chart-box" id="s1c3"></div></div>
            </div>
        </div>`;

    const res = await get('/screen/screen1');
    if (res?.code !== 200) return;
    const d = res.data;

    document.getElementById('s1Cards').innerHTML = `
        <div class="screen-stat"><div class="label">总销售量</div><div class="value">${formatNumber(d.overview.total_volume)}</div></div>
        <div class="screen-stat"><div class="label">总销售额</div><div class="value">¥${formatMoney(d.overview.total_amount)}</div></div>
        <div class="screen-stat"><div class="label">数据记录</div><div class="value">${formatNumber(d.overview.total_records)}</div></div>
        <div class="screen-stat"><div class="label">平均售价</div><div class="value">¥${formatMoney(d.overview.avg_price)}</div></div>
        <div class="screen-stat"><div class="label">平均评分</div><div class="value">${d.overview.avg_score}</div></div>
        <div class="screen-stat"><div class="label">总评论数</div><div class="value">${formatNumber(d.overview.total_comments)}</div></div>
    `;

    await nextTick(() => {
        const c1 = initScreenChart(document.getElementById('s1c1'));
        c1.setOption({
            color: ['#4fc3f7', '#26a69a'],
            tooltip: { trigger: 'axis', backgroundColor: 'rgba(10,22,40,0.9)', borderColor: 'rgba(255,255,255,0.1)', textStyle: { color: '#fff' } },
            legend: { ...darkTheme.legend, data: ['销售量', '销售额(万)'], top: 0, right: 60 },
            xAxis: { type: 'category', data: d.monthly.months, ...darkTheme.categoryAxis },
            yAxis: [
                { type: 'value', name: '销售量', ...darkTheme.valueAxis },
                { type: 'value', name: '万元', ...darkTheme.valueAxis }
            ],
            series: [
                { name: '销售量', type: 'bar', data: d.monthly.volumes, barMaxWidth: 24, itemStyle: { borderRadius: [3,3,0,0] } },
                { name: '销售额(万)', type: 'line', yAxisIndex: 1, data: d.monthly.amounts.map(v => Math.round(v/10000)), smooth: true, lineStyle: { width: 2 }, areaStyle: { opacity: 0.08 } }
            ],
            grid: { left: 10, right: 10, bottom: 20, top: 30, containLabel: true }
        });

        const c2 = initScreenChart(document.getElementById('s1c2'));
        c2.setOption({
            color: screenColors,
            tooltip: { trigger: 'item', backgroundColor: 'rgba(10,22,40,0.9)', borderColor: 'rgba(255,255,255,0.1)', textStyle: { color: '#fff' } },
            series: [{
                type: 'pie', radius: ['40%', '70%'],
                data: d.price_dist.ranges.map((r, i) => ({ name: r, value: d.price_dist.amounts[i] })),
                label: { color: 'rgba(255,255,255,0.65)', formatter: '{b}\n¥{c}', fontSize: 11 },
                emphasis: { label: { fontSize: 14 } }
            }]
        });

        const c3 = initScreenChart(document.getElementById('s1c3'));
        c3.setOption({
            color: ['#4fc3f7'],
            tooltip: { trigger: 'axis', backgroundColor: 'rgba(10,22,40,0.9)', borderColor: 'rgba(255,255,255,0.1)', textStyle: { color: '#fff' } },
            xAxis: { type: 'category', data: d.daily.days, ...darkTheme.categoryAxis, axisLabel: { ...darkTheme.categoryAxis.axisLabel, rotate: 45, fontSize: 10 } },
            yAxis: { type: 'value', ...darkTheme.valueAxis },
            series: [{ type: 'line', data: d.daily.volumes, smooth: true, areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: 'rgba(79,195,247,0.3)' }, { offset: 1, color: 'rgba(79,195,247,0)' }] } }, lineStyle: { width: 2 } }],
            grid: { left: 10, right: 20, bottom: 35, top: 10, containLabel: true }
        });
    });

    window.addEventListener('resize', () => chartInstances.forEach(c => c.resize()));
}


/**
 * ============================
 * 大屏2：品牌竞争分析大屏
 * ============================
 */
async function renderScreen2() {
    const content = document.getElementById('pageContent');
    content.innerHTML = screenStyle + `
        <div class="screen-page">
            <div class="screen-title">📊 京东手机销售数据 · 品牌竞争分析大屏</div>
            <div class="screen-grid rows-2">
                <div class="screen-chart"><div class="screen-chart-title">品牌市场份额</div><div class="screen-chart-box" id="s2c1"></div></div>
                <div class="screen-chart"><div class="screen-chart-title">品牌销量排名</div><div class="screen-chart-box" id="s2c2"></div></div>
                <div class="screen-chart"><div class="screen-chart-title">TOP5品牌月度销量趋势</div><div class="screen-chart-box" id="s2c3"></div></div>
                <div class="screen-chart"><div class="screen-chart-title">热销机型 TOP10</div><div class="screen-chart-box" id="s2c4"></div></div>
            </div>
        </div>`;

    const res = await get('/screen/screen2');
    if (res?.code !== 200) return;
    const d = res.data;

    await nextTick(() => {
        const c1 = initScreenChart(document.getElementById('s2c1'));
        c1.setOption({
            color: screenColors,
            tooltip: { trigger: 'item', backgroundColor: 'rgba(10,22,40,0.9)', borderColor: 'rgba(255,255,255,0.1)', textStyle: { color: '#fff' }, formatter: '{b}: {d}%' },
            series: [{
                type: 'pie', radius: ['35%', '68%'],
                data: d.brand_share.map(b => ({ name: b.name, value: b.value })),
                label: { color: 'rgba(255,255,255,0.65)', formatter: '{b}\n{d}%', fontSize: 11 }
            }]
        });

        const c2 = initScreenChart(document.getElementById('s2c2'));
        const brands = d.brand_stats.map(b => b.brand);
        const volumes = d.brand_stats.map(b => b.volume);
        c2.setOption({
            color: screenColors,
            tooltip: { trigger: 'axis', backgroundColor: 'rgba(10,22,40,0.9)', borderColor: 'rgba(255,255,255,0.1)', textStyle: { color: '#fff' } },
            xAxis: { type: 'category', data: brands, ...darkTheme.categoryAxis, axisLabel: { ...darkTheme.categoryAxis.axisLabel, rotate: 30 } },
            yAxis: { type: 'value', ...darkTheme.valueAxis },
            series: [{ type: 'bar', data: volumes, barMaxWidth: 35, itemStyle: { borderRadius: [4,4,0,0], color: function(params) { return screenColors[params.dataIndex % screenColors.length]; } } }],
            grid: { left: 10, right: 10, bottom: 40, top: 10, containLabel: true }
        });

        const c3 = initScreenChart(document.getElementById('s2c3'));
        c3.setOption({
            color: screenColors,
            tooltip: { trigger: 'axis', backgroundColor: 'rgba(10,22,40,0.9)', borderColor: 'rgba(255,255,255,0.1)', textStyle: { color: '#fff' } },
            legend: { ...darkTheme.legend, data: d.brand_monthly.series.map(s => s.name), top: 0, right: 0, type: 'scroll' },
            xAxis: { type: 'category', data: d.brand_monthly.months, ...darkTheme.categoryAxis },
            yAxis: { type: 'value', ...darkTheme.valueAxis },
            series: d.brand_monthly.series.map(s => ({ name: s.name, type: 'line', data: s.data, smooth: true, lineStyle: { width: 2 } })),
            grid: { left: 10, right: 10, bottom: 20, top: 30, containLabel: true }
        });

        const c4 = initScreenChart(document.getElementById('s2c4'));
        c4.setOption({
            color: ['#4fc3f7'],
            tooltip: { trigger: 'axis', backgroundColor: 'rgba(10,22,40,0.9)', borderColor: 'rgba(255,255,255,0.1)', textStyle: { color: '#fff' } },
            xAxis: { type: 'value', ...darkTheme.valueAxis },
            yAxis: { type: 'category', data: [...d.top_models.models].reverse(), ...darkTheme.categoryAxis, axisLabel: { ...darkTheme.categoryAxis.axisLabel, fontSize: 11 } },
            series: [{ type: 'bar', data: [...d.top_models.volumes].reverse(), barMaxWidth: 20,
                itemStyle: { borderRadius: [0,3,3,0], color: function(p) { return screenColors[p.dataIndex % screenColors.length]; } } }],
            grid: { left: 10, right: 20, bottom: 24, top: 10, containLabel: true }
        });
    });

    window.addEventListener('resize', () => chartInstances.forEach(c => c.resize()));
}


/**
 * ============================
 * 大屏3：渠道与用户分析大屏
 * ============================
 */
async function renderScreen3() {
    const content = document.getElementById('pageContent');
    content.innerHTML = screenStyle + `
        <div class="screen-page">
            <div class="screen-title">📊 京东手机销售数据 · 渠道与用户分析大屏</div>
            <div class="screen-grid rows-2">
                <div class="screen-chart"><div class="screen-chart-title">渠道销售额占比</div><div class="screen-chart-box" id="s3c1"></div></div>
                <div class="screen-chart"><div class="screen-chart-title">渠道服务评分对比</div><div class="screen-chart-box" id="s3c2"></div></div>
                <div class="screen-chart"><div class="screen-chart-title">优惠券效果分析</div><div class="screen-chart-box" id="s3c3"></div></div>
                <div class="screen-chart"><div class="screen-chart-title">渠道月度销量趋势</div><div class="screen-chart-box" id="s3c4"></div></div>
            </div>
        </div>`;

    const res = await get('/screen/screen3');
    if (res?.code !== 200) return;
    const d = res.data;

    await nextTick(() => {
        const c1 = initScreenChart(document.getElementById('s3c1'));
        c1.setOption({
            color: screenColors,
            tooltip: { trigger: 'item', backgroundColor: 'rgba(10,22,40,0.9)', borderColor: 'rgba(255,255,255,0.1)', textStyle: { color: '#fff' } },
            series: [{
                type: 'pie', radius: ['35%', '68%'],
                data: d.channel_share.map(c => ({ name: c.name, value: c.amount })),
                label: { color: 'rgba(255,255,255,0.65)', formatter: '{b}\n{d}%', fontSize: 11 }
            }]
        });

        const c2 = initScreenChart(document.getElementById('s3c2'));
        c2.setOption({
            color: ['#4fc3f7'],
            tooltip: { trigger: 'axis', backgroundColor: 'rgba(10,22,40,0.9)', borderColor: 'rgba(255,255,255,0.1)', textStyle: { color: '#fff' } },
            xAxis: { type: 'category', data: d.channel_score.map(c => c.channel), ...darkTheme.categoryAxis, axisLabel: { ...darkTheme.categoryAxis.axisLabel, rotate: 20 } },
            yAxis: { type: 'value', min: 3.5, max: 5, ...darkTheme.valueAxis },
            series: [{ type: 'bar', data: d.channel_score.map(c => c.avg_score), barMaxWidth: 40,
                itemStyle: { borderRadius: [4,4,0,0], color: function(p) { return screenColors[p.dataIndex]; } },
                label: { show: true, position: 'top', color: 'rgba(255,255,255,0.7)', fontSize: 11 } }],
            grid: { left: 10, right: 10, bottom: 40, top: 20, containLabel: true }
        });

        const c3 = initScreenChart(document.getElementById('s3c3'));
        const couponLabels = d.coupon_analysis.map(c => c.has_coupon === '是' ? '有优惠券' : '无优惠券');
        c3.setOption({
            color: ['#4fc3f7', '#26a69a', '#1a73e8'],
            tooltip: { trigger: 'axis', backgroundColor: 'rgba(10,22,40,0.9)', borderColor: 'rgba(255,255,255,0.1)', textStyle: { color: '#fff' },
                formatter: function(params) {
                    let s = params[0].name + '<br/>';
                    params.forEach(p => { s += p.marker + p.seriesName + ': ' + (p.seriesName.includes('价') ? '¥' : '') + p.value + '<br/>'; });
                    return s;
                }
            },
            legend: { ...darkTheme.legend, data: ['平均销量', '平均售价', '平均券后价'], top: 0, right: 0 },
            xAxis: { type: 'category', data: couponLabels, ...darkTheme.categoryAxis },
            yAxis: [
                { type: 'value', name: '销量', ...darkTheme.valueAxis },
                { type: 'value', name: '价格(元)', ...darkTheme.valueAxis }
            ],
            series: [
                { name: '平均销量', type: 'bar', data: d.coupon_analysis.map(c => c.avg_volume), barMaxWidth: 40, itemStyle: { borderRadius: [4,4,0,0] } },
                { name: '平均售价', type: 'bar', yAxisIndex: 1, data: d.coupon_analysis.map(c => c.avg_price), barMaxWidth: 40, itemStyle: { borderRadius: [4,4,0,0] } },
                { name: '平均券后价', type: 'bar', yAxisIndex: 1, data: d.coupon_analysis.map(c => c.avg_coupon_price), barMaxWidth: 40, itemStyle: { borderRadius: [4,4,0,0] } }
            ],
            grid: { left: 10, right: 10, bottom: 20, top: 30, containLabel: true }
        });

        const c4 = initScreenChart(document.getElementById('s3c4'));
        c4.setOption({
            color: screenColors,
            tooltip: { trigger: 'axis', backgroundColor: 'rgba(10,22,40,0.9)', borderColor: 'rgba(255,255,255,0.1)', textStyle: { color: '#fff' } },
            legend: { ...darkTheme.legend, data: d.channel_monthly.series.map(s => s.name), top: 0, right: 0, type: 'scroll' },
            xAxis: { type: 'category', data: d.channel_monthly.months, ...darkTheme.categoryAxis },
            yAxis: { type: 'value', ...darkTheme.valueAxis },
            series: d.channel_monthly.series.map(s => ({ name: s.name, type: 'line', data: s.data, smooth: true, lineStyle: { width: 2 } })),
            grid: { left: 10, right: 10, bottom: 20, top: 30, containLabel: true }
        });
    });

    window.addEventListener('resize', () => chartInstances.forEach(c => c.resize()));
}
