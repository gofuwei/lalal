import csv
import os
from datetime import datetime
from curl_cffi import requests as curl_requests

# ================= 配置区 =================
# 1. 基础地址改为官方文档中的新路径
BASE_URL = "https://poe.ninja/poe1/api/economy"

# 2. 用于请求的联赛名称（会尝试动态获取ID）
TARGET_LEAGUE_NAME = "Covens"

# 3. 修正后的分类配置，所有类型都从 exchange 端点获取
CATEGORIES = {
    "Currency": {"type": "Currency"},
    "Fragments": {"type": "Fragment"},
    "Runegrafts": {"type": "Runegraft"},
    "Tattoos": {"type": "Tattoo"},
    "DivinationCards": {"type": "DivinationCard"},
    "Resonators": {"type": "Resonator"},
    "Essences": {"type": "Essence"},
    "Fossils": {"type": "Fossil"},
}
# ==========================================

def get_league_id(target_name):
    """动态获取联赛的准确 ID"""
    url = f"{BASE_URL}/leagues"
    print(f"正在获取联赛列表: {url}")
    try:
        resp = curl_requests.get(url, impersonate="chrome", timeout=30)
        if resp.status_code != 200:
            print(f"获取联赛列表失败，状态码: {resp.status_code}")
            return target_name # 失败时回退到原始名称
        
        leagues = resp.json()
        # 策略：寻找 name 匹配的条目，取其 id；如果找不到，默认取第一个（通常是当前赛季）
        for league in leagues:
            if league.get("name") == target_name:
                print(f"找到匹配联赛: {league['name']} -> ID: {league['id']}")
                return league["id"]
        
        # 如果没找到精确匹配，使用第一个联赛的ID作为后备
        default_id = leagues[0].get("id") if leagues else target_name
        print(f"未找到 '{target_name}'，使用默认联赛ID: {default_id}")
        return default_id
    except Exception as e:
        print(f"获取联赛ID异常: {e}，回退使用: {target_name}")
        return target_name

def get_divine_rate(league_id):
    """使用新端点获取神圣石汇率"""
    url = f"{BASE_URL}/exchange/current/overview?league={league_id}&type=Currency"
    try:
        resp = curl_requests.get(url, impersonate="chrome", timeout=30)
        if resp.status_code != 200:
            print(f"获取汇率失败，状态码: {resp.status_code}")
            return 122
        data = resp.json()
        for item in data.get("lines", []):
            if item.get("currencyTypeName") == "Divine Orb":
                return item.get("chaosEquivalent", 122)
    except Exception as e:
        print(f"获取汇率异常: {e}")
    return 122

def fetch_category(league_id, cat_info):
    """使用新端点请求分类数据"""
    url = f"{BASE_URL}/exchange/current/overview?league={league_id}&type={cat_info['type']}"
    print(f"请求地址: {url}")
    try:
        resp = curl_requests.get(url, impersonate="chrome", timeout=30)
        if resp.status_code != 200:
            print(f"请求失败，状态码: {resp.status_code}, 内容: {resp.text[:200]}")
            return None
        return resp.json()
    except Exception as e:
        print(f"请求出错: {e}")
        return None

def process_and_report(data, category_name, divine_rate, timestamp):
    os.makedirs("data", exist_ok=True)
    file_path = f"data/{category_name}_report.csv"
    header = ["时间", "物品名称", "单价(混沌石)", "标准交易量", "每小时估算成交件数"]
    
    rows = []
    if data:
        lines = data.get("lines") or data.get("items") or []
        if not lines:
            print(f"[{category_name}] 响应中没有数据")
        else:
            first = lines[0] if lines else {}
            name_field = "currencyTypeName" if "currencyTypeName" in first else "name"
            
            for item in lines:
                name = item.get(name_field)
                if not name:
                    continue
                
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
        
    with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
        
    print(f"[{category_name}] 报表生成成功，共 {len(rows)} 条数据。")

def main():
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    
    # 第一步：获取正确的联赛 ID
    league_id = get_league_id(TARGET_LEAGUE_NAME)
    
    # 第二步：使用联赛 ID 获取汇率
    divine_rate = get_divine_rate(league_id)
    print(f"当前联赛 [{league_id}]，D:C 汇率为 1:{divine_rate}")
    
    # 第三步：遍历分类抓取数据
    for cat_name, cat_info in CATEGORIES.items():
        print(f"正在抓取: {cat_name}...")
        data = fetch_category(league_id, cat_info)
        process_and_report(data, cat_name, divine_rate, timestamp)

if __name__ == "__main__":
    main()
