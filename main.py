import csv
import os
from datetime import datetime
from curl_cffi import requests as curl_requests

# ================= 配置区 =================
LEAGUE_NAME = "Covens"
BASE_URL = "https://poe.ninja"

CATEGORIES = {
    "Currency": {"url": f"{BASE_URL}/poe1/api/economy/exchange/current/overview", "type": "Currency"},
    "Fragments": {"url": f"{BASE_URL}/poe1/api/economy/exchange/current/overview", "type": "Fragment"},
    "DivinationCards": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "DivinationCard"},
    "Resonators": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "Resonator"},
    "Essences": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "Essence"},
    "Fossils": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "Fossil"},
    "Oils": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "Oil"},
    "Runegrafts": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "Runegraft"},
    "Tattoos": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "Tattoo"},
}

# 📖 超级汉化字典（全量补齐）
NAME_MAPPING = {
    # --- 命运卡补充 ---
    "The King's Blade": "国王之刃",
    "The 虚空": "虚空", "The Void": "虚空",
    "The 裂隙": "裂隙", "The Breach": "裂隙",
    "The Aspirant": "志在必得",
    "能量 Sword": "能量之剑", "Energy Sword": "能量之剑",
    "The Harvester": "收获者",
    "Pearls Before Swine": "明珠暗投",
    
    # --- 碎片补充 ---
    "Royal Visage": "皇家面容",

    # --- 精华全量补齐 (带 Of) ---
    "Screaming Essence Of Zeal": "热情之咆哮精华", "Screaming Essence Of Suffering": "苦难之咆哮精华",
    "Screaming Essence Of Hatred": "憎恨之咆哮精华", "Screaming Essence Of Greed": "贪婪之咆哮精华",
    "Screaming Essence Of Scorn": "傲视之咆哮精华", "Screaming Essence Of Fear": "恐惧之咆哮精华",
    "Screaming Essence Of Contempt": "轻视之咆哮精华", "Screaming Essence Of Anger": "愤怒之咆哮精华",
    "Screaming Essence Of Wrath": "雷霆之咆哮精华", "Screaming Essence Of Woe": "悲痛之咆哮精华",
    "Screaming Essence Of Anguish": "煎熬之咆哮精华", "Screaming Essence Of Sorrow": "哀惜之咆哮精华",
    "Screaming Essence Of Torment": "折磨之咆哮精华", "Screaming Essence Of Envy": "忌妒之咆哮精华",
    "Screaming Essence Of Rage": "肆虐之咆哮精华", "Screaming Essence Of Spite": "刻毒之咆哮精华",
    "Screaming Essence Of Dread": "忌惮之咆哮精华", "Screaming Essence Of Doubt": "疑惑之咆哮精华",
    "Screaming Essence Of Loathing": "厌恶之咆哮精华", "Screaming Essence Of Misery": "凄惨之咆哮精华",
    "Wailing Essence Of Contempt": "轻视之哀嚎精华", "Wailing Essence Of Suffering": "苦难之哀嚎精华",
    "Wailing Essence Of Zeal": "热情之哀嚎精华", "Wailing Essence Of Anguish": "煎熬之哀嚎精华",
    "Wailing Essence Of Wrath": "雷霆之哀嚎精华", "Wailing Essence Of Hatred": "憎恨之哀嚎精华",
    "Wailing Essence Of Fear": "恐惧之哀嚎精华", "Wailing Essence Of Greed": "贪婪之哀嚎精华",
    "Wailing Essence Of Loathing": "厌恶之哀嚎精华", "Wailing Essence Of Sorrow": "哀惜之哀嚎精华",
    "Wailing Essence Of Spite": "刻毒之哀嚎精华", "Wailing Essence Of Woe": "悲痛之哀嚎精华",
    "Wailing Essence Of Anger": "愤怒之哀嚎精华",
    "Weeping Essence Of Wrath": "雷霆之啼泣精华", "Weeping Essence Of Fear": "恐惧之啼泣精华",
    "Weeping Essence Of Anger": "愤怒之啼泣精华", "Weeping Essence Of Contempt": "轻视之啼泣精华",
    "Weeping Essence Of Hatred": "憎恨之啼泣精华", "Weeping Essence Of Rage": "肆虐之啼泣精华",
    "Weeping Essence Of Sorrow": "哀惜之啼泣精华", "Weeping Essence Of Greed": "贪婪之啼泣精华",
    "Weeping Essence Of Suffering": "苦难之啼泣精华", "Weeping Essence Of Torment": "折磨之啼泣精华",
    "Weeping Essence Of Woe": "悲痛之啼泣精华",
    "Muttering Essence Of Greed": "贪婪之呢喃精华", "Muttering Essence Of Fear": "恐惧之呢喃精华",
    "Muttering Essence Of Sorrow": "哀惜之呢喃精华", "Muttering Essence Of Contempt": "轻视之呢喃精华",
    "Muttering Essence Of Woe": "悲痛之呢喃精华",
    "Whispering Essence Of Hatred": "憎恨之低语精华", "Whispering Essence Of Woe": "悲痛之低语精华",
    "Whispering Essence Of Contempt": "轻视之低语精华", "Whispering Essence Of Greed": "贪婪之低语精华",

    # --- 精华普通版补漏 ---
    "Essence of Desolation": "哀恸精华", "Deafening Essence of Scorn": "傲视之破空精华",
    "Deafening Essence of Zeal": "热情之破空精华", "Essence of Trickery": "诡计精华",
    "Deafening Essence of Woe": "悲痛之破空精华", "Essence of Horror": "极恐精华",
    "Deafening Essence of Contempt": "轻视之破空精华", "Deafening Essence of Rage": "肆虐之破空精华",
    "Deafening Essence of Envy": "忌妒之破空精华", "Deafening Essence of Loathing": "厌恶之破空精华",
    "Deafening Essence of Torment": "折磨之破空精华", "Deafening Essence of Spite": "刻毒之破空精华",
    "Essence of Delirium": "谵妄精华", "Deafening Essence of Fear": "恐惧之破空精华",
    "Deafening Essence of Hatred": "憎恨之破空精华", "Deafening Essence of Sorrow": "哀惜之破空精华",
    "Deafening Essence of Wrath": "雷霆之破空精华", "Deafening Essence of Anger": "愤怒之破空精华",
    "Deafening Essence of Misery": "凄惨之破空精华", "Deafening Essence of Doubt": "疑惑之破空精华",
    "Deafening Essence of Suffering": "苦难之破空精华", "Deafening Essence of Dread": "忌惮之破空精华",
    "Deafening Essence of Greed": "贪婪之破空精华", "Deafening Essence of Anguish": "煎熬之破空精华",
    "Essence of Hysteria": "浮夸精华", "Essence of Insanity": "错乱精华",
    "Shrieking Essence of Zeal": "热情之尖啸精华", "Shrieking Essence of Scorn": "傲视之尖啸精华",
    "Shrieking Essence of Envy": "忌妒之尖啸精华", "Shrieking Essence of Rage": "肆虐之尖啸精华",
    "Shrieking Essence of Contempt": "轻视之尖啸精华", "Shrieking Essence of Woe": "悲痛之尖啸精华",
    "Shrieking Essence of Spite": "刻毒之尖啸精华", "Shrieking Essence of Torment": "折磨之尖啸精华",
    "Shrieking Essence of Loathing": "厌恶之尖啸精华", "Shrieking Essence of Greed": "贪婪之尖啸精华",
    "Shrieking Essence of Sorrow": "哀惜之尖啸精华", "Shrieking Essence of Fear": "恐惧之尖啸精华",
    "Shrieking Essence of Suffering": "苦难之尖啸精华", "Shrieking Essence of Hatred": "憎恨之尖啸精华",
    "Shrieking Essence of Anger": "愤怒之尖啸精华", "Shrieking Essence of Doubt": "疑惑之尖啸精华",
    "Shrieking Essence of Wrath": "雷霆之尖啸精华", "Shrieking Essence of Misery": "凄惨之尖啸精华",
    "Shrieking Essence of Dread": "忌惮之尖啸精华", "Shrieking Essence of Anguish": "煎熬之尖啸精华",

    # --- 碎片全量补齐 ---
    "Simulacrum Splinter": "梦魇拟像裂片", "Valdos Puzzle Box": "瓦尔多的谜之匣",
    "Reality Fragment": "现实碎片", "Devouring Fragment": "灭界碎片",
    "Awakening Fragment": "觉醒碎片", "Blazing Fragment": "焚焰碎片",
    "Decaying Fragment": "枯败碎片", "Synthesising Fragment": "追忆碎片",
    "An Audience With The King": "谒王之约", "Divine Vessel": "禁灵之瓶",
    "Voidborn Reliquary Key": "圣物厅钥匙：虚空血脉", "Timeless Karui Emblem": "永恒卡鲁印记",
    "Hivebrain Gland": "虫脑腺体", "Timeless Eternal Emblem": "永恒帝国印记",
    "Timeless Templar Emblem": "永恒圣堂印记", "Timeless Vaal Emblem": "永恒瓦尔印记",
    "Timeless Maraketh Emblem": "永恒马拉克斯印记", "Simulacrum": "梦魇拟像",
    "Reverent Fragment": "虔敬碎片", "The Black Barya": "漆黑巴雅",
    "Lonely Fragment": "孤寂碎片", "Timeless Vaal Splinter": "永恒瓦尔裂片",
    "Memory Of Reverence": "敬仰之回忆", "Ritual Vessel": "驱灵法器",
    "The Mavens Writ": "贤主敕令", "Traumatic Fragment": "创痛碎片",
    "Echo Of Reverence": "敬仰之回响", "Cursed Poppet": "诅咒 Poppet",
    "Timeless Karui Splinter": "永恒卡鲁裂片", "Cosmic Fragment": "寰宇碎片",
    "Crescent Splinter": "新月裂片", "Timeless Templar Splinter": "永恒圣堂裂片",
    "Timeless Eternal Empire Splinter": "永恒帝国裂片", "Minot": "记忆碎片(牛头人)", 
    "Droxs Crest": "狄洛克斯之冠", "Fragment Of Enslavement": "裂界守卫：奴役碎片", 
    "Hydra": "记忆碎片(九头蛇)", "Fragment Of Purification": "裂界守卫：净世碎片", 
    "Al Hezmins Crest": "阿尔赫兹敏之冠", "Phoenix": "记忆碎片(不死鸟)", 
    "Fragment Of Eradication": "裂界守卫：寂灭碎片", "Veritanias Crest": "维利塔妮娅之冠", 
    "Barans Crest": "巴兰之冠", "Chimer": "记忆碎片(奇美拉)", "Fragment Of Constriction": "裂界守卫：约束碎片",
    "Sacred Blossom": "神圣之花", "Timeless Maraketh Splinter": "永恒马拉克斯裂片",
    "Fragment Of Emptiness": "空虚碎片", "Fragment Of Terror": "恐怖碎片",
    "Fragment Of Knowledge": "知识碎片", "Fragment Of Shape": "塑形碎片",
    "Syndicate Medallion": "辛迪加徽章", "Ritual Splinter": "驱灵裂片",
    "Echo Of Trauma": "创伤之回响", "Echo Of Loneliness": "孤寂之回响",
    "Memory Of Loneliness": "孤寂之回忆", "Memory Of Trauma": "创伤之回忆",
    "Zoraths Eye Of Malevolence": "Zorath's Eye of 怨毒光环", "Zoraths Eye Of Authority": "Zorath's Eye of 权威",
    "Zoraths Eye Of The Endless": "Zorath's Eye 无穷之", "Zoraths Eye Of The Inevitable": "Zorath's Eye of the Inevitable",
    
    # --- 通货及缩写 ---
    "Alt": "改造石", "Fusing": "链结石", "Jewellers": "工匠石", "Alch": "点金石",
    "Scour": "重铸石", "Transmute": "蜕变石", "Portal": "传送卷轴", "Vaal": "瓦尔宝珠",
    "Aug": "增幅石", "Chrome": "幻色石", "Wisdom": "知识卷轴", "Exalted": "崇高石",
    "Gcp": "宝石匠的棱镜", "Regret": "后悔石", "Scrap": "护甲片", "Bauble": "玻璃弹珠",
    "Regal": "富豪石", "Annul": "剥离石", "Chance": "机会石", "Whetstone": "磨刀石", "Blessed": "祝福石",
    "Mirror of Kalandra": "卡兰德的魔镜", "Mirror": "卡兰德的魔镜", "Mirror Shard": "卡兰德的魔镜碎片",
    "Stacked Deck": "未知的命运卡", "Ancient Orb": "远古石", "Orb of Alchemy": "点金石",
    "Orb of Alteration": "改造石", "Orb of Fusing": "链结石", "Orb of Scouring": "重铸石",
    "Orb of Regret": "后悔石", "Orb of Annulment": "剥离石", "Vaal Orb": "瓦尔宝珠",
    "Chromatic Orb": "幻色石", "Gemcutter's Prism": "宝石匠的棱镜", "Jeweller's Orb": "工匠石",
    "Orb of Augmentation": "增幅石", "Orb of Transmutation": "蜕变石", "Regal Orb": "富豪石",
    "Portal Scroll": "传送卷轴", "Scroll of Wisdom": "知识卷轴", "Armourer's Scrap": "护甲片",
    "Blacksmith's Whetstone": "磨刀石", "Glassblower's Bauble": "玻璃弹珠", "Blessed Orb": "祝福石",
    "Orb of Chance": "机会石", "Sacred Orb": "崇神石", "Instilling Orb": "灌顶石", "Enkindling Orb": "启明石",
    "Fracturing Orb": "破溃宝珠", "Fracturing Shard": "破溃碎片", "Tempering Orb": "回火石",
    "Tailoring Orb": "裁剪石", "Crystallised Rancour": "憎恨结晶", "Volatile Vaal Orb": "无常瓦尔宝珠",
    "Tainted Divine Teardrop": "污染神泪", "Reflecting Mist": "倒映薄雾", "Refracting Fog": "折射之雾",
    "Cluster Fog": "折射之雾", "Veiled Exalted Orb": "加密崇高石", "Veiled Chaos Orb": "加密混沌石",
    "Eldritch Chaos Orb": "古灵混沌石", "Eldritch Exalted Orb": "古灵崇高石",
    "Primordial Exalted Orb": "起源珠宝 崇高石", "Foulborn Exalted Orb": "秽生崇高石",
    "Foulborn Regal Orb": "秽生富豪石", "Tainted Exalted Orb": "污秽崇高石",
    "Tainted Chaos Orb": "污秽混沌石", "Tainted Mythic Orb": "污秽神秘石", "Tainted Chromatic Orb": "污秽幻色石",
    "Exceptional Eldritch Ember": "卓越古灵余烬", "Grand Eldritch Ember": "上级古灵余烬",
    "Greater Eldritch Ember": "高级古灵余烬", "Lesser Eldritch Ember": "次级古灵余烬",
    "Exceptional Eldritch Ichor": "卓越古灵溶液", "Grand Eldritch Ichor": "上级古灵溶液",
    "Greater Eldritch Ichor": "高级古灵溶液", "Lesser Eldritch Ichor": "次级古灵溶液",
    "Vivid Crystallised Lifeforce": "活性黄晶命能", "Vivid Lifeforce": "活性黄晶命能",
    "Primal Crystallised Lifeforce": "原始蓝晶命能", "Primal Lifeforce": "原始蓝晶命能",
    "Wild Crystallised Lifeforce": "狂野紫晶命能", "Wild Lifeforce": "狂野紫晶命能",
    "Sacred Crystallised Lifeforce": "神圣白晶命能", "Sacred Lifeforce": "神圣白晶命能",
    "Sandswept Lifeforce": "流沙命能", "Prismatic Catalyst": "棱光催化剂",
    "Dextral Catalyst": "右旋催化剂", "Sinistral Catalyst": "左旋催化剂",
    "Fertile Catalyst": "丰沃催化剂", "Tainted Catalyst": "污秽催化剂",
    "Tempering Catalyst": "回火催化剂", "Unstable Catalyst": "不稳定的催化剂",
    "Turbulent Catalyst": "猛烈催化剂", "Imbued Catalyst": "灌注催化剂",
    "Noxious Catalyst": "有害催化剂", "Abrasive Catalyst": "研磨催化剂",
    "Intrinsic Catalyst": "内在催化剂", "Accelerating Catalyst": "加速催化剂",
    "Alchemy Shard": "点金石碎片", "Transmutation Shard": "蜕变石碎片",
    "Chaos Orb": "混沌石", "Divine Orb": "神圣石",
    "Hinekoras Lock": "辛格拉的发辫", "Hinekora's Lock": "辛格拉的发辫",
    "Orb Of Conflict": "冲突石", "Orb of Conflict": "冲突石", "Tainted Divine Orb": "污秽神圣石",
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
    
    # --- 其他分类 (化石、圣油、纹身、符文) ---
    "Hollow Fossil": "镂空化石", "Faceted Fossil": "棱面化石", "Fractured Fossil": "分裂化石",
    "Glyphic Fossil": "雕刻化石", "Sanctified Fossil": "圣洁化石", "Shuddering Fossil": "震颤化石",
    "Opulent Fossil": "丰裕化石", "Corroded Fossil": "腐蚀化石", "Dense Fossil": "致密化石",
    "Bloodstained Fossil": "溅血化石", "Bound Fossil": "绑缚化石", "Metallic Fossil": "金属化石",
    "Fundamental Fossil": "根基化石", "Deft Fossil": "机巧化石", "Pristine Fossil": "原始化石",
    "Jagged Fossil": "锯齿化石", "Lucent Fossil": "透光化石", "Aetheric Fossil": "以太化石",
    "Prismatic Fossil": "五彩化石", "Scorched Fossil": "炽炎化石", "Aberrant Fossil": "畸变化石",
    "Frigid Fossil": "冰冽化石", "Gilded Fossil": "镶金化石", "Serrated Fossil": "狼牙化石",
    "Tangled Fossil": "纠缠化石",
    "Prismatic Oil": "虹彩圣油", "Tainted Oil": "污秽圣油", "Golden Oil": "金色圣油",
    "Silver Oil": "白银圣油", "Opalescent Oil": "乳白圣油", "Black Oil": "漆黑圣油",
    "Reflective Oil": "反光圣油", "Crimson Oil": "绯红圣油", "Violet Oil": "紫色圣油",
    "Teal Oil": "水蓝圣油", "Indigo Oil": "靛青圣油", "Verdant Oil": "翠绿圣油",
    "Azure Oil": "天蓝圣油", "Sepia Oil": "墨色圣油", "Amber Oil": "琥珀圣油", "Clear Oil": "清澈圣油",
    "Prime Chaotic Resonator": "威能混乱共振器", "Powerful Chaotic Resonator": "巨能混乱共振器",
    "Primitive Chaotic Resonator": "原始混乱共振器", "Potent Chaotic Resonator": "强能混乱共振器"
}

