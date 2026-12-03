import csv
import os
import time
from datetime import datetime, timedelta
from curl_cffi import requests as curl_requests

# ================= 配置区 =================
LEAGUE_NAME = "Covens"
BASE_URL = "https://poe.ninja/poe1/api/economy/exchange/current/overview"

CATEGORIES = {
    "通货": {"url": BASE_URL, "type": "Currency"},
    "碎片": {"url": BASE_URL, "type": "Fragment"},
    "命运卡": {"url": BASE_URL, "type": "DivinationCard"},
    "共振器": {"url": BASE_URL, "type": "Resonator"},
    "精华": {"url": BASE_URL, "type": "Essence"},
    "化石": {"url": BASE_URL, "type": "Fossil"},
    "圣油": {"url": BASE_URL, "type": "Oil"},
    "符文移植": {"url": BASE_URL, "type": "Runegraft"},
    "纹身": {"url": BASE_URL, "type": "Tattoo"},
}

# 📖 终极精确字典（全量覆盖所有大写 Of 和截图遗漏项）
NAME_MAPPING = {
    # ================= 命运卡 =================
    "Lost Worlds": "失落帝国", "House Of Mirrors": "明镜", "Damnation": "咒缚",
    "Unrequited Love": "一厢情愿", "The Prince Of Darkness": "黑暗君王", "The Eye Of Terror": "恐怖之眼",
    "The Master Artisan": "工匠大师", "History": "历史", "The Price Of Devotion": "虔诚的代价",
    "Assassins Favour": "暗影恩惠", "The Eye Of The Dragon": "龙之眼", "Succor Of The Sinless": "无罪之援",
    "One Last Score": "最后一票", "The Progeny Of Lunaris": "月影的子嗣", "Terrible Secret Of Space": "洪荒秘辛",
    "Treasure Hunter": "赏金猎手", "Boon Of The First Ones": "初子赐福", "The Hive Of Knowledge": "知识之巢",
    "The Return Of The Rat": "硕鼠归来", "Glimmer Of Hope": "希望微光", "The Price Of Loyalty": "忠诚的代价",
    "Divine Shard": "神圣碎片", "A Familiar Call": "熟悉的呼唤", "The 虚空": "The 虚空",
    "The 裂隙": "The 裂隙", "House of Mirrors": "明镜", "The Void": "The 虚空", "The Breach": "The 裂隙",
    
    # ================= 碎片 =================
    "Valdos Puzzle Box": "瓦尔多的谜之匣", "Memory Of Reverence": "敬仰之回忆", "Echo Of Reverence": "敬仰之回响",
    "Fragment Of Eradication": "裂界守卫：寂灭碎片", "Fragment Of Enslavement": "裂界守卫：奴役碎片",
    "Fragment Of Purification": "裂界守卫：净世碎片", "Fragment Of Constriction": "裂界守卫：约束碎片",
    "Fragment Of Shape": "塑形碎片", "Fragment Of Emptiness": "空虚碎片", "Fragment Of Terror": "恐怖碎片",
    "Fragment Of Knowledge": "知识碎片", "Echo Of Loneliness": "孤寂之回响", "Echo Of Trauma": "创伤之回响",
    "Memory Of Loneliness": "孤寂之回忆", "Memory Of Trauma": "创伤之回忆", "Offer": "女神祭品(系列)",
    "Offer Dedication": "女神祭献", "Offer Gift": "女神之礼", "Offer Tribute": "女神贡品",
    "The Mavens Writ": "贤主敕令", "Cursed Poppet": "诅咒 Poppet", "Royal Visage": "Royal Visage",

    # ================= 通货 =================
    "Orb Of Unmaking": "粉碎石", "Eldritch Orb Of Annulment": "古灵剥离石",
    "Foulborn Orb Of Augmentation": "秽生增幅石", "Tainted Orb Of Fusing": "污秽链结石",
    "Orb Of Conflict": "冲突石", "Orb Of Remembrance": "铭记石", "Orb Of Unravelling": "解析石",
    "Mavens Chisel Of Avarice": "贪婪之贤主钉", "Mavens Chisel Of Procurement": "征用之贤主钉",
    "Mavens Chisel Of Proliferation": "激增之贤主钉", "Mavens Chisel Of Divination": "神恩之贤主钉",
    "Tainted Divine Orb": "污秽神圣石", "Originators Exalted Orb": "Originator's 崇高石",
    "Tainted Armourers Scrap": "污秽护甲片", "Tainted Jewellers Orb": "污秽工匠石",
    "Tainted Blacksmiths Whetstone": "污秽磨刀石", "Soul 核心 of Instability": "Soul 核心 of Instability",
    "Soul 核心 of Intellect": "Soul 核心 of Intellect", "Soul 核心 of Might": "Soul 核心 of Might",
    
    # 基础通货补充
    "Vivid Lifeforce": "活性黄晶命能", "Primal Lifeforce": "原始蓝晶命能", "Wild Lifeforce": "狂野紫晶命能",
    "Rogues Marker": "赏金猎人印记", "Alt": "改造石", "Fusing": "链结石", "Alch": "点金石",
    "Scour": "重铸石", "Jewellers": "工匠石", "Portal": "传送卷轴", "Transmute": "蜕变石", "Wisdom": "知识卷轴",
    "Vaal": "瓦尔宝珠", "Aug": "增幅石", "Chrome": "幻色石", "Exalted": "崇高石", "Gcp": "宝石匠的棱镜",
    "Regret": "后悔石", "Scrap": "护甲片", "Regal": "富豪石", "Bauble": "玻璃弹珠", "Chance": "机会石",
    "Annul": "剥离石", "Whetstone": "磨刀石", "Blessed": "祝福石", "Chaos Orb": "混沌石", "Divine Orb": "神圣石",
    "Mirror": "卡兰德的魔镜", "Mirror Shard": "卡兰德的魔镜碎片", "Hinekoras Lock": "辛格拉的发辫",

    # ================= 精华 (全量大写 Of 变体) =================
    "Deafening Essence Of Scorn": "傲视之破空精华", "Deafening Essence Of Zeal": "热情之破空精华",
    "Deafening Essence Of Contempt": "轻视之破空精华", "Deafening Essence Of Woe": "悲痛之破空精华",
    "Deafening Essence Of Rage": "肆虐之破空精华", "Deafening Essence Of Envy": "忌妒之破空精华",
    "Essence Of Horror": "极恐精华", "Deafening Essence Of Sorrow": "哀惜之破空精华",
    "Deafening Essence Of Spite": "刻毒之破空精华", "Deafening Essence Of Torment": "折磨之破空精华",
    "Deafening Essence Of Anger": "愤怒之破空精华", "Deafening Essence Of Fear": "恐惧之破空精华",
    "Deafening Essence Of Loathing": "厌恶之破空精华", "Deafening Essence Of Wrath": "雷霆之破空精华",
    "Deafening Essence Of Greed": "贪婪之破空精华", "Deafening Essence Of Hatred": "憎恨之破空精华",
    "Deafening Essence Of Doubt": "疑惑之破空精华", "Deafening Essence Of Suffering": "苦难之破空精华",
    "Deafening Essence Of Anguish": "煎熬之破空精华", "Deafening Essence Of Misery": "凄惨之破空精华",
    "Deafening Essence Of Dread": "忌惮之破空精华", "Essence Of Delirium": "谵妄精华",
    "Essence Of Insanity": "错乱精华", "Essence Of Hysteria": "浮夸精华",
    "Shrieking Essence Of Contempt": "轻视之尖啸精华", "Shrieking Essence Of Zeal": "热情之尖啸精华",
    "Shrieking Essence Of Scorn": "傲视之尖啸精华", "Shrieking Essence Of Rage": "肆虐之尖啸精华",
    "Shrieking Essence Of Sorrow": "哀惜之尖啸精华", "Shrieking Essence Of Loathing": "厌恶之尖啸精华",
    "Shrieking Essence Of Woe": "悲痛之尖啸精华", "Shrieking Essence Of Torment": "折磨之尖啸精华",
    "Shrieking Essence Of Greed": "贪婪之尖啸精华", "Shrieking Essence Of Envy": "忌妒之尖啸精华",
    "Shrieking Essence Of Fear": "恐惧之尖啸精华", "Shrieking Essence Of Anger": "愤怒之尖啸精华",
    "Shrieking Essence Of Spite": "刻毒之尖啸精华", "Shrieking Essence Of Wrath": "雷霆之尖啸精华",
    "Shrieking Essence Of Suffering": "苦难之尖啸精华", "Shrieking Essence Of Hatred": "憎恨之尖啸精华",
    "Shrieking Essence Of Doubt": "疑惑之尖啸精华", "Shrieking Essence Of Dread": "忌惮之尖啸精华",
    "Shrieking Essence Of Misery": "凄惨之尖啸精华", "Shrieking Essence Of Anguish": "煎熬之尖啸精华",
    "Screaming Essence Of Zeal": "热情之咆哮精华", "Screaming Essence Of Suffering": "苦难之咆哮精华",
    "Screaming Essence Of Greed": "贪婪之咆哮精华", "Screaming Essence Of Hatred": "憎恨之咆哮精华",
    "Screaming Essence Of Wrath": "雷霆之咆哮精华", "Screaming Essence Of Torment": "折磨之咆哮精华",
    "Screaming Essence Of Envy": "忌妒之咆哮精华", "Screaming Essence Of Contempt": "轻视之咆哮精华",
    "Screaming Essence Of Woe": "悲痛之咆哮精华", "Screaming Essence Of Anguish": "煎熬之咆哮精华",
    "Screaming Essence Of Fear": "恐惧之咆哮精华", "Screaming Essence Of Scorn": "傲视之咆哮精华",
    "Screaming Essence Of Anger": "愤怒之咆哮精华", "Screaming Essence Of Sorrow": "哀惜之咆哮精华",
    "Screaming Essence Of Spite": "刻毒之咆哮精华", "Screaming Essence Of Rage": "肆虐之咆哮精华",
    "Screaming Essence Of Doubt": "疑惑之咆哮精华", "Screaming Essence Of Dread": "忌惮之咆哮精华",
    "Screaming Essence Of Loathing": "厌恶之咆哮精华", "Screaming Essence Of Misery": "凄惨之咆哮精华",
    "Wailing Essence Of Contempt": "轻视之哀嚎精华", "Wailing Essence Of Suffering": "苦难之哀嚎精华",
    "Wailing Essence Of Zeal": "热情之哀嚎精华", "Wailing Essence Of Anguish": "煎熬之哀嚎精华",
    "Wailing Essence Of Hatred": "憎恨之哀嚎精华", "Wailing Essence Of Fear": "恐惧之哀嚎精华",
    "Wailing Essence Of Greed": "贪婪之哀嚎精华", "Wailing Essence Of Loathing": "厌恶之哀嚎精华",
    "Wailing Essence Of Sorrow": "哀惜之哀嚎精华", "Wailing Essence Of Spite": "刻毒之哀嚎精华",
    "Wailing Essence Of Woe": "悲痛之哀嚎精华", "Wailing Essence Of Wrath": "雷霆之哀嚎精华",
    "Wailing Essence Of Anger": "愤怒之哀嚎精华",
    "Weeping Essence Of Fear": "恐惧之啼泣精华", "Weeping Essence Of Wrath": "雷霆之啼泣精华",
    "Weeping Essence Of Anger": "愤怒之啼泣精华", "Weeping Essence Of Contempt": "轻视之啼泣精华",
    "Weeping Essence Of Hatred": "憎恨之啼泣精华", "Weeping Essence Of Rage": "肆虐之啼泣精华",
    "Weeping Essence Of Sorrow": "哀惜之啼泣精华", "Weeping Essence Of Greed": "贪婪之啼泣精华",
    "Weeping Essence Of Torment": "折磨之啼泣精华", "Weeping Essence Of Woe": "悲痛之啼泣精华",
    "Weeping Essence Of Suffering": "苦难之啼泣精华",
    "Muttering Essence Of Greed": "贪婪之呢喃精华", "Muttering Essence Of Sorrow": "哀惜之呢喃精华",
    "Muttering Essence Of Contempt": "轻视之呢喃精华", "Muttering Essence Of Fear": "恐惧之呢喃精华",
    "Muttering Essence Of Woe": "悲痛之呢喃精华",
    "Whispering Essence Of Hatred": "憎恨之低语精华", "Whispering Essence Of Woe": "悲痛之低语精华",
    "Whispering Essence Of Contempt": "轻视之低语精华", "Whispering Essence Of Greed": "贪婪之低语精华",
    "Essence Of Desolation": "哀恸精华", "Essence Of Trickery": "Essence Of Trickery",

    # 兼容部分可能传入小写 of 的情况 (兜底)
    "Deafening Essence of Zeal": "热情之破空精华", "Deafening Essence of Scorn": "傲视之破空精华",
    "Deafening Essence of Contempt": "轻视之破空精华", "Deafening Essence of Woe": "悲痛之破空精华",
    "Deafening Essence of Rage": "肆虐之破空精华", "Deafening Essence of Envy": "忌妒之破空精华",
    "Essence of Horror": "极恐精华", "Essence of Delirium": "谵妄精华", "Essence of Insanity": "错乱精华",
    "Essence of Hysteria": "浮夸精华", "Essence of Desolation": "哀恸精华", "Essence of Trickery": "Essence Of Trickery",

    # ================= 化石 & 圣油 & 共振器 & 符文 & 纹身 =================
    "Hollow Fossil": "镂空化石", "Faceted Fossil": "棱面化石", "Fractured Fossil": "分裂化石",
    "Glyphic Fossil": "雕刻化石", "Sanctified Fossil": "圣洁化石", "Shuddering Fossil": "震颤化石",
    "Opulent Fossil": "丰裕化石", "Corroded Fossil": "腐蚀化石", "Dense Fossil": "致密化石",
    "Bloodstained Fossil": "溅血化石", "Bound Fossil": "绑缚化石", "Metallic Fossil": "金属化石",
    "Fundamental Fossil": "根基化石", "Deft Fossil": "机巧化石", "Pristine Fossil": "原始化石",
    "Jagged Fossil": "锯齿化石", "Lucent Fossil": "透光化石", "Aetheric Fossil": "以太化石",
    "Prismatic Fossil": "五彩化石", "Scorched Fossil": "炽炎化石", "Aberrant Fossil": "畸变化石",
    "Frigid Fossil": "冰冽化石", "Gilded Fossil": "镶金化石", "Serrated Fossil": "狼牙化石",
    "Tangled Fossil": "纠缠化石", "Prismatic Oil": "虹彩圣油", "Tainted Oil": "污秽圣油", "Golden Oil": "金色圣油",
    "Silver Oil": "白银圣油", "Opalescent Oil": "乳白圣油", "Black Oil": "漆黑圣油", "Reflective Oil": "反光圣油",
    "Crimson Oil": "绯红圣油", "Violet Oil": "紫色圣油", "Teal Oil": "水蓝圣油", "Indigo Oil": "靛青圣油",
    "Verdant Oil": "翠绿圣油", "Azure Oil": "天蓝圣油", "Sepia Oil": "墨色圣油", "Amber Oil": "琥珀圣油", "Clear Oil": "清澈圣油",
    "Prime Chaotic Resonator": "威能混乱共振器", "Powerful Chaotic Resonator": "巨能混乱共振器",
    "Primitive Chaotic Resonator": "原始混乱共振器", "Potent Chaotic Resonator": "强能混乱共振器",
    
    "Runegraft of the Warp": "曲空之符文嵌板", "Runegraft of the Fortress": "堡垒之符文嵌板",
    "Runegraft of the Angler": "渔夫之符文嵌板", "Runegraft of Gemcraft": "宝石工艺之符文嵌板",
    "Runegraft of Stability": "稳定之符文嵌板", "Runegraft of Fury": "狂怒之符文嵌板",
    "Runegraft of Suffering": "苦难之符文嵌板", "Runegraft of Connection": "联结之符文嵌板",
    "Runegraft of Rotblood": "腐血之符文嵌板", "Runegraft of Blasphemy": "渎神之符文嵌板",
    "Runegraft of Treachery": "背叛之符文嵌板", "Runegraft of the Bound": "束缚之符文嵌板",
    "Runegraft of the Combatant": "战士之符文嵌板", "Runegraft of the Jeweller": "珠宝匠之符文嵌板",
    "Runegraft of the River": "河川之符文嵌板", "Runegraft of the Novamark": "新星印记之符文嵌板",
    "Runegraft of Quaffing": "畅饮之符文嵌板", "Runegraft of the Sinistral": "左旋之符文嵌板",
    "Runegraft of the Imbued": "灌注之符文嵌板", "Runegraft of Refraction": "折射之符文嵌板",
    "Runegraft of Restitching": "缝合之符文嵌板", "Runegraft of Time": "时光之符文嵌板",
    "Runegraft of the Agile": "灵巧之符文嵌板", "Runegraft of the Spellbound": "着魔之符文嵌板",
    "Runegraft of the Soulwick": "魂芯之符文嵌板", "Runegraft of Resurgence": "复苏之符文嵌板",
    "Runegraft of Loyalty": "忠诚之符文嵌板", "Runegraft of Rallying": "奋锐之符文嵌板",
    "Runegraft of the Witchmark": "女巫印记之符文嵌板", "Runegraft of Bellows": "咆哮之符文嵌板",
    "Runegraft of Consecration": "奉献之符文嵌板",
    
    "Journey Tattoo of the Mind": "意志的旅途文身", "Tattoo of the Arohongui Shaman": "亚欧红古萨满的文身",
    "Tattoo of the Valako Shieldbearer": "瓦拉克盾卫的文身", "Journey Tattoo of the Soul": "灵魂的旅途文身",
    "Tattoo of the Ramako Shaman": "雷默科萨满的文身", "Tattoo of the Ngamahu Warmonger": "努葛玛呼好战者的文身",
    "Journey Tattoo of the Body": "身躯的旅途文身", "Tattoo of the Ngamahu Firewalker": "努葛玛呼烈焰行者的文身",
    "Tattoo of the Ramako Sniper": "雷默科狙击手的文身", "Tattoo of the Arohongui Moonwarden": "亚欧红古月之守卫的文身",
    "Tattoo of the Arohongui Warrior": "亚欧红古战士的文身", "Tattoo of the Arohongui Scout": "亚欧红古斥候的文身",
    "Tattoo of the Ramako Fleetfoot": "雷默科捷足者的文身", "Tattoo of the Arohongui Warmonger": "亚欧红古好战者的文身",
    "Tattoo of the Tukohama Warcaller": "图克哈玛战争司号的文身", "Tattoo of the Hinekora Warrior": "辛格拉战士的文身",
    "Tattoo of the Rongokurai Turtle": "隆戈库莱巨龟的文身", "Tattoo of the Ramako Archer": "雷默科弓手的文身",
    "Tattoo of the Tasalio Scout": "塔萨里奥斥候的文身", "Tattoo of the Valako Warrior": "瓦拉克战士的文身",
    "Tattoo of the Valako Scout": "瓦拉克斥候的文身", "Tattoo of the Valako Stormrider": "瓦拉克驭雷者的文身",
    "Tattoo of the Ramako Scout": "雷默科斥候的文身", "Tattoo of the Hinekora Storyteller": "辛格拉说书人的文身",
    "Tattoo of the Valako Shaman": "瓦拉克萨满的文身", "Tattoo of the Ngamahu Warrior": "努葛玛呼战士的文身",
    "Tattoo of the Ngamahu Shaman": "努葛玛呼萨满的文身", "Tattoo of the Ngamahu Woodcarver": "努葛玛呼木匠的文身",
    "Tattoo of the Tawhoa Herbalist": "塔赫亚草药师的文身", "Tattoo of the Tukohama Shaman": "图克哈玛萨满的文身",
    "Tattoo of the Kitava Shaman": "奇塔弗萨满的文身", "Tattoo of the Tasalio Tideshifter": "塔萨里奥潮汐变换者的文身",
    "Tattoo of the Tukohama Warmonger": "图克哈玛好战者的文身", "Tattoo of the Tawhoa Shaman": "塔赫亚萨满的文身",
    "Tattoo of the Hinekora Warmonger": "辛格拉好战者的文身", "Tattoo of the Kitava Warrior": "奇塔弗战士的文身",
    "Tattoo of the Rongokurai Warrior": "隆戈库莱战士的文身", "Tattoo of the Tasalio Warrior": "塔萨里奥战士的文身",
    "Tattoo of the Hinekora Deathwarden": "辛格拉死亡守卫的文身", "Tattoo of the Hinekora Shaman": "辛格拉萨满的文身",
    "Tattoo of the Tawhoa Naturalist": "塔赫亚自然术士的文身", "Tattoo of the Tawhoa Warrior": "塔赫亚战士的文身",
    "Tattoo of the Rongokurai Guard": "隆戈库莱守卫的文身", "Tattoo of the Kitava Rebel": "奇塔弗义军的文身",
    "Tattoo of the Tukohama Brawler": "图克哈玛斗士的文身", "Tattoo of the Tasalio Shaman": "塔萨里奥萨满的文身",
    "Tattoo of the Tasalio Bladedancer": "塔萨里奥剑舞者的文身", "Tattoo of the Tukohama Warrior": "图克哈玛战士的文身",
    "Tattoo of the Kitava Blood Drinker": "奇塔弗汲血者的文身", "Tattoo of the Kitava Heart Eater": "奇塔弗吞心者的文身",
    "Tattoo of the Rongokurai Brute": "隆戈库莱野蛮人的文身", "Tattoo of the Rongokurai Goliath": "隆戈库莱巨人的文身",
    "Tattoo of the Tawhoa Scout": "塔赫亚斥候的文身",

    # --- 兼容大写 The/Of 变体 ---
    "Zoraths Eye Of The Inevitable": "必然之佐拉斯之眼", "Zoraths Eye Of Authority": "威权之佐拉斯之眼",
    "Zoraths Eye Of Malevolence": "恶意之佐拉斯之眼", "Zoraths Eye Of The Endless": "无尽之佐拉斯之眼",
    "Gift To The Goddess": "女神之礼", "Dedication To The Goddess": "女神祭献", "Tribute To The Goddess": "女神贡品",
    "Offering To The Goddess": "女神祭品",
    "Tattoo Of The Arohongui Shaman": "亚欧红古萨满的文身", "Tattoo Of The Valako Shieldbearer": "瓦拉克盾卫的文身",
    "Tattoo Of The Ramako Shaman": "雷默科萨满的文身", "Tattoo Of The Ngamahu Warmonger": "努葛玛呼好战者的文身",
    "Tattoo Of The Ngamahu Firewalker": "努葛玛呼烈焰行者的文身", "Tattoo Of The Ramako Sniper": "雷默科狙击手的文身",
    "Tattoo Of The Arohongui Moonwarden": "亚欧红古月之守卫的文身", "Tattoo Of The Arohongui Warrior": "亚欧红古战士的文身",
    "Tattoo Of The Arohongui Scout": "亚欧红古斥候的文身", "Tattoo Of The Ramako Fleetfoot": "雷默科捷足者的文身",
    "Tattoo Of The Arohongui Warmonger": "亚欧红古好战者的文身", "Tattoo Of The Tukohama Warcaller": "图克哈玛战争司号的文身",
    "Tattoo Of The Hinekora Warrior": "辛格拉战士的文身", "Tattoo Of The Rongokurai Turtle": "隆戈库莱巨龟的文身",
    "Tattoo Of The Ramako Archer": "雷默科弓手的文身", "Tattoo Of The Tasalio Scout": "塔萨里奥斥候的文身",
    "Tattoo Of The Valako Warrior": "瓦拉克战士的文身", "Tattoo Of The Valako Scout": "瓦拉克斥候的文身",
    "Tattoo Of The Valako Stormrider": "瓦拉克驭雷者的文身", "Tattoo Of The Ramako Scout": "雷默科斥候的文身",
    "Tattoo Of The Hinekora Storyteller": "辛格拉说书人的文身", "Tattoo Of The Valako Shaman": "瓦拉克萨满的文身",
    "Tattoo Of The Ngamahu Warrior": "努葛玛呼战士的文身", "Tattoo Of The Ngamahu Shaman": "努葛玛呼萨满的文身",
    "Tattoo Of The Ngamahu Woodcarver": "努葛玛呼木匠的文身", "Tattoo Of The Tawhoa Herbalist": "塔赫亚草药师的文身",
    "Tattoo Of The Tukohama Shaman": "图克哈玛萨满的文身", "Tattoo Of The Kitava Shaman": "奇塔弗萨满的文身",
    "Tattoo Of The Tasalio Tideshifter": "塔萨里奥潮汐变换者的文身", "Tattoo Of The Tukohama Warmonger": "图克哈玛好战者的文身",
    "Tattoo Of The Tawhoa Shaman": "塔赫亚萨满的文身", "Tattoo Of The Hinekora Warmonger": "辛格拉好战者的文身",
    "Tattoo Of The Kitava Warrior": "奇塔弗战士的文身", "Tattoo Of The Rongokurai Warrior": "隆戈库莱战士的文身",
    "Tattoo Of The Tasalio Warrior": "塔萨里奥战士的文身", "Tattoo Of The Hinekora Deathwarden": "辛格拉死亡守卫的文身",
    "Tattoo Of The Hinekora Shaman": "辛格拉萨满的文身", "Tattoo Of The Tawhoa Naturalist": "塔赫亚自然术士的文身",
    "Tattoo Of The Tawhoa Warrior": "塔赫亚战士的文身", "Tattoo Of The Rongokurai Guard": "隆戈库莱守卫的文身",
    "Tattoo Of The Kitava Rebel": "奇塔弗义军的文身", "Tattoo Of The Tukohama Brawler": "图克哈玛斗士的文身",
    "Tattoo Of The Tasalio Shaman": "塔萨里奥萨满的文身", "Tattoo Of The Tasalio Bladedancer": "塔萨里奥剑舞者的文身",
    "Tattoo Of The Tukohama Warrior": "图克哈玛战士的文身", "Tattoo Of The Kitava Blood Drinker": "奇塔弗汲血者的文身",
    "Tattoo Of The Kitava Heart Eater": "奇塔弗吞心者的文身", "Tattoo Of The Rongokurai Brute": "隆戈库莱野蛮人的文身",
    "Tattoo Of The Rongokurai Goliath": "隆戈库莱巨人的文身", "Tattoo Of The Tawhoa Scout": "塔赫亚斥候的文身",
    "Journey Tattoo Of The Mind": "意志的旅途文身", "Journey Tattoo Of The Soul": "灵魂的旅途文身", "Journey Tattoo Of The Body": "身躯的旅途文身",
    "Runegraft Of The Warp": "曲空之符文嵌板", "Runegraft Of The Fortress": "堡垒之符文嵌板", "Runegraft Of The Angler": "渔夫之符文嵌板",
    "Runegraft Of Gemcraft": "宝石工艺之符文嵌板", "Runegraft Of Stability": "稳定之符文嵌板", "Runegraft Of Fury": "狂怒之符文嵌板",
    "Runegraft Of Suffering": "苦难之符文嵌板", "Runegraft Of Connection": "联结之符文嵌板", "Runegraft Of Rotblood": "腐血之符文嵌板",
    "Runegraft Of Blasphemy": "渎神之符文嵌板", "Runegraft Of Treachery": "背叛之符文嵌板", "Runegraft Of The Bound": "束缚之符文嵌板",
    "Runegraft Of The Combatant": "战士之符文嵌板", "Runegraft Of The Jeweller": "珠宝匠之符文嵌板", "Runegraft Of The River": "河川之符文嵌板",
    "Runegraft Of The Novamark": "新星印记之符文嵌板", "Runegraft Of Quaffing": "畅饮之符文嵌板", "Runegraft Of The Sinistral": "左旋之符文嵌板",
    "Runegraft Of The Imbued": "灌注之符文嵌板", "Runegraft Of Refraction": "折射之符文嵌板", "Runegraft Of Restitching": "缝合之符文嵌板",
    "Runegraft Of Time": "时光之符文嵌板", "Runegraft Of The Agile": "灵巧之符文嵌板", "Runegraft Of The Spellbound": "着魔之符文嵌板",
    "Runegraft Of The Soulwick": "魂芯之符文嵌板", "Runegraft Of Resurgence": "复苏之符文嵌板", "Runegraft Of Loyalty": "忠诚之符文嵌板",
    "Runegraft Of Rallying": "奋锐之符文嵌板", "Runegraft Of The Witchmark": "女巫印记之符文嵌板", "Runegraft Of Bellows": "咆哮之符文嵌板",
    "Runegraft Of Consecration": "奉献之符文嵌板",
    "Soul Core Of Finesse": "灵核娴熟之", "Soul Core Of Instability": "Soul 核心 of Instability",
    "Soul Core Of Intellect": "Soul 核心 of Intellect", "Soul Core Of Might": "Soul 核心 of Might",

    # 汇总漏掉的常用命运卡
    "Rain Of Chaos": "混沌之雨", "Shard Of Fate": "命运之晶", "The Floras Gift": "芙劳拉的赠礼",
    "Emperors Luck": "帝运", "Loyalty": "忠诚", "Gemcutters Promise": "宝石匠的允诺",
    "Volatile Power": "不稳定的力量", "The Watcher": "凝视者", "The Hoarder": "宝箱", "Three Faces In The Dark": "黑暗三面",
    "The Summoner": "召喚師", "The Sword Kings Salute": "剑圣的致敬", "Chaotic Disposition": "浑沌性情",
    "The Forward Gaze": "放远目光", "The Warden": "典狱长", "Hubris": "狂妄", "Dying Anguish": "消逝之怒",
    "The Tinkerers Table": "修补匠之桌", "The Last Laugh": "笑到最后", "The Stormcaller": "风暴使者",
    "Lingering Remnants": "稍纵即逝", "Earth Drinker": "大地吞食者", "Akils Prophecy": "阿凯的预言",
    "The Undaunted": "无畏者", "Arrogance Of The Vaal": "瓦尔的傲慢", "Left To Fate": "听天由命",
    "Destined To Crumble": "殒落的命运", "The Dapper Prodigy": "极致不凡", "The Cataclysm": "巨变",
    "Forbidden Power": "禁忌之力", "Justified Ambition": "志向高远", "The Blessing Of Moosh": "穆希保佑",
    "The Price Of Protection": "保护的代价", "The Tireless Extractor": "恒久榨取", "Deathly Designs": "致命谋划",
    "The Bitter Blossom": "猛烈绽放", "Lucky Connections": "好运连连", "Gemcutters Mercy": "宝石匠的仁慈",
    "Merciless Armament": "无情军械", "Acclimatisation": "气候适应", "Gift Of Asenath": "安赛娜丝的馈赠",
    "Prejudice": "成见", "The Price Of Prescience": "预见的代价", "Brush Paint And Palette": "笔墨横姿",
    "The Wolverine": "金刚狼", "A Stone Perfected": "完美之石", "The Spark And The Flame": "闪光与火焰",
    "The Escape": "逃亡", "The Offspring": "苗裔", "Atziris Arsenal": "阿兹里的武器库", "Alluring Bounty": "诱人的奖赏",
    "Doryanis Epiphany": "多里亚尼的启蒙", "Reckless Ambition": "莽撞的野心", "The Road To Power": "力量之道",
    "The Shortcut": "捷径", "The Hunger": "饥饿", "Toxic Tidings": "剧毒浪潮", "Diallas Subjugation": "达拉夫人的宝石",
    "The Shepherds Sandals": "牧羊人的凉鞋", "The Trial": "远征", "Baited Expectations": "前程的诱惑",
    "Lysahs Respite": "莉莎之息", "The Cacophony": "不协之音", "The Traitor": "叛徒", "The Aspirant": "志在必得",
    "Bijoux": "地摊货", "The Metalsmiths Gift": "铁匠的赠礼", "Hunters Reward": "猎人的奖赏",
    "Time Lost Relic": "失落遗骨", "Heterochromia": "阴阳眼", "Hope": "希望", "Imperial Legacy": "帝国的遗产",
    "The Eldritch Decay": "裂界之殇", "The Dreamer": "追梦者", "The Rite Of Elements": "元素祭祀",
    "Triskaidekaphobia": "十三大忌", "Wealth And Power": "钱与权", "The Dragons Heart": "龙之心",
    "Azyrans Reward": "阿祖兰的奖赏", "Doedres Madness": "德瑞竞之狂", "A Sea Of Blue": "蔚蓝之海",
    "Sambodhis Wisdom": "萨博辛之智", "Costly Curio": "无价之宝", "A Fate Worse Than Death": "比死亡更悲惨的命运",
    "The Enthusiasts": "古道热肠", "Unchained": "破除枷锁", "Poisoned Faith": "毒浸信仰", "The Undisputed": "无可争议者",
    "Echoes Of Love": "爱的回音", "The Wedding Gift": "新婚赠礼", "The Wrath": "怨忿", "Chasing Risk": "风险追逐",
    "Alone In The Darkness": "黑暗中独行", "Bound By Flame": "烈焰缠身", "The Unexpected Prize": "意外收获",
    "Winters Embrace": "凛冬之拥", "A Chilling Wind": "一股寒风", "The Chains That Bind": "束缚之链",
    "The Magma Crab": "熔岩蟹", "The Aesthete": "大艺术家", "Three Voices": "三魔音", "The Strategist": "兵法家",
    "Underground Forest": "地下森林", "Friendship": "友谊", "The Survivalist": "求生专家", "Alivias Grace": "艾莉薇娅之雅",
    "A Dusty Memory": "尘封记忆", "Eldritch Perfection": "古灵完满", "The Reflection Of The Heart": "心之倒影",
    "The Samurais Eye": "武士之眼", "Eternal Bonds": "永恒羁绊", "Audacity": "胆识", "Cursed Words": "恶言诅咒",
    "Jack In The Box": "惊喜盒", "The Dungeon Master": "地下城大师", "Blind Venture": "盲途", "Scholar Of The Seas": "海洋学者",
    "The Conduit": "雷针", "Assassins Gift": "刺客的馈赠", "The Twins": "孪生", "Desperate Crusade": "绝望圣战",
    "Brothers Stash": "兄弟的秘藏", "Checkmate": "挫败", "From Bone To Ashes": "从骨到灰", "When Currents Blaze": "炽焰疾电",
    "Pride Before The Fall": "骄者必败", "Boon Of Justice": "司法的恩赐", "Rebirth And Renewal": "重生与新生",
    "Vanity": "虚荣", "Anarchys Price": "混乱代价", "Brothers Gift": "兄弟赐福", "Dementophobia": "恐魔症",
    "The Bones": "骸骨", "The Enforcer": "执行官", "The Journalist": "狗仔队", "Turn The Other Cheek": "忍辱",
    "Lucky Deck": "命运垂青", "The Explorer": "探险家", "The Inventor": "发明家", "The Scarred Meadow": "创痕之原",
    "Broken Truce": "破碎休战", "A Dab Of Ink": "墨水点滴", "A Mothers Parting Gift": "母亲的礼物",
    "Brotherhood In Exile": "流放兄弟会", "Etched In Blood": "以血镌刻", "Haunting Shadows": "幽影纠缠",
    "Silence And Frost": "死寂严冬", "The Greatest Intentions": "至高之愿", "Vinias Token": "薇妮雅的信物",
    "Fathers Love": "慈父之爱", "Guardians Challenge": "守卫的挑战", "Humility": "谦逊", "Last Stand": "背水一战",
    "Misery In Darkness": "黑暗之苦", "The Celestial Justicar": "天堂执法官", "The Golden Era": "黄金纪元",
    "The Sun": "烈日", "The Tyrant": "暴虐之灵", "The Wolfs Legacy": "狼王的遗产", "The Betrayal": "背叛",
    "The Fox In The Brambles": "荆林之狐", "The Saints Treasure": "圣人之礼", "Dying Light": "消逝的光芒",
    "Abandoned Wealth": "弃财求生", "Azure Rage": "天蓝之怒", "Call To The First Ones": "远古召唤",
    "A Note In The Wind": "风中之语", "Astral Protection": "星界防护", "Boundless Realms": "无边之境",
    "Council Of Cats": "猫咪议会", "Dark Temptation": "黑暗的引诱", "Duality": "二刀流", "Might Is Right": "正气",
    "No Traces": "无迹可寻", "Prometheus Armoury": "普罗米修斯之备", "Runic Luck": "符文幸运", "Societys Remorse": "社团之悔",
    "The Celestial Stone": "天堂之石", "The Fathomless Depths": "无底深渊", "The Oath": "力之誓言", "The Seeker": "寻觅者",
    "The Spoiled Prince": "骄纵皇子", "The Tower": "塔峰", "The Transformation": "变身", "The White Knight": "白衣骑士",
    "The Wind": "风", "The Wolven Kings Bite": "狼王之弦", "Thirst For Knowledge": "求知若渴", "Vile Power": "恶毒的权力",
    "Disdain": "蔑视", "Emperor Of Purity": "纯净帝王", "Endless Night": "无尽夜晚", "Immortal Resolve": "不朽决心",
    "Judging Voices": "审判之音", "The Encroaching Darkness": "黑暗来犯", "The Minds Eyes": "心灵之眼", "The Witch": "巫婆",
    "The Web": "命运之网", "Imperfect Memories": "不完美的回忆", "Perfection": "至臻完美", "Void Of The Elements": "元素虚空",
    
    # 额外补充的通货
    "Awakeners Orb": "觉醒者之石", "Elders Exalted Orb": "裂界者的崇高石", "Shapers Exalted Orb": "塑界者的崇高石",
    "Redeemers Exalted Orb": "救赎者的崇高石", "Hunters Exalted Orb": "猎人的崇高石", "Warlords Exalted Orb": "督军的崇高石",
    "Crusaders Exalted Orb": "圣战者的崇高石", "Mavens Orb": "贤主宝珠", "Flesh Of Xesht": "薛斯的血肉",
    "Sacred Lifeforce": "神圣白晶命能", "Sandswept Lifeforce": "流沙命能", "Cluster Fog": "折射之雾", "Eldritch Orb Of Annulment": "古灵剥离石",
    "Foulborn Orb Of Augmentation": "秽生增幅石",
}

