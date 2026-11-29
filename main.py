import requests
import csv
import os
from datetime import datetime

LEAGUE = "Covens" 

CATEGORIES = {
    "Currency": {"endpoint": "currencyoverview", "type": "Currency"},
    "Fragments": {"endpoint": "currencyoverview", "type": "Fragment"},
    "Runegrafts": {"endpoint": "itemoverview", "type": "Runegraft"}, 
    "Tattoos": {"endpoint": "itemoverview", "type": "Tattoo"},
    "DivinationCards": {"endpoint": "itemoverview", "type": "DivinationCard"},
    "Resonators": {"endpoint": "itemoverview", "type": "Resonator"},
    "Essences": {"endpoint": "itemoverview", "type": "Essence"},
    "Fossils": {"endpoint": "itemoverview", "type": "Fossil"},
}

# 模拟真实浏览器的请求头
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json"
}

def get_divine_rate():
    url = f"https://poe.ninja/api/data/currencyoverview?league={LEAGUE}&type=Currency"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=30)
        data = resp.json()
        for item in data.get("lines", []):
            if item.get("currencyTypeName") == "Divine Orb":
                return item.get("chaosEquivalent", 122)
    except Exception as e:
        print(f"获取汇率失败，使用默认值: {e}")
    return 122

def fetch_category(cat_info):
    url = f"https://poe.ninja/api/data/{cat_info['endpoint']}?league={LEAGUE}&type={cat_info['type']}"
    print(f"请求地址: {url}")
    try:
        resp = requests.get(url, headers=HEADERS, timeout=30)
        return resp.json()
    except Exception as e:
        print(f"请求出错: {e}")
        return None

def process_and_report(data, category_name, divine_rate, timestamp):
    # 无论有没有数据，先确保 data 文件夹存在
    os.makedirs("data", exist_ok=True)
    file_path = f"data/{category_name}_report.csv"
    
    # 先准备好表头
    header = ["时间", "物品名称", "单价(混沌石)", "标准交易量", "每小时估算成交件数"]
    
    rows = []
    if data and "lines" in data:
        lines = data["lines"]
        first = lines[0] if lines else {}
        name_field = "currencyTypeName" if "currencyTypeName" in first else "name"
        
        for item in lines:
            name = item.get(name_field)
            if not name: continue
            
            c_price = item.get("chaosEquivalent") or item.get("chaosValue")
            d_price = item.get("divineEquivalent") or item.get("divineValue")
            if not c_price and d_price:
                c_price = d_price * divine_rate
            
            volume = item.get("volume") or item.get("count") or 0
            
            if c_price and c_price > 0 and volume > 0:
                est_trades = int(volume / c_price)
                rows.append([timestamp, name, round(c_price, 2), volume, est_trades])
    
    if rows:
        rows.sort(key=lambda x: x[4], reverse=True)
        
    # 写入 CSV（即使数据为空，也会生成一个带表头的空文件，保证 Git 提交成功）
    with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
        
    print(f"[{category_name}] 报表生成成功，共 {len(rows)} 条数据。")

def main():
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    divine_rate = get_divine_rate()
    print(f"当前赛季 [{LEAGUE}]，D:C 汇率为 1:{divine_rate}")
    
    for cat_name, cat_info in CATEGORIES.items():
        print(f"正在抓取: {cat_name}...")
        data = fetch_category(cat_info)
        process_and_report(data, cat_name, divine_rate, timestamp)

if __name__ == "__main__":
    main()