def get_league_id(target_name):
    url = f"{BASE_URL}/poe1/api/economy/leagues"
    try:
        resp = curl_requests.get(url, impersonate="chrome", timeout=30)
        if resp.status_code == 200:
            leagues = resp.json()
            for lg in leagues:
                if lg.get("name") == target_name:
                    return lg["id"]
            return leagues[0]["id"]
    except Exception:
        pass
    return target_name

def get_divine_rate(league_id):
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
        # 1. 尝试直接匹配
        if en_name in NAME_MAPPING:
            return NAME_MAPPING[en_name]
        # 2. 尝试首字母大写的 'Of' 替换为小写
        en_name_of = en_name.replace(" Of ", " of ")
        if en_name_of in NAME_MAPPING:
            return NAME_MAPPING[en_name_of]
        # 3. 处理碎片前缀被截断的特殊情况 (例如 Offer Dedication 被截断为 Offer)
        if en_name == "Offer":
            # 在截断时无法区分具体是哪个，默认加上一个通用说明或者尝试判断价格，但这里直接统一为“女神祭品系列”
            return "女神祭品(系列)"
        # 4. 没找到，原样返回
        return en_name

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
                rows.append([timestamp, name, round(price, 4), volume, est_trades])
    else:
        for line in lines:
            en_name = line.get("name") or line.get("currencyTypeName")
            if not en_name: continue
            name = translate_name(en_name)
            price = line.get("chaosValue") or line.get("chaosEquivalent")
            if not price and line.get("divineValue"):
                price = line.get("divineValue") * divine_rate
            volume = line.get("count") or line.get("volume") or 0
            if name and price and price > 0:
                est_trades = int(volume / price)
                rows.append([timestamp, name, round(price, 4), volume, est_trades])

    if rows:
        rows.sort(key=lambda x: x[4], reverse=True)
        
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
