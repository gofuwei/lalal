import requests
import csv
import os
from datetime import datetime

# ================= 配置区 =================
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
# ==========================================

def get_divine_rate():
    url = f"https://poe.ninja/api/data/currencyoverview?league={LEAGUE}&type=Currency"
    try:
        resp = requests.get(url, headers={"User-Agent": "poe-tracker/1.0"}, timeout=30)
        data = resp.json()
        for item in data.get("lines", []):
            if item.get("currencyTypeName") == "Divine Orb":
                return item.get("chaosEquivalent", 122)
    except Exception as e:
        print(f"获取汇率失败，使用默认值: {e}")
    return 122

def fetch_category(cat_info):
    url = f"https://poe.ninja/api/data/{cat_info['endpoint']}?league={LEAGUE}&type={cat_info['type']}"
    try:
        resp = requests.get(url, headers={"User-Agent": "poe-tracker/1.0"}, timeout=30)
        return resp.json()
    except Exception:
        return None

def process_and_report(data, category_name, divine_rate, timestamp):
    if not data or "lines" not in data:
        print(f"[{category_name}] 暂无数据")
        return

    lines = data["lines"]
    if not lines: return

    first = lines[0]
    name_field = "currencyTypeName" if "currencyTypeName" in first else "name"
    
    rows = []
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
            rows.append({
                "name": name,
                "price_chaos": round(c_price, 2),
                "volume": volume,
                "est_trades": est_trades
            })
    
    if not rows: return

    rows.sort(key=lambda x: x["est_trades"], reverse=True)

    os.makedirs("data", exist_ok=True)
    file_path = f"data/{category_name}_report.csv"
    with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["时间", "物品名称", "单价(混沌石)", "标准交易量", "每小时估算成交件数"])
        for r in rows:
            writer.writerow([timestamp, r["name"], r["price_chaos"], r["volume"], r["est_trades"]])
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