def get_league_id(target_name):
    url = f"https://poe.ninja/poe1/api/economy/leagues"
    for attempt in range(3):
        try:
            resp = curl_requests.get(url, impersonate="chrome", timeout=30)
            if resp.status_code == 200:
                leagues = resp.json()
                for lg in leagues:
                    if lg.get("name") == target_name:
                        return lg["id"]
                return leagues[0]["id"]
        except Exception:
            time.sleep(3)
    return target_name

def get_divine_rate(league_id):
    url = f"{BASE_URL}?league={league_id}&type=Currency"
    for attempt in range(3):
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
            time.sleep(3)
    return 122

def fetch_category(league_id, cat_info):
    url = f"{cat_info['url']}?league={league_id}&type={cat_info['type']}"
    print(f"请求地址: {url}")
    
    max_retries = 10
    for attempt in range(max_retries):
        try:
            time.sleep(1.5)
            resp = curl_requests.get(url, impersonate="chrome", timeout=30)
            if resp.status_code == 200:
                data = resp.json()
                if data and data.get("lines"):
                    print(f"  └─> 抓取成功！")
                    return data
                else:
                    print(f"  └─> 第 {attempt+1}/{max_retries} 次尝试：返回 200 但数据为空，重试中...")
            else:
                print(f"  └─> 第 {attempt+1}/{max_retries} 次尝试：状态码 {resp.status_code}，重试中...")
        except Exception as e:
            print(f"  └─> 第 {attempt+1}/{max_retries} 次尝试：异常 {e}，重试中...")
            
        wait_time = 5 * (attempt + 1)
        print(f"  └─> 等待 {wait_time} 秒后重试...")
        time.sleep(wait_time)
        
    print(f"  └─> 严重警告：{cat_info['type']} 重试 {max_retries} 次依然失败，跳过该分类！")
    return None

