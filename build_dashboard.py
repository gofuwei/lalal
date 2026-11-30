import csv
import json
import os
from collections import defaultdict

def build():
    history_file = "data/历史数据.csv"
    if not os.path.exists(history_file):
        history_file = "data/history.csv"
        
    if not os.path.exists(history_file):
        print("暂无历史数据，跳过生成。")
        return

    # 读取所有历史数据
    raw_data = defaultdict(lambda: defaultdict(lambda: {"time": [], "price": [], "est_trades": [], "total_value": []}))
    with open(history_file, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cat = row["category"]
            name = row["name"]
            time_str = row["timestamp"]
            
            price = float(row["price"])
            est_trades = float(row.get("est_trades", 0))
            total_value = float(row.get("volume", 0))
            
            raw_data[cat][name]["time"].append(time_str)
            raw_data[cat][name]["price"].append(price)
            raw_data[cat][name]["est_trades"].append(est_trades)
            raw_data[cat][name]["total_value"].append(total_value)

    final_data = {}
    for cat, items in raw_data.items():
        items_list = []
        for name, hist in items.items():
            if not hist["price"]: continue
            items_list.append({
                "name": name,
                "latest_price": hist["price"][-1],
                "latest_trades": hist["est_trades"][-1],
                "latest_value": hist["total_value"][-1],
                "history": hist
            })
        final_data[cat] = items_list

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
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #1a1a1a; color: #ddd; padding-bottom: 550px; /* 为底部固定的图表留出空间 */ }
        .tabs { margin-bottom: 20px; }
        .tab-btn { padding: 10px 20px; margin-right: 5px; background: #333; color: white; border: none; cursor: pointer; border-radius: 5px; font-size: 16px;}
        .tab-btn.active { background: #0078D7; }
        table { width: 100%; border-collapse: collapse; margin-bottom: 20px; }
        th, td { padding: 10px; border: 1px solid #444; text-align: left; }
        th { background-color: #222; font-weight: bold; cursor: pointer; user-select: none; }
        th:hover { background-color: #333; }
        tr:hover { background-color: #333; cursor: pointer; }
        /* 将图表固定在底部 */
        #chart-container { position: fixed; bottom: 0; left: 0; right: 0; height: 500px; background: #fff; padding: 10px; box-sizing: border-box; border-top: 2px solid #0078D7; z-index: 100; }
    </style>
</head>
<body>
    <h2>PoE 经济看板 (点击表头可切换排序)</h2>
    <div class="tabs" id="tabs"></div>
    <table id="data-table">
        <thead>
            <tr>
                <th>物品名称</th>
                <th onclick="changeSort('latest_price')">单价 (C) <span id="sort-icon-price"></span></th>
                <th onclick="changeSort('latest_trades')">每小时估算成交件数 <span id="sort-icon-trades"></span></th>
                <th onclick="changeSort('latest_value')">每小时总交易额 (C) <span id="sort-icon-value"></span></th>
            </tr>
        </thead>
        <tbody id="table-body"></tbody>
    </table>
    <div id="chart-container"></div>

    <script>
        const dashboardData = {DATA};
        let currentCategory = Object.keys(dashboardData)[0] || "";
        let currentChart = null;
        
        // 排序状态管理
        let sortColumn = 'latest_value'; // 默认按总交易额排序
        let sortAscending = false;       // 默认降序

        function changeSort(col) {
            if (sortColumn === col) {
                sortAscending = !sortAscending; // 同一列再次点击，切换升降序
            } else {
                sortColumn = col;
                sortAscending = false; // 切换新列时，默认降序
            }
            renderTable();
        }

        function updateSortIcons() {
            document.getElementById('sort-icon-price').innerText = '';
            document.getElementById('sort-icon-trades').innerText = '';
            document.getElementById('sort-icon-value').innerText = '';
            
            let icon = sortAscending ? '▲' : '▼';
            if (sortColumn === 'latest_price') document.getElementById('sort-icon-price').innerText = icon;
            if (sortColumn === 'latest_trades') document.getElementById('sort-icon-trades').innerText = icon;
            if (sortColumn === 'latest_value') document.getElementById('sort-icon-value').innerText = icon;
        }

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
            
            // 获取当前分类的所有数据并复制一份，防止修改原数据
            let catData = [...(dashboardData[currentCategory] || [])];
            if (catData.length === 0) return;
            
            // 核心排序逻辑
            catData.sort((a, b) => {
                let valA = a[sortColumn];
                let valB = b[sortColumn];
                return sortAscending ? valA - valB : valB - valA;
            });

            // 更新表头图标
            updateSortIcons();

            catData.forEach((item, index) => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${item.name}</td>
                    <td>${item.latest_price.toFixed(2)}</td>
                    <td>${item.latest_trades.toFixed(0)}</td>
                    <td>${item.latest_value.toFixed(0)}</td>
                `;
                tr.onclick = () => renderChart(item);
                
                // 默认展示第一个物品的图表
                if (index === 0) { setTimeout(() => renderChart(item), 100); }
                
                tbody.appendChild(tr);
            });
        }

        function renderChart(item) {
            const chartDom = document.getElementById('chart-container');
            if (!currentChart) { currentChart = echarts.init(chartDom); }
            const hist = item.history;
            
            const option = {
                title: { text: item.name + ' 历史走势', left: 'center' },
                tooltip: { trigger: 'axis' },
                legend: { data: ['单价(C)', '估算成交件数'], top: 30 },
                xAxis: { type: 'category', data: hist.time },
                yAxis: [
                    { type: 'value', name: '单价', scale: true },
                    { type: 'value', name: '件数', scale: true }
                ],
                series: [
                    { name: '单价(C)', type: 'line', data: hist.price, yAxisIndex: 0, smooth: true, itemStyle: {color: '#ff7f50'} },
                    { name: '估算成交件数', type: 'line', data: hist.est_trades, yAxisIndex: 1, smooth: true, itemStyle: {color: '#00bfff'} }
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
