import csv
import os
from datetime import datetime
from curl_cffi import requests as curl_requests

# ================= 配置区 =================
LEAGUE = "Covens"
BASE_URL = "https://poe.ninja/poe1/api/economy"

# 分类配置表：根据 API 特性分配端点
CATEGORIES = {
    "Currency": {"endpoint": "exchange/current/overview", "type": "Currency"},
    "Fragments": {"endpoint": "exchange/current/overview", "type": "Fragment"},
    # 其他物品尝试使用 stash 端点（如果报错 404，代码里会自动忽略）
    "DivinationCards": {"endpoint": "stash/current/item/overview", "type": "DivinationCard"},
    "Resonators": {"endpoint": "stash/current/item/overview", "type": "Resonator"},
    "Essences": {"endpoint": "stash/current/item/overview", "type": "Essence"},
    "Fossils": {"endpoint": "stash/current/item/overview", "type": "Fossil"},
    "Runegrafts": {"endpoint": "stash/current/item/overview", "type": "Runegraft"},
    "Tattoos": {"endpoint": "stash/current/item/overview", "type": "Tattoo"},
}
# ==========================================

def get_divine_rate():
    """直接从通货数据中提取神圣石的汇率"""
    url = f"{BASE_URL}/exchange/current/overview?league={LEAGUE}&type=Currency"
    try:
        resp = curl_requests.get(url, impersonate="chrome", timeout=30)
        if resp.status_code == 200:
            data = resp.json()
            items = data.get("core", {}).get("items", [])
            lines = data.get("lines", [])
            # 找到 divine 的 id
            divine_id = next((item["id"] for item in items if item["name"] == "Divine Orb"), None)
            if divine_id:
                # 找到对应的价格
                for line in lines:
                    if line.get("id") == divine_id:
                        return line.get("primaryValue", 122)
    except Exception as e:
        print(f"获取汇率异常: {e}")
    return 122

def fetch_category(cat_info):
    url = f"{BASE_URL}/{cat_info['endpoint']}?league={LEAGUE}&type={cat_info['type']}"
    print(f"请求地址: {url}")
    try:
        resp = curl_requests.get(url, impersonate="chrome", timeout=30)
        if resp.status_code != 200:
            print(f"  └─> 跳过该分类 (状态码: {resp.status_code})")
            return None
        return resp.json()
    except Exception as e:
        print(f"  └─> 请求出错: {e}")
        return None

def process_and_report(data, category_name, divine_rate, timestamp):
    if not data:
        return
        
    os.makedirs("data", exist_ok=True)
    file_path = f"data/{category_name}_report.csv"
    header = ["时间", "物品名称", "单价(混沌石)", "标准交易量", "每小时估算成交件数"]
    
    rows = []
    lines = data.get("lines", [])
    
    if not lines:
        print(f"  └─> 暂无数据")
        return

    # 🔍 智能判断数据格式
    if "core" in data:
        # 格式 A：新版分离式结构（如通货）
        id_to_name = {item["id"]: item["name"] for item in data["core"].get("items", [])}
        for line in lines:
            name = id_to_name.get(line.get("id"))
            price = line.get("primaryValue", 0)
            volume = line.get("volumePrimaryValue", 0)
            if name and price > 0:
                est_trades = int(volume / price)
                rows.append([timestamp, name, round(price, 2), volume, est_trades])
    else:
        # 格式 B：旧版平铺式结构（如化石、精华等）
        for line in lines:
            name = line.get("name") or line.get("currencyTypeName")
            price = line.get("chaosValue") or line.get("chaosEquivalent")
            if not price and line.get("divineValue"):
                price = line.get("divineValue") * divine_rate
            volume = line.get("volume") or line.get("count") or 0
            
            if name and price and price > 0:
                est_trades = int(volume / price)
                rows.append([timestamp, name, round(price, 2), volume, est_trades])

    if rows:
        rows.sort(key=lambda x: x[4], reverse=True)
        
    with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
        
    print(f"  └─> 报表生成成功，共 {len(rows)} 条数据。")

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
