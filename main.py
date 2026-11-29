import csv
import os
from datetime import datetime
from curl_cffi import requests as curl_requests

# ================= 配置区 =================
LEAGUE_NAME = "Covens"
BASE_URL = "https://poe.ninja"

# 精准区分两套 API 接口
CATEGORIES = {
    # 通货与碎片：走新版 exchange 端点
    "Currency": {"url": f"{BASE_URL}/poe1/api/economy/exchange/current/overview", "type": "Currency"},
    "Fragments": {"url": f"{BASE_URL}/poe1/api/economy/exchange/current/overview", "type": "Fragment"},
    
    # 物品类：走经典 itemoverview 端点
    "DivinationCards": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "DivinationCard"},
    "Resonators": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "Resonator"},
    "Essences": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "Essence"},
    "Fossils": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "Fossil"},
    "Oils": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "Oil"},
    "Runegrafts": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "Runegraft"},
    "Tattoos": {"url": f"{BASE_URL}/api/data/itemoverview", "type": "Tattoo"},
}

# 📖 终极汉化字典（根据你提供的文本补充了大量新物品）
NAME_MAPPING = {
    # --- 纹身 Tattoos ---
    "Tattoo of the Arohongui Shaman": "亚欧红古萨满的文身", "Journey Tattoo of the Mind": "意志的旅途文身",
    "Tattoo of the Valako Shieldbearer": "瓦拉克盾卫的文身", "Journey Tattoo of the Soul": "灵魂的旅途文身",
    "Tattoo of the Ramako Shaman": "雷默科萨满的文身", "Tattoo of the Ramako Sniper": "雷默科狙击手的文身",
    "Tattoo of the Ngamahu Warmonger": "努葛玛呼好战者的文身", "Tattoo of the Ngamahu Firewalker": "努葛玛呼烈焰行者的文身",
    "Journey Tattoo of the Body": "身躯的旅途文身", "Tattoo of the Arohongui Moonwarden": "亚欧红古月之守卫的文身",
    "Tattoo of the Arohongui Warrior": "亚欧红古战士的文身", "Tattoo of the Ramako Fleetfoot": "雷默科捷足者的文身",
    "Tattoo of the Arohongui Scout": "亚欧红古斥候的文身", "Tattoo of the Arohongui Warmonger": "亚欧红古好战者的文身",
    "Tattoo of the Tukohama Warcaller": "图克哈玛战争司号的文身", "Tattoo of the Hinekora Warrior": "辛格拉战士的文身",
    "Tattoo of the Rongokurai Turtle": "隆戈库莱巨龟的文身", "Tattoo of the Ramako Archer": "雷默科弓手的文身",
    "Tattoo of the Ramako Scout": "雷默科斥候的文身", "Tattoo of the Hinekora Storyteller": "辛格拉说书人的文身",
    "Tattoo of the Valako Stormrider": "瓦拉克驭雷者的文身", "Tattoo of the Valako Scout": "瓦拉克斥候的文身",
    "Tattoo of the Valako Warrior": "瓦拉克战士的文身", "Tattoo of the Ngamahu Warrior": "努葛玛呼战士的文身",
    "Tattoo of the Ngamahu Shaman": "努葛玛呼萨满的文身", "Tattoo of the Ngamahu Woodcarver": "努葛玛呼木匠的文身",
    "Tattoo of the Valako Shaman": "瓦拉克萨满的文身", "Tattoo of the Tasalio Scout": "塔萨里奥斥候的文身",
    "Tattoo of the Tawhoa Herbalist": "塔赫亚草药师的文身", "Tattoo of the Tukohama Shaman": "图克哈玛萨满的文身",
    "Tattoo of the Tukohama Warmonger": "图克哈玛好战者的文身", "Tattoo of the Tawhoa Shaman": "塔赫亚萨满的文身",
    "Tattoo of the Kitava Shaman": "奇塔弗萨满的文身", "Tattoo of the Tasalio Tideshifter": "塔萨里奥潮汐变换者的文身",
    "Tattoo of the Hinekora Warmonger": "辛格拉好战者的文身", "Tattoo of the Kitava Warrior": "奇塔弗战士的文身",
    "Tattoo of the Rongokurai Warrior": "隆戈库莱战士的文身", "Tattoo of the Tasalio Warrior": "塔萨里奥战士的文身",
    "Tattoo of the Hinekora Deathwarden": "辛格拉死亡守卫的文身", "Tattoo of the Hinekora Shaman": "辛格拉萨满的文身",
    "Tattoo of the Tawhoa Naturalist": "塔赫亚自然术士的文身", "Tattoo of the Kitava Heart Eater": "奇塔弗吞心者的文身",
    "Tattoo of the Tawhoa Scout": "塔赫亚斥候的文身", "Tattoo of the Rongokurai Guard": "隆戈库莱守卫的文身",
    "Tattoo of the Tawhoa Warrior": "塔赫亚战士的文身", "Tattoo of the Kitava Rebel": "奇塔弗义军的文身",
    "Tattoo of the Tasalio Bladedancer": "塔萨里奥剑舞者的文身", "Tattoo of the Kitava Blood Drinker": "奇塔弗汲血者的文身",
    "Tattoo of the Tasalio Shaman": "塔萨里奥萨满的文身", "Tattoo of the Rongokurai Goliath": "隆戈库莱巨人的文身",
    "Tattoo of the Tukohama Warrior": "图克哈玛战士的文身", "Tattoo of the Tukohama Brawler": "图克哈玛斗士的文身",
    "Tattoo of the Rongokurai Brute": "隆戈库莱野蛮人的文身",

    # --- 符文移植 Runegrafts ---
    "Runegraft of the Warp": "曲空之符文嵌板", "Runegraft of the Angler": "渔夫之符文嵌板",
    "Runegraft of the Fortress": "堡垒之符文嵌板", "Runegraft of Treachery": "背叛之符文嵌板",
    "Runegraft of Gemcraft": "宝石工艺之符文嵌板", "Runegraft of the Jeweller": "珠宝匠之符文嵌板",
    "Runegraft of the River": "河川之符文嵌板", "Runegraft of the Sinistral": "左旋之符文嵌板",
    "Runegraft of Stability": "稳定之符文嵌板", "Runegraft of the Bound": "束缚之符文嵌板",
    "Runegraft of Refraction": "折射之符文嵌板", "Runegraft of Fury": "狂怒之符文嵌板",
    "Runegraft of the Combatant": "战士之符文嵌板", "Runegraft of the Novamark": "新星印记之符文嵌板",
    "Runegraft of Restitching": "缝合之符文嵌板", "Runegraft of Connection": "联结之符文嵌板",
    "Runegraft of the Agile": "灵巧之符文嵌板", "Runegraft of Bellows": "咆哮之符文嵌板",
    "Runegraft of Suffering": "苦难之符文嵌板", "Runegraft of Blasphemy": "渎神之符文嵌板",
    "Runegraft of the Witchmark": "女巫印记之符文嵌板", "Runegraft of Quaffing": "畅饮之符文嵌板",
    "Runegraft of the Imbued": "灌注之符文嵌板", "Runegraft of the Soulwick": "魂芯之符文嵌板",
    "Runegraft of Rotblood": "腐血之符文嵌板", "Runegraft of Loyalty": "忠诚之符文嵌板",
    "Runegraft of Resurgence": "复苏之符文嵌板", "Runegraft of Time": "时光之符文嵌板",
    "Runegraft of Rallying": "奋锐之符文嵌板", "Runegraft of the Spellbound": "着魔之符文嵌板",
    "Runegraft of Consecration": "奉献之符文嵌板",

    # --- 精油 Oils ---
    "Prismatic Oil": "虹彩圣油", "Tainted Oil": "污秽圣油", "Golden Oil": "金色圣油",
    "Silver Oil": "白银圣油", "Opalescent Oil": "乳白圣油", "Black Oil": "漆黑圣油",
    "Reflective Oil": "反光圣油", "Crimson Oil": "绯红圣油", "Violet Oil": "紫色圣油",
    "Teal Oil": "水蓝圣油", "Indigo Oil": "靛青圣油", "Verdant Oil": "翠绿圣油",
    "Azure Oil": "天蓝圣油", "Sepia Oil": "墨色圣油", "Amber Oil": "琥珀圣油",
    "Clear Oil": "清澈圣油",

    # --- 化石 Fossils ---
    "Hollow Fossil": "镂空化石", "Faceted Fossil": "棱面化石", "Fractured Fossil": "分裂化石",
    "Glyphic Fossil": "雕刻化石", "Sanctified Fossil": "圣洁化石", "Shuddering Fossil": "震颤化石",
    "Opulent Fossil": "丰裕化石", "Corroded Fossil": "腐蚀化石", "Dense Fossil": "致密化石",
    "Bloodstained Fossil": "溅血化石", "Bound Fossil": "绑缚化石", "Metallic Fossil": "金属化石",
    "Fundamental Fossil": "根基化石", "Deft Fossil": "机巧化石", "Pristine Fossil": "原始化石",
    "Jagged Fossil": "锯齿化石", "Lucent Fossil": "透光化石", "Aetheric Fossil": "以太化石",
    "Prismatic Fossil": "五彩化石", "Scorched Fossil": "炽炎化石", "Aberrant Fossil": "畸变化石",
    "Frigid Fossil": "冰冽化石", "Gilded Fossil": "镶金化石", "Serrated Fossil": "狼牙化石",
    "Tangled Fossil": "纠缠化石",

    # --- 精华 Essences (只取了你截图中出现的常用精华) ---
    "Essence of Desolation": "哀恸精华", "Deafening Essence of Scorn": "傲视之破空精华",
    "Deafening Essence of Zeal": "热情之破空精华", "Essence of Trickery": "诡计精华",
    "Weeping Essence of Fear": "恐惧之啼泣精华", "Muttering Essence of Fear": "恐惧之呢喃精华",
    "Deafening Essence of Woe": "悲痛之破空精华", "Essence of Horror": "极恐精华",
    "Deafening Essence of Contempt": "轻视之破空精华", "Deafening Essence of Rage": "肆虐之破空精华",
    "Deafening Essence of Envy": "忌妒之破空精华", "Deafening Essence of Loathing": "厌恶之破空精华",
    "Deafening Essence of Torment": "折磨之破空精华", "Deafening Essence of Spite": "刻毒之破空精华",
    "Muttering Essence of Contempt": "轻视之呢喃精华", "Essence of Delirium": "谵妄精华",
    "Deafening Essence of Fear": "恐惧之破空精华", "Deafening Essence of Hatred": "憎恨之破空精华",
    "Deafening Essence of Sorrow": "哀惜之破空精华", "Deafening Essence of Wrath": "雷霆之破空精华",
    "Deafening Essence of Anger": "愤怒之破空精华", "Deafening Essence of Misery": "凄惨之破空精华",
    "Deafening Essence of Doubt": "疑惑之破空精华", "Deafening Essence of Suffering": "苦难之破空精华",
    "Deafening Essence of Dread": "忌惮之破空精华", "Deafening Essence of Greed": "贪婪之破空精华",
    "Deafening Essence of Anguish": "煎熬之破空精华", "Wailing Essence of Hatred": "憎恨之哀嚎精华",
    "Essence of Hysteria": "浮夸精华", "Essence of Insanity": "错乱精华",
    "Shrieking Essence of Zeal": "热情之尖啸精华", "Shrieking Essence of Scorn": "傲视之尖啸精华",
    "Whispering Essence of Contempt": "轻视之低语精华", "Wailing Essence of Contempt": "轻视之哀嚎精华",
    "Wailing Essence of Loathing": "厌恶之哀嚎精华", "Shrieking Essence of Envy": "忌妒之尖啸精华",
    "Wailing Essence of Fear": "恐惧之哀嚎精华", "Shrieking Essence of Rage": "肆虐之尖啸精华",
    "Shrieking Essence of Contempt": "轻视之尖啸精华", "Shrieking Essence of Woe": "悲痛之尖啸精华",
    "Shrieking Essence of Spite": "刻毒之尖啸精华", "Weeping Essence of Wrath": "雷霆之啼泣精华",
    "Wailing Essence of Greed": "贪婪之哀嚎精华", "Wailing Essence of Wrath": "雷霆之哀嚎精华",
    "Weeping Essence of Contempt": "轻视之啼泣精华", "Shrieking Essence of Torment": "折磨之尖啸精华",
    "Screaming Essence of Zeal": "热情之咆哮精华", "Shrieking Essence of Loathing": "厌恶之尖啸精华",
    "Wailing Essence of Anguish": "煎熬之哀嚎精华", "Shrieking Essence of Greed": "贪婪之尖啸精华",
    "Shrieking Essence of Sorrow": "哀惜之尖啸精华", "Screaming Essence of Scorn": "傲视之咆哮精华",
    "Shrieking Essence of Fear": "恐惧之尖啸精华", "Shrieking Essence of Suffering": "苦难之尖啸精华",
    "Shrieking Essence of Hatred": "憎恨之尖啸精华", "Shrieking Essence of Anger": "愤怒之尖啸精华",
    "Wailing Essence of Anger": "愤怒之哀嚎精华", "Muttering Essence of Greed": "贪婪之呢喃精华",
    "Shrieking Essence of Doubt": "疑惑之尖啸精华", "Shrieking Essence of Wrath": "雷霆之尖啸精华",
    "Screaming Essence of Envy": "忌妒之咆哮精华", "Screaming Essence of Dread": "忌惮之咆哮精华",
    "Shrieking Essence of Misery": "凄惨之尖啸精华", "Shrieking Essence of Dread": "忌惮之尖啸精华",
    "Muttering Essence of Anger": "愤怒之呢喃精华", "Muttering Essence of Sorrow": "哀惜之呢喃精华",
    "Muttering Essence of Woe": "悲痛之呢喃精华", "Wailing Essence of Spite": "刻毒之哀嚎精华",
    "Weeping Essence of Greed": "贪婪之啼泣精华", "Weeping Essence of Rage": "肆虐之啼泣精华",
    "Weeping Essence of Sorrow": "哀惜之啼泣精华", "Weeping Essence of Suffering": "苦难之啼泣精华",
    "Weeping Essence of Torment": "折磨之啼泣精华", "Weeping Essence of Woe": "悲痛之啼泣精华",
    "Whispering Essence of Greed": "贪婪之低语精华", "Whispering Essence of Hatred": "憎恨之低语精华",
    "Whispering Essence of Woe": "悲痛之低语精华", "Shrieking Essence of Anguish": "煎熬之尖啸精华",
    "Wailing Essence of Zeal": "热情之哀嚎精华", "Screaming Essence of Anger": "愤怒之咆哮精华",
    "Screaming Essence of Contempt": "轻视之咆哮精华", "Wailing Essence of Suffering": "苦难之哀嚎精华",
    "Screaming Essence of Woe": "悲痛之咆哮精华", "Screaming Essence of Rage": "肆虐之咆哮精华",
    "Screaming Essence of Greed": "贪婪之咆哮精华", "Screaming Essence of Hatred": "憎恨之咆哮精华",
    "Screaming Essence of Sorrow": "哀惜之咆哮精华", "Screaming Essence of Torment": "折磨之咆哮精华",
    "Screaming Essence of Anguish": "煎熬之咆哮精华", "Screaming Essence of Fear": "恐惧之咆哮精华",
    "Screaming Essence of Doubt": "疑惑之咆哮精华", "Screaming Essence of Wrath": "雷霆之咆哮精华",
    "Screaming Essence of Misery": "凄惨之咆哮精华", "Screaming Essence of Suffering": "苦难之咆哮精华",
    "Screaming Essence of Spite": "刻毒之咆哮精华", "Weeping Essence of Anger": "愤怒之啼泣精华",
    "Weeping Essence of Hatred": "憎恨之啼泣精华", "Screaming Essence of Loathing": "厌恶之咆哮精华",

    # --- 共振器 Resonators ---
    "Prime Chaotic Resonator": "威能混乱共振器", "Powerful Chaotic Resonator": "巨能混乱共振器",
    "Primitive Chaotic Resonator": "原始混乱共振器", "Potent Chaotic Resonator": "强能混乱共振器",

    # --- 缩写系列 (通货简写) ---
    "Alt": "改造石", "Fusing": "链结石", "Jewellers": "工匠石", "Alch": "点金石",
    "Scour": "重铸石", "Transmute": "蜕变石", "Portal": "传送卷轴", "Vaal": "瓦尔宝珠",
    "Aug": "增幅石", "Chrome": "幻色石", "Wisdom": "知识卷轴", "Exalted": "崇高石",
    "Gcp": "宝石匠的棱镜", "Regret": "后悔石", "Scrap": "护甲片", "Bauble": "玻璃弹珠",
    "Regal": "富豪石", "Annul": "剥离石", "Chance": "机会石", "Whetstone": "磨刀石", "Blessed": "祝福石",
    
    # --- 通货全称 ---
    "Mirror of Kalandra": "卡兰德的魔镜", "Mirror": "卡兰德的魔镜", "Mirror Shard": "卡兰德的魔镜碎片",
    "Stacked Deck": "未知的命运卡", "Ancient Orb": "远古石", "Orb of Alchemy": "点金石",
    "Orb of Alteration": "改造石", "Orb of Fusing": "链结石", "Orb of Scouring": "重铸石",
    "Orb of Regret": "后悔石", "Orb of Annulment": "剥离石", "Vaal Orb": "瓦尔宝珠",
    "Chromatic Orb": "幻色石", "Gemcutter's Prism": "宝石匠的棱镜", "Jeweller's Orb": "工匠石",
    "Orb of Augmentation": "增幅石", "Orb of Transmutation": "蜕变石", "Regal Orb": "富豪石",
    "Portal Scroll": "传送卷轴", "Scroll of Wisdom": "知识卷轴", "Armourer's Scrap": "护甲片",
    "Blacksmith's Whetstone": "磨刀石", "Glassblower's Bauble": "玻璃弹珠", "Blessed Orb": "祝福石",
    "Orb of Chance": "机会石", "Sacred Orb": "崇神石", "Instilling Orb": "灌顶石", "Enkindling Orb": "启明石",
    
    # --- 高级通货 ---
    "Fracturing Orb": "破溃宝珠", "Fracturing Shard": "破溃碎片", "Tempering Orb": "回火石",
    "Tailoring Orb": "裁剪石", "Crystallised Rancour": "憎恨结晶", "Volatile Vaal Orb": "无常瓦尔宝珠",
    "Tainted Divine Teardrop": "污染神泪", "Reflecting Mist": "倒映薄雾", "Refracting Fog": "折射之雾",
    "Cluster Fog": "折射之雾", "Veiled Exalted Orb": "加密崇高石", "Veiled Chaos Orb": "加密混沌石",
    "Eldritch Chaos Orb": "古灵混沌石", "Eldritch Exalted Orb": "古灵崇高石",
    "Primordial Exalted Orb": "起源珠宝 崇高石", "Foulborn Exalted Orb": "秽生崇高石",
    "Foulborn Regal Orb": "秽生富豪石", "Tainted Exalted Orb": "污秽崇高石",
    "Tainted Chaos Orb": "污秽混沌石", "Tainted Mythic Orb": "污秽神秘石", "Tainted Chromatic Orb": "污秽幻色石",
    
    # --- 古灵系列 ---
    "Exceptional Eldritch Ember": "卓越古灵余烬", "Grand Eldritch Ember": "上级古灵余烬",
    "Greater Eldritch Ember": "高级古灵余烬", "Lesser Eldritch Ember": "次级古灵余烬",
    "Exceptional Eldritch Ichor": "卓越古灵溶液", "Grand Eldritch Ichor": "上级古灵溶液",
    "Greater Eldritch Ichor": "高级古灵溶液", "Lesser Eldritch Ichor": "次级古灵溶液",

    # --- 命能系列 ---
    "Vivid Crystallised Lifeforce": "活性黄晶命能", "Vivid Lifeforce": "活性黄晶命能",
    "Primal Crystallised Lifeforce": "原始蓝晶命能", "Primal Lifeforce": "原始蓝晶命能",
    "Wild Crystallised Lifeforce": "狂野紫晶命能", "Wild Lifeforce": "狂野紫晶命能",
    "Sacred Crystallised Lifeforce": "神圣白晶命能", "Sacred Lifeforce": "神圣白晶命能",
    "Sandswept Lifeforce": "流沙命能",

    # --- 催化剂 ---
    "Prismatic Catalyst": "棱光催化剂", "Dextral Catalyst": "右旋催化剂", "Sinistral Catalyst": "左旋催化剂",
    "Fertile Catalyst": "丰沃催化剂", "Tainted Catalyst": "污秽催化剂", "Tempering Catalyst": "回火催化剂",
    "Unstable Catalyst": "不稳定的催化剂", "Turbulent Catalyst": "猛烈催化剂", "Imbued Catalyst": "灌注催化剂",
    "Noxious Catalyst": "有害催化剂", "Abrasive Catalyst": "研磨催化剂", "Intrinsic Catalyst": "内在催化剂",
    "Accelerating Catalyst": "加速催化剂",

    # --- 特殊变体 ---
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
            return leagues[0]["id"]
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
            volume = line.get("count") or line.get("volume") or 0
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
