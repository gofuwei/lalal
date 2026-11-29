import csv
import os
from datetime import datetime
from curl_cffi import requests as curl_requests

# ================= 配置区 =================
LEAGUE_NAME = "Covens"
BASE_URL = "https://poe.ninja"

CATEGORIES = {
    # 前两个分类：使用你已跑通的 exchange 端点
    "Currency": {"url": f"{BASE_URL}/poe1/api/economy/exchange/current/overview", "type": "Currency"},
    "Fragments": {"url": f"{BASE_URL}/poe1/api/economy/exchange/current/overview", "type": "Fragment"},
    
    # 后六个分类：回归经典 itemoverview 端点
    "DivinationCards": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "DivinationCard"},
    "Resonators": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "Resonator"},
    "Essences": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "Essence"},
    "Fossils": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "Fossil"},
    "Runegrafts": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "Runegraft"},
    "Tattoos": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "Tattoo"},
}

# 📖 终极汉化字典（近 200 个词条，自动识别缩写、全称、大小写变体）
NAME_MAPPING = {
    # ================= 缩写系列 =================
    "Alt": "改造石", "Fusing": "链结石", "Jewellers": "工匠石",
    "Alch": "点金石", "Scour": "重铸石", "Transmute": "蜕变石",
    "Portal": "传送卷轴", "Vaal": "瓦尔宝珠", "Aug": "增幅石",
    "Chrome": "幻色石", "Wisdom": "知识卷轴", "Exalted": "崇高石",
    "Gcp": "宝石匠的棱镜", "Regret": "后悔石", "Scrap": "护甲片",
    "Bauble": "玻璃弹珠", "Regal": "富豪石", "Annul": "剥离石",
    "Chance": "机会石", "Whetstone": "磨刀石", "Blessed": "祝福石",

    # ================= 特殊变体 =================
    "Hinekoras Lock": "辛格拉的发辫", "Hinekora's Lock": "辛格拉的发辫",
    "Orb Of Conflict": "冲突石", "Orb of Conflict": "冲突石",
    "Tainted Divine Orb": "污秽神圣石",
    "Orb Of Remembrance": "铭记石", "Orb of Remembrance": "铭记石",
    "Orb Of Unravelling": "解析石", "Orb of Unravelling": "解析石",
    "Foulborn Orb Of Augmentation": "秽生增幅石", "Foulborn Orb of Augmentation": "秽生增幅石",
    "Tainted Armourers Scrap": "污秽护甲片", "Tainted Armourer's Scrap": "污秽护甲片",
    "Tainted Jewellers Orb": "污秽工匠石", "Tainted Jeweller's Orb": "污秽工匠石",
    "Tainted Orb Of Fusing": "污秽链结石", "Tainted Orb of Fusing": "污秽链结石",
    "Tainted Blacksmiths Whetstone": "污秽磨刀石", "Tainted Blacksmith's Whetstone": "污秽磨刀石",
    "Mavens Chisel Of Avarice": "贪婪之贤主钉", "Maven's Chisel of Avarice": "贪婪之贤主钉",
    "Mavens Chisel Of Divination": "神恩之贤主钉", "Maven's Chisel of Divination": "神恩之贤主钉",
    "Mavens Chisel Of Procurement": "征用之贤主钉", "Maven's Chisel of Procurement": "征用之贤主钉",
    "Mavens Chisel Of Proliferation": "激增之贤主钉", "Maven's Chisel of Proliferation": "激增之贤主钉",
    "Mavens Chisel Of Threads": "线缕之贤主钉", "Maven's Chisel of Threads": "线缕之贤主钉",
    "Soul Core Of Instability": "灵核 of 聚能之界", "Soul Core of Instability": "灵核 of 聚能之界",
    "Soul Core Of Intellect": "灵核 of Intellect", "Soul Core of Intellect": "灵核 of Intellect",
    "Soul Core Of Finesse": "灵核 of 娴熟", "Soul Core of Finesse": "灵核 of 娴熟",
    "Soul Core Of Might": "灵核 of 坚强力量", "Soul Core of Might": "灵核 of 坚强力量",
    "Eldritch Orb Of Annulment": "古灵剥离石", "Eldritch Orb of Annulment": "古灵剥离石",
    "Originators Exalted Orb": "起源者崇高石", "Originator's Exalted Orb": "起源者崇高石",
    "Awakeners Orb": "觉醒者之石", "Awakener's Orb": "觉醒者之石",
    "Shapers Exalted Orb": "塑界者的崇高石", "Shaper's Exalted Orb": "塑界者的崇高石",
    "Elders Exalted Orb": "裂界者的崇高石", "Elder's Exalted Orb": "裂界者的崇高石",
    "Warlords Exalted Orb": "督军的崇高石", "Warlord's Exalted Orb": "督军的崇高石",
    "Hunters Exalted Orb": "猎人的崇高石", "Hunter's Exalted Orb": "猎人的崇高石",
    "Crusaders Exalted Orb": "圣战者的崇高石", "Crusader's Exalted Orb": "圣战者的崇高石",
    "Redeemers Exalted Orb": "救赎者的崇高石", "Redeemer's Exalted Orb": "救赎者的崇高石",
    "Flesh Of Xesht": "薛斯的血肉", "Flesh of Xesht": "薛斯的血肉",
    "Rogues Marker": "赏金猎人印记", "Rogue's Marker": "赏金猎人印记",
    "Orb Of Unmaking": "粉碎石", "Orb of Unmaking": "粉碎石",
    "Orb Of Intention": "意念石", "Orb of Intention": "意念石",
    "Orb Of Dominance": "统御宝珠", "Orb of Dominance": "统御宝珠",
    "Mavens Orb": "贤主宝珠", "Maven's Orb": "贤主宝珠",

    # ================= 全称系列 =================
    "Mirror of Kalandra": "卡兰德的魔镜", "Mirror": "卡兰德的魔镜",
    "Mirror Shard": "卡兰德的魔镜碎片", "Stacked Deck": "未知的命运卡",
    "Ancient Orb": "远古石", "Orb of Alchemy": "点金石", "Orb of Alteration": "改造石",
    "Orb of Fusing": "链结石", "Orb of Scouring": "重铸石", "Orb of Regret": "后悔石",
    "Orb of Annulment": "剥离石", "Vaal Orb": "瓦尔宝珠", "Chromatic Orb": "幻色石",
    "Gemcutter's Prism": "宝石匠的棱镜", "Jeweller's Orb": "工匠石", "Orb of Augmentation": "增幅石",
    "Orb of Transmutation": "蜕变石", "Regal Orb": "富豪石", "Portal Scroll": "传送卷轴",
    "Scroll of Wisdom": "知识卷轴", "Armourer's Scrap": "护甲片", "Blacksmith's Whetstone": "磨刀石",
    "Glassblower's Bauble": "玻璃弹珠", "Blessed Orb": "祝福石", "Orb of Chance": "机会石",
    "Sacred Orb": "崇神石", "Instilling Orb": "灌顶石", "Enkindling Orb": "启明石",

    # ================= 高级通货 =================
    "Fracturing Orb": "破溃宝珠", "Fracturing Shard": "破溃碎片", "Tempering Orb": "回火石",
    "Tailoring Orb": "裁剪石", "Crystallised Rancour": "憎恨结晶", "Volatile Vaal Orb": "无常瓦尔宝珠",
    "Tainted Divine Teardrop": "污染神泪", "Reflecting Mist": "倒映薄雾", "Refracting Fog": "折射之雾",
    "Cluster Fog": "折射之雾", "Veiled Exalted Orb": "加密崇高石", "Veiled Chaos Orb": "加密混沌石",
    "Eldritch Chaos Orb": "古灵混沌石", "Eldritch Exalted Orb": "古灵崇高石",
    "Primordial Exalted Orb": "起源珠宝 崇高石", "Foulborn Exalted Orb": "秽生崇高石",
    "Foulborn Regal Orb": "秽生富豪石", "Tainted Exalted Orb": "污秽崇高石",
    "Tainted Chaos Orb": "污秽混沌石", "Tainted Mythic Orb": "污秽神秘石", "Tainted Chromatic Orb": "污秽幻色石",

    # ================= 古灵系列 =================
    "Exceptional Eldritch Ember": "卓越古灵余烬", "Grand Eldritch Ember": "上级古灵余烬",
    "Greater Eldritch Ember": "高级古灵余烬", "Lesser Eldritch Ember": "次级古灵余烬",
    "Exceptional Eldritch Ichor": "卓越古灵溶液", "Grand Eldritch Ichor": "上级古灵溶液",
    "Greater Eldritch Ichor": "高级古灵溶液", "Lesser Eldritch Ichor": "次级古灵溶液",

    # ================= 命能系列 =================
    "Vivid Crystallised Lifeforce": "活性黄晶命能", "Vivid Lifeforce": "活性黄晶命能",
    "Primal Crystallised Lifeforce": "原始蓝晶命能", "Primal Lifeforce": "原始蓝晶命能",
    "Wild Crystallised Lifeforce": "狂野紫晶命能", "Wild Lifeforce": "狂野紫晶命能",
    "Sacred Crystallised Lifeforce": "神圣白晶命能", "Sacred Lifeforce": "神圣白晶命能",
    "Sandswept Lifeforce": "流沙命能",

    # ================= 催化剂系列 =================
    "Prismatic Catalyst": "棱光催化剂", "Dextral Catalyst": "右旋催化剂", "Sinistral Catalyst": "左旋催化剂",
    "Fertile Catalyst": "丰沃催化剂", "Tainted Catalyst": "污秽催化剂", "Tempering Catalyst": "回火催化剂",
    "Unstable Catalyst": "不稳定的催化剂", "Turbulent Catalyst": "猛烈催化剂", "Imbued Catalyst": "灌注催化剂",
    "Noxious Catalyst": "有害催化剂", "Abrasive Catalyst": "研磨催化剂", "Intrinsic Catalyst": "内在催化剂",
    "Accelerating Catalyst": "加速催化剂",

    # ================= 碎片系列 =================
    "Alchemy Shard": "点金石碎片", "Transmutation Shard": "蜕变石碎片",
    "Chaos Orb": "混沌石", "Divine Orb": "神圣石"
}
# ==========================================

