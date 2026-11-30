import csv
import json
import os
from collections import defaultdict

def build():
    history_file = "data/历史数据.csv"
    if not os.path.exists(history_file):
        # 如果新文件还没生成，尝试读一下旧文件兜底
        history_file = "data/history.csv"
        
    if not os.path.exists(history_file):
        print("暂无历史数据，跳过生成。")
        return

    raw_data = defaultdict(lambda: defaultdict(lambda: {"time": [], "price": [], "volume": []}))
    with open(history_file, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cat = row["category"]
            name = row["name"]
            time_str = row["timestamp"]
            price = float(row["price"])
            volume = float(row["volume"])
            
            raw_data[cat][name]["time"].append(time_str)
            raw_data[cat][name]["price"].append(price)
            raw_data[cat][name]["volume"].append(volume)

    final_data = {}
    for cat, items in raw_data.items():
        item_values = []
        for name, hist in items.items():
            if not hist["price"]: continue
            latest_price = hist["price"][-1]
            latest_vol = hist["volume"][-1]
            total_value = latest_price * latest_vol
            item_values.append((total_value, name))
        
        # 按总交易额降序排，取前 50 名
        item_values.sort(key=lambda x: x[0], reverse=True)
        top_items = [name for val, name in item_values[:50]]
        
        final_data[cat] = {
            "items": top_items,
            "history": {name: items[name] for name in top_items}
        }

    os.makedirs("docs", exist_ok=True)
    with open("docs/index.html", "w", encoding="utf-8") as f:
        f.write(generate_html(final_data))
    print("Dashboard HTML 生成成功！")

def generate_html(final_data):
    html = """<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>PoE 倒卖看板</title>
    <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #1a1a1a; color: #ddd; }
        .tabs { margin-bottom: 20px; }
        .tab-btn { padding: 10px 20px; margin-right: 5px; background: #333; color: white; border: none; cursor: pointer; border-radius: 5px; font-size: 16px;}
        .tab-btn.active { background: #0078D7; }
        table { width: 100%; border-collapse: collapse; margin-bottom: 20px; }
        th, td { padding: 10px; border: 1px solid #444; text-align: left; }
        th { background-color: #222; font-weight: bold; }
        tr:hover { background-color: #333; cursor: pointer; }
        #chart-container { width: 100%; height: 500px; background: #fff; border-radius: 8px; padding: 10px; box-sizing: border-box; }
    </style>
</head>
<body>
    <h2>PoE 经济看板 (按总交易额排序)</h2>
    <div class="tabs" id="tabs"></div>
    <table id="data-table">
        <thead>
            <tr>
                <th>物品名称</th>
                <th>单价 (C)</th>
                <th>每小时成交量</th>
                <th>每小时总交易额 (C)</th>
            </tr>
        </thead>
        <tbody id="table-body"></tbody>
    </table>
    <div id="chart-container"></div>

    <script>
        const dashboardData = {DATA};
        let currentCategory = Object.keys(dashboardData)[0] || "";
        let currentChart = null;
        
        function renderTabs() {
            const tabsDiv = document.getElementById('tabs');
            tabsDiv.innerHTML = '';
            Object.keys(dashboardData).forEach(cat => {
                const btn = document.createElement('button');
                btn.className = 'tab-btn' + (cat === currentCategory ? ' active' : '');
                btn.innerText = cat;
                btn.onclick = () => {
                    currentCategory = cat;
                    renderTabs();
                    renderTable();
                };
                tabsDiv.appendChild(btn);
            });
        }

        function renderTable() {
            const tbody = document.getElementById('table-body');
            tbody.innerHTML = '';
            const catData = dashboardData[currentCategory];
            if (!catData) return;
            
            catData.items.forEach((name, index) => {
                const hist = catData.history[name];
                const latestPrice = hist.price[hist.price.length - 1];
                const latestVol = hist.volume[hist.volume.length - 1];
                const totalValue = latestPrice * latestVol;
                
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${name}</td>
                    <td>${latestPrice.toFixed(2)}</td>
                    <td>${latestVol.toFixed(0)}</td>
                    <td>${totalValue.toFixed(0)}</td>
                `;
                tr.onclick = () => renderChart(name);
                
                // 默认展示第一个物品的图表
                if (index === 0) { setTimeout(() => renderChart(name), 100); }
                
                tbody.appendChild(tr);
            });
        }

        function renderChart(name) {
            const chartDom = document.getElementById('chart-container');
            if (!currentChart) { currentChart = echarts.init(chartDom); }
            const hist = dashboardData[currentCategory].history[name];
            
            const option = {
                title: { text: name + ' 历史走势', left: 'center' },
                tooltip: { trigger: 'axis' },
                legend: { data: ['单价(C)', '成交量'], top: 30 },
                xAxis: { type: 'category', data: hist.time },
                yAxis: [
                    { type: 'value', name: '单价', scale: true },
                    { type: 'value', name: '成交量', scale: true }
                ],
                series: [
                    { name: '单价(C)', type: 'line', data: hist.price, yAxisIndex: 0, smooth: true, itemStyle: {color: '#ff7f50'} },
                    { name: '成交量', type: 'line', data: hist.volume, yAxisIndex: 1, smooth: true, itemStyle: {color: '#00bfff'} }
                ]
            };
            currentChart.setOption(option);
        }

        renderTabs();
        renderTable();
    </script>
</body>
</html>"""
    return html.replace("{DATA}", json.dumps(final_data, ensure_ascii=False))

if __name__ == "__main__":
    build()