def process_and_report(data, category_name, divine_rate, timestamp):
    if not data:
        return
        
    os.makedirs("data", exist_ok=True)
    latest_file = f"data/{category_name}_最新.csv"
    history_file = "data/历史数据.csv"
    header = ["时间", "物品名称", "单价(混沌石)", "标准交易量", "每小时估算成交件数"]
    
    rows = []
    lines = data.get("lines", [])
    if not lines:
        return

    def translate_name(en_name):
        if not en_name: return ""
        en_name = str(en_name).strip()
        # 完全精确匹配
        if en_name in NAME_MAPPING: return NAME_MAPPING[en_name]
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

    if not rows: return

    # 1. 最新快照 (覆盖)
    rows.sort(key=lambda x: x[4], reverse=True)
    with open(latest_file, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
        
    # 2. 历史记录 (追加)
    file_exists = os.path.exists(history_file)
    with open(history_file, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "category", "name", "price", "volume", "est_trades"])
        for r in rows:
            writer.writerow([timestamp, category_name, r[1], r[2], r[3], r[4]])
            
    print(f"  └─> {category_name} 生成成功，共 {len(rows)} 条数据。")

def main():
    timestamp = (datetime.utcnow() + timedelta(hours=8)).strftime("%Y-%m-%d %H:%M:%S")
    
    league_id = get_league_id(LEAGUE_NAME)
    divine_rate = get_divine_rate(league_id)
    print(f"当前赛季 [{league_id}]，D:C 汇率为 1:{divine_rate}")
    
    has_data = False
    
    for cat_name, cat_info in CATEGORIES.items():
        print(f"正在抓取: {cat_name}...")
        data = fetch_category(league_id, cat_info)
        if data:
            has_data = True
            process_and_report(data, cat_name, divine_rate, timestamp)
            
    if not has_data:
        print("致命错误：本次没有抓取到任何数据！")
        raise Exception("Failed to fetch any data after multiple retries.")
    else:
        print("所有任务完成！")

if __name__ == "__main__":
    main()