def get_league_id(target_name):
    """动态获取联赛 ID"""
    url = f"{BASE_URL}/poe1/api/economy/leagues"
    try:
        resp = curl_requests.get(url, impersonate="chrome", timeout=30)
        if resp.status_code == 200:
            leagues = resp.json()
            for lg in leagues:
                if lg.get("name") == target_name:
                    return lg["id"]
            return leagues[0]["id"] # 找不到就默认取第一个
    except Exception:
        pass
    return target_name

def get_divine_rate(league_id):
    """获取 D:C 汇率"""
    url = f"{BASE_URL}/poe1/api/economy/exchange/current/overview?league={league_id}&type=Currency"
    try:
        resp = curl_requests.get(url, impersonate="chrome", timeout=30)
        if resp.status_code == 200:
            data = resp.json()
            items = data.get("core", {}).get("items", [])
            lines = data.get("lines", [])
            divine_id = next((item["id"] for item in items if item["name"] == "Divine Orb"), None)
            if divine_id:
                for line in lines:
                    if line.get("id") == divine_id:
                        return line.get("primaryValue", 122)
    except Exception:
        pass
    return 122

def fetch_category(league_id, cat_info):
    """请求分类数据"""
    url = f"{cat_info['url']}?league={league_id}&type={cat_info['type']}"
    print(f"请求地址: {url}")
    try:
        resp = curl_requests.get(url, impersonate="chrome", timeout=30)
        if resp.status_code != 200:
            print(f"  └─> 跳过 (状态码: {resp.status_code})")
            return None
        return resp.json()
    except Exception as e:
        print(f"  └─> 请求出错: {e}")
        return None

def process_and_report(data, category_name, divine_rate, timestamp):
    """解析数据并生成 CSV"""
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

    def translate_name(en_name):
        if not en_name: return ""
        en_name = str(en_name).strip()
        return NAME_MAPPING.get(en_name, en_name)

    # 智能识别 Exchange 格式（有 core.items 嵌套）还是 Stash 格式（平铺）
    if "core" in data:
        id_to_name = {item["id"]: item["name"] for item in data["core"].get("items", [])}
        for line in lines:
            item_id = line.get("id")
            en_name = id_to_name.get(item_id) or (item_id.replace('-', ' ').title() if item_id else "")
            name = translate_name(en_name)
            price = line.get("primaryValue", 0)
            volume = line.get("volumePrimaryValue", 0)
            if name and price > 0:
                est_trades = int(volume / price)
                rows.append([timestamp, name, round(price, 2), volume, est_trades])
    else:
        for line in lines:
            en_name = line.get("name") or line.get("currencyTypeName")
            if not en_name: continue
            name = translate_name(en_name)
            price = line.get("chaosValue") or line.get("chaosEquivalent")
            if not price and line.get("divineValue"):
                price = line.get("divineValue") * divine_rate
            volume = line.get("volume") or line.get("count") or 0
            if name and price and price > 0:
                est_trades = int(volume / price)
                rows.append([timestamp, name, round(price, 2), volume, est_trades])

    if rows:
        rows.sort(key=lambda x: x[4], reverse=True)  # 按成交量降序
        
    with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    print(f"  └─> 报表生成成功，共 {len(rows)} 条数据。")

def main():
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    
    league_id = get_league_id(LEAGUE_NAME)
    divine_rate = get_divine_rate(league_id)
    print(f"当前赛季 [{league_id}]，D:C 汇率为 1:{divine_rate}")
    
    for cat_name, cat_info in CATEGORIES.items():
        print(f"正在抓取: {cat_name}...")
        data = fetch_category(league_id, cat_info)
        process_and_report(data, cat_name, divine_rate, timestamp)

if __name__ == "__main__":
    main()
