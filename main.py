import csv
import os
from datetime import datetime
from curl_cffi import requests as curl_requests

# ================= 配置区 =================
LEAGUE_NAME = "Covens"
BASE_URL = "https://poe.ninja/poe1/api/economy"

CATEGORIES = {
    "Currency": {"url": f"{BASE_URL}/exchange/current/overview", "type": "Currency"},
    "Fragments": {"url": f"{BASE_URL}/exchange/current/overview", "type": "Fragment"},
    "DivinationCards": {"url": f"{BASE_URL}/exchange/current/overview", "type": "DivinationCard"},
    "Resonators": {"url": f"{BASE_URL}/exchange/current/overview", "type": "Resonator"},
    "Essences": {"url": f"{BASE_URL}/exchange/current/overview", "type": "Essence"},
    "Fossils": {"url": f"{BASE_URL}/exchange/current/overview", "type": "Fossil"},
    "Runegrafts": {"url": f"{BASE_URL}/exchange/current/overview", "type": "Runegraft"},
    "Tattoos": {"url": f"{BASE_URL}/exchange/current/overview", "type": "Tattoo"},
}

# 📖 终极汉化字典（包含全部分类的精准翻译，查询时会自动忽略大小写）
RAW_MAPPING = {
    # ================= 基础通货与缩写 =================
    "Chaos Orb": "混沌石", "Divine Orb": "神圣石", "Orb of Unmaking": "粉碎石",
    "Orb of Alteration": "改造石", "Orb of Fusing": "链结石", "Jeweller's Orb": "工匠石", 
    "Orb of Alchemy": "点金石", "Orb of Scouring": "重铸石", "Orb of Transmutation": "蜕变石",
    "Portal Scroll": "传送卷轴", "Vaal Orb": "瓦尔宝珠", "Orb of Augmentation": "增幅石",
    "Chromatic Orb": "幻色石", "Scroll of Wisdom": "知识卷轴", "Exalted Orb": "崇高石",
    "Gemcutter's Prism": "宝石匠的棱镜", "Orb of Regret": "后悔石", "Armourer's Scrap": "护甲片",
    "Glassblower's Bauble": "玻璃弹珠", "Regal Orb": "富豪石", "Orb of Annulment": "剥离石",
    "Orb of Chance": "机会石", "Blacksmith's Whetstone": "磨刀石", "Blessed Orb": "祝福石",
    "Sacred Orb": "崇神石", "Instilling Orb": "灌顶石", "Enkindling Orb": "启明石",
    "Ancient Orb": "远古石", "Mirror of Kalandra": "卡兰德的魔镜", "Mirror Shard": "卡兰德的魔镜碎片",
    "Hinekora's Lock": "辛格拉的发辫", "Stacked Deck": "未知的命运卡", "Rogue's Marker": "赏金猎人印记",
    "Alchemy Shard": "点金石碎片", "Transmutation Shard": "蜕变石碎片",
    
    # ================= 命能与高级通货 =================
    "Vivid Crystallised Lifeforce": "活性黄晶命能", "Vivid Lifeforce": "活性黄晶命能",
    "Primal Crystallised Lifeforce": "原始蓝晶命能", "Primal Lifeforce": "原始蓝晶命能",
    "Wild Crystallised Lifeforce": "狂野紫晶命能", "Wild Lifeforce": "狂野紫晶命能",
    "Sacred Crystallised Lifeforce": "神圣白晶命能", "Sacred Lifeforce": "神圣白晶命能",
    "Sandswept Lifeforce": "流沙命能", "Fracturing Orb": "破溃宝珠", "Fracturing Shard": "破溃碎片", 
    "Tempering Orb": "回火石", "Tailoring Orb": "裁剪石", "Crystallised Rancour": "憎恨结晶", 
    "Volatile Vaal Orb": "无常瓦尔宝珠", "Tainted Divine Teardrop": "污染神泪", "Reflecting Mist": "倒映薄雾", 
    "Refracting Fog": "折射之雾", "Cluster Fog": "折射之雾", "Veiled Exalted Orb": "加密崇高石", 
    "Veiled Chaos Orb": "加密混沌石", "Tainted Divine Orb": "污秽神圣石", "Orb Of Conflict": "冲突石", 
    "Orb Of Remembrance": "铭记石", "Orb Of Intention": "意念石", "Orb Of Dominance": "统御宝珠",
    "Mavens Orb": "贤主宝珠", "Flesh Of Xesht": "薛斯的血肉", "Orb Of Unravelling": "解析石",
    
    # ================= 势力/古灵/污秽/贤主钉 =================
    "Shapers Exalted Orb": "塑界者的崇高石", "Elders Exalted Orb": "裂界者的崇高石",
    "Warlords Exalted Orb": "督军的崇高石", "Hunters Exalted Orb": "猎人的崇高石",
    "Crusaders Exalted Orb": "圣战者的崇高石", "Redeemers Exalted Orb": "救赎者的崇高石",
    "Originators Exalted Orb": "起源者崇高石", "Awakeners Orb": "觉醒者之石",
    "Primordial Exalted Orb": "起源珠宝 崇高石", "Foulborn Exalted Orb": "秽生崇高石",
    "Foulborn Regal Orb": "秽生富豪石", "Foulborn Orb Of Augmentation": "秽生增幅石",
    "Tainted Exalted Orb": "污秽崇高石", "Tainted Chaos Orb": "污秽混沌石",
    "Tainted Mythic Orb": "污秽神秘石", "Tainted Chromatic Orb": "污秽幻色石",
    "Tainted Armourers Scrap": "污秽护甲片", "Tainted Jewellers Orb": "污秽工匠石",
    "Tainted Orb Of Fusing": "污秽链结石", "Tainted Blacksmiths Whetstone": "污秽磨刀石",
    "Eldritch Chaos Orb": "古灵混沌石", "Eldritch Exalted Orb": "古灵崇高石",
    "Eldritch Orb Of Annulment": "古灵剥离石",
    "Mavens Chisel Of Avarice": "贪婪之贤主钉", "Mavens Chisel Of Divination": "神恩之贤主钉",
    "Mavens Chisel Of Procurement": "征用之贤主钉", "Mavens Chisel Of Proliferation": "激增之贤主钉",
    "Mavens Chisel Of Threads": "线缕之贤主钉",
    "Soul Core Of Instability": "灵核 of 聚能之界", "Soul Core Of Intellect": "灵核 of Intellect",
    "Soul Core Of Finesse": "灵核 of 娴熟", "Soul Core Of Might": "灵核 of 坚强力量",

    # ================= 古灵余烬/溶液 =================
    "Exceptional Eldritch Ember": "卓越古灵余烬", "Grand Eldritch Ember": "上级古灵余烬",
    "Greater Eldritch Ember": "高级古灵余烬", "Lesser Eldritch Ember": "次级古灵余烬",
    "Exceptional Eldritch Ichor": "卓越古灵溶液", "Grand Eldritch Ichor": "上级古灵溶液",
    "Greater Eldritch Ichor": "高级古灵溶液", "Lesser Eldritch Ichor": "次级古灵溶液",

    # ================= 催化剂 =================
    "Prismatic Catalyst": "棱光催化剂", "Dextral Catalyst": "右旋催化剂", "Sinistral Catalyst": "左旋催化剂",
    "Fertile Catalyst": "丰沃催化剂", "Tainted Catalyst": "污秽催化剂", "Tempering Catalyst": "回火催化剂",
    "Unstable Catalyst": "不稳定的催化剂", "Turbulent Catalyst": "猛烈催化剂", "Imbued Catalyst": "灌注催化剂",
    "Noxious Catalyst": "有害催化剂", "Abrasive Catalyst": "研磨催化剂", "Intrinsic Catalyst": "内在催化剂",
    "Accelerating Catalyst": "加速催化剂",

    # ================= 化石 =================
    "Hollow Fossil": "镂空化石", "Faceted Fossil": "棱面化石", "Fractured Fossil": "分裂化石",
    "Glyphic Fossil": "雕刻化石", "Sanctified Fossil": "圣洁化石", "Shuddering Fossil": "震颤化石",
    "Opulent Fossil": "丰裕化石", "Corroded Fossil": "腐蚀化石", "Dense Fossil": "致密化石",
    "Bloodstained Fossil": "溅血化石", "Bound Fossil": "绑缚化石", "Metallic Fossil": "金属化石",
    "Fundamental Fossil": "根基化石", "Deft Fossil": "机巧化石", "Pristine Fossil": "原始化石",
    "Jagged Fossil": "锯齿化石", "Lucent Fossil": "透光化石", "Aetheric Fossil": "以太化石",
    "Prismatic Fossil": "五彩化石", "Scorched Fossil": "炽炎化石", "Aberrant Fossil": "畸变化石",
    "Frigid Fossil": "冰冽化石", "Gilded Fossil": "镶金化石", "Serrated Fossil": "狼牙化石",
    "Tangled Fossil": "纠缠化石",

    # ================= 精华 (Essences) =================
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
    "Shrieking Essence of Envy": "忌妒之尖啸精华", "Shrieking Essence of Contempt": "轻视之尖啸精华", 
    "Shrieking Essence of Woe": "悲痛之尖啸精华", "Shrieking Essence of Spite": "刻毒之尖啸精华",
    "Shrieking Essence of Torment": "折磨之尖啸精华", "Shrieking Essence of Loathing": "厌恶之尖啸精华",
    "Shrieking Essence of Fear": "恐惧之尖啸精华", "Shrieking Essence of Suffering": "苦难之尖啸精华",
    "Shrieking Essence of Hatred": "憎恨之尖啸精华", "Shrieking Essence of Anger": "愤怒之尖啸精华",
    "Shrieking Essence of Doubt": "疑惑之尖啸精华", "Shrieking Essence of Wrath": "雷霆之尖啸精华",
    "Shrieking Essence of Misery": "凄惨之尖啸精华", "Shrieking Essence of Dread": "忌惮之尖啸精华",
    "Shrieking Essence of Anguish": "煎熬之尖啸精华", "Shrieking Essence of Rage": "肆虐之尖啸精华",
    "Shrieking Essence of Greed": "贪婪之尖啸精华", "Shrieking Essence of Sorrow": "哀惜之尖啸精华",

    # ================= 共振器 =================
    "Prime Chaotic Resonator": "威能混乱共振器", "Powerful Chaotic Resonator": "巨能混乱共振器",
    "Primitive Chaotic Resonator": "原始混乱共振器", "Potent Chaotic Resonator": "强能混乱共振器",

    # ================= 符文移植 (Runegrafts) =================
    "Runegraft Of The Warp": "曲空之符文嵌板", "Runegraft Of The Angler": "渔夫之符文嵌板",
    "Runegraft Of The Fortress": "堡垒之符文嵌板", "Runegraft Of Treachery": "背叛之符文嵌板",
    "Runegraft Of Gemcraft": "宝石工艺之符文嵌板", "Runegraft Of The Jeweller": "珠宝匠之符文嵌板",
    "Runegraft Of The River": "河川之符文嵌板", "Runegraft Of The Sinistral": "左旋之符文嵌板",
    "Runegraft Of Stability": "稳定之符文嵌板", "Runegraft Of The Bound": "束缚之符文嵌板",
    "Runegraft Of Refraction": "折射之符文嵌板", "Runegraft Of Fury": "狂怒之符文嵌板",
    "Runegraft Of The Combatant": "战士之符文嵌板", "Runegraft Of The Novamark": "新星印记之符文嵌板",
    "Runegraft Of Restitching": "缝合之符文嵌板", "Runegraft Of Connection": "联结之符文嵌板",
    "Runegraft Of The Agile": "灵巧之符文嵌板", "Runegraft Of Bellows": "咆哮之符文嵌板",
    "Runegraft Of Suffering": "苦难之符文嵌板", "Runegraft Of Blasphemy": "渎神之符文嵌板",
    "Runegraft Of The Witchmark": "女巫印记之符文嵌板", "Runegraft Of Quaffing": "畅饮之符文嵌板",
    "Runegraft Of The Imbued": "灌注之符文嵌板", "Runegraft Of The Soulwick": "魂芯之符文嵌板",
    "Runegraft Of Rotblood": "腐血之符文嵌板", "Runegraft Of Loyalty": "忠诚之符文嵌板",
    "Runegraft Of Resurgence": "复苏之符文嵌板", "Runegraft Of Time": "时光之符文嵌板",
    "Runegraft Of Rallying": "奋锐之符文嵌板", "Runegraft Of The Spellbound": "着魔之符文嵌板",
    "Runegraft Of Consecration": "奉献之符文嵌板",

    # ================= 纹身 (Tattoos) =================
    "Tattoo Of The Arohongui Shaman": "亚欧红古萨满的文身", "Journey Tattoo Of The Mind": "意志的旅途文身",
    "Tattoo Of The Valako Shieldbearer": "瓦拉克盾卫的文身", "Journey Tattoo Of The Soul": "灵魂的旅途文身",
    "Tattoo Of The Ramako Shaman": "雷默科萨满的文身", "Tattoo Of The Ramako Sniper": "雷默科狙击手的文身",
    "Tattoo Of The Ngamahu Warmonger": "努葛玛呼好战者的文身", "Tattoo Of The Ngamahu Firewalker": "努葛玛呼烈焰行者的文身",
    "Journey Tattoo Of The Body": "身躯的旅途文身", "Tattoo Of The Arohongui Moonwarden": "亚欧红古月之守卫的文身",
    "Tattoo Of The Arohongui Warrior": "亚欧红古战士的文身", "Tattoo Of The Ramako Fleetfoot": "雷默科捷足者的文身",
    "Tattoo Of The Arohongui Scout": "亚欧红古斥候的文身", "Tattoo Of The Arohongui Warmonger": "亚欧红古好战者的文身",
    "Tattoo Of The Tukohama Warcaller": "图克哈玛战争司号的文身", "Tattoo Of The Hinekora Warrior": "辛格拉战士的文身",
    "Tattoo Of The Rongokurai Turtle": "隆戈库莱巨龟的文身", "Tattoo Of The Ramako Archer": "雷默科弓手的文身",
    "Tattoo Of The Ramako Scout": "雷默科斥候的文身", "Tattoo Of The Hinekora Storyteller": "辛格拉说书人的文身",
    "Tattoo Of The Valako Stormrider": "瓦拉克驭雷者的文身", "Tattoo Of The Valako Scout": "瓦拉克斥候的文身",
    "Tattoo Of The Valako Warrior": "瓦拉克战士的文身", "Tattoo Of The Ngamahu Warrior": "努葛玛呼战士的文身",
    "Tattoo Of The Ngamahu Shaman": "努葛玛呼萨满的文身", "Tattoo Of The Ngamahu Woodcarver": "努葛玛呼木匠的文身",
    "Tattoo Of The Valako Shaman": "瓦拉克萨满的文身", "Tattoo Of The Tasalio Scout": "塔萨里奥斥候的文身",
    "Tattoo Of The Tawhoa Herbalist": "塔赫亚草药师的文身", "Tattoo Of The Tukohama Shaman": "图克哈玛萨满的文身",
    "Tattoo Of The Tukohama Warmonger": "图克哈玛好战者的文身", "Tattoo Of The Tawhoa Shaman": "塔赫亚萨满的文身",
    "Tattoo Of The Kitava Shaman": "奇塔弗萨满的文身", "Tattoo Of The Tasalio Tideshifter": "塔萨里奥潮汐变换者的文身",
    "Tattoo Of The Hinekora Warmonger": "辛格拉好战者的文身", "Tattoo Of The Kitava Warrior": "奇塔弗战士的文身",
    "Tattoo Of The Rongokurai Warrior": "隆戈库莱战士的文身", "Tattoo Of The Tasalio Warrior": "塔萨里奥战士的文身",
    "Tattoo Of The Hinekora Deathwarden": "辛格拉死亡守卫的文身", "Tattoo Of The Hinekora Shaman": "辛格拉萨满的文身",
    "Tattoo Of The Tawhoa Naturalist": "塔赫亚自然术士的文身", "Tattoo Of The Kitava Heart Eater": "奇塔弗吞心者的文身",
    "Tattoo Of The Tawhoa Scout": "塔赫亚斥候的文身", "Tattoo Of The Rongokurai Guard": "隆戈库莱守卫的文身",
    "Tattoo Of The Tawhoa Warrior": "塔赫亚战士的文身", "Tattoo Of The Kitava Rebel": "奇塔弗义军的文身",
    "Tattoo Of The Tasalio Bladedancer": "塔萨里奥剑舞者的文身", "Tattoo Of The Kitava Blood Drinker": "奇塔弗汲血者的文身",
    "Tattoo Of The Tasalio Shaman": "塔萨里奥萨满的文身", "Tattoo Of The Rongokurai Goliath": "隆戈库莱巨人的文身",
    "Tattoo Of The Tukohama Warrior": "图克哈玛战士的文身", "Tattoo Of The Tukohama Brawler": "图克哈玛斗士的文身",
    "Tattoo Of The Rongokurai Brute": "隆戈库莱野蛮人的文身",

    # ================= 碎片 (Fragments) =================
    "Simulacrum Splinter": "梦魇拟像裂片", "Valdos Puzzle Box": "瓦尔多的谜之匣", "Reality Fragment": "现实碎片",
    "Devouring Fragment": "灭界碎片", "Awakening Fragment": "觉醒碎片", "Blazing Fragment": "焚焰碎片",
    "Decaying Fragment": "枯败碎片", "Synthesising Fragment": "追忆碎片", "An Audience With The King": "谒王之约",
    "Divine Vessel": "禁灵之瓶", "Voidborn Reliquary Key": "圣物厅钥匙：虚空血脉", "Timeless Karui Emblem": "永恒卡鲁印记",
    "Hivebrain Gland": "虫脑腺体", "Timeless Eternal Emblem": "永恒帝国印记", "Timeless Templar Emblem": "永恒圣堂印记",
    "Timeless Vaal Emblem": "永恒瓦尔印记", "Timeless Maraketh Emblem": "永恒马拉克斯印记", "Simulacrum": "梦魇拟像",
    "Offer": "女神之礼", "Reverent Fragment": "虔敬碎片", "The Black Barya": "漆黑巴雅", "Lonely Fragment": "孤寂碎片",
    "Timeless Vaal Splinter": "永恒瓦尔裂片", "Memory Of Reverence": "敬仰之回忆", "Ritual Vessel": "驱灵法器",
    "The Mavens Writ": "贤主敕令", "Traumatic Fragment": "创痛碎片", "Echo Of Reverence": "敬仰之回响",
    "Cursed Poppet": "诅咒 Poppet", "Timeless Karui Splinter": "永恒卡鲁裂片", "Cosmic Fragment": "寰宇碎片",
    "Crescent Splinter": "新月裂片", "Timeless Templar Splinter": "永恒圣堂裂片", "Royal Visage": "Royal Visage",
    "Timeless Eternal Empire Splinter": "永恒帝国裂片", "Minot": "记忆碎片(牛头人)", "Droxs Crest": "狄洛克斯之冠",
    "Fragment Of Enslavement": "裂界守卫：奴役碎片", "Hydra": "记忆碎片(九头蛇)", "Fragment Of Purification": "裂界守卫：净世碎片",
    "Al Hezmins Crest": "阿尔赫兹敏之冠", "Phoenix": "记忆碎片(不死鸟)", "Fragment Of Eradication": "裂界守卫：寂灭碎片",
    "Veritanias Crest": "维利塔妮娅之冠", "Barans Crest": "巴兰之冠", "Chimer": "记忆碎片(奇美拉)",
    "Fragment Of Constriction": "裂界守卫：约束碎片", "Sacred Blossom": "神圣之花", "Timeless Maraketh Splinter": "永恒马拉克斯裂片",
    "Fragment Of Emptiness": "空虚碎片", "Fragment Of Terror": "恐怖碎片", "Fragment Of Knowledge": "知识碎片",
    "Fragment Of Shape": "塑形碎片", "Syndicate Medallion": "辛迪加徽章", "Ritual Splinter": "驱灵裂片",
    "Echo Of Trauma": "创伤之回响", "Echo Of Loneliness": "孤寂之回响", "Memory Of Loneliness": "孤寂之回忆",
    "Memory Of Trauma": "创伤之回忆", "Zoraths Eye Of Malevolence": "Zorath's Eye of 怨毒光环",
    "Zoraths Eye Of Authority": "Zorath's Eye of 权威", "Zoraths Eye Of The Endless": "Zorath's Eye 无穷之",
    "Zoraths Eye Of The Inevitable": "Zorath's Eye of the Inevitable", "Offer Dedication": "女神祭献",
    "Offer Gift": "女神之礼", "Offer Tribute": "女神贡品",

    # ================= 命运卡 (Divination Cards) 核心热门 =================
    "Rain Of Chaos": "混沌之雨", "The Lover": "情人", "The Scholar": "学者",
    "The Doppelganger": "傀儡", "The Kings Blade": "The King's Blade", "The Catalyst": "灾变",
    "Shard Of Fate": "命运之晶", "Three Voices": "三魔音", "Emperors Luck": "帝运",
    "Gemcutters Promise": "宝石匠的允诺", "The Carrion Crow": "食腐掠鸦", "Hubris": "狂妄",
    "The Fortunate": "垂青之运", "The Endurance": "耐久者", "The Void": "The 虚空",
    "The Patient": "病患", "Matryoshka": "套娃", "Three Faces In The Dark": "黑暗三面",
    "The One With All": "完人", "Destined To Crumble": "殒落的命运", "The Wretched": "死灵遗物",
    "House Of Mirrors": "明镜", "The Forward Gaze": "放远目光", "The Warden": "典狱长",
    "Chaotic Disposition": "浑沌性情", "Something Dark": "黑暗之物", "The Wilted Rose": "枯萎玫瑰",
    "The Doctor": "疯医", "Lachrymal Necrosis": "泪腺坏死", "The Surveyor": "勘查员",
    "Glimmer Of Hope": "希望微光", "Unrequited Love": "一厢情愿", "Volatile Power": "不稳定的力量",
    "The Tireless Extractor": "恒久榨取", "Blind Venture": "盲途", "The Sephirot": "生命之树",
    "The Messenger": "信使", "Lost Worlds": "失落帝国", "Divine Beauty": "至美圣容",
    "The Apothecary": "药剂师", "The Immortal": "永恒不朽", "The Encroaching Darkness": "黑暗来犯",
    "Atziris Arsenal": "阿兹里的武器库", "Monochrome": "黑白世界", "The Wrath": "怨忿",
    "The Valkyrie": "女之武神", "The Skeleton": "魔侍", "The Last Laugh": "笑到最后",
    "The Traitor": "叛徒", "The Undaunted": "无畏者", "The Sun": "烈日",
    "The Price Of Protection": "保护的代价", "Prejudice": "成见", "The Easy Stroll": "轻松漫步",
    "Brush Paint And Palette": "笔墨横姿", "The Union": "联姻", "Arrogance Of The Vaal": "瓦尔的傲慢",
    "The Primordial": "起源", "The Hook": "钩子", "The Nurse": "照料者",
    "Earth Drinker": "大地吞食者", "Lucky Connections": "好运连连", "Unchained": "破除枷锁",
    "Lingering Remnants": "稍纵即逝", "Dying Anguish": "消逝之怒", "Hunters Reward": "猎人的奖赏",
    "Akils Prophecy": "阿凯的预言", "The Watcher": "凝视者", "The Prince Of Darkness": "黑暗君王",
    "The Risk": "危机", "Merciless Armament": "无情军械", "The Forbidden Fruit": "禁忌果实",
    "Seven Years Bad Luck": "七年厄运", "Damnation": "咒缚", "Doryanis Epiphany": "多里亚尼的启蒙",
    "Societys Remorse": "社团之悔", "A Stone Perfected": "完美之石", "The Escape": "逃亡",
    "Loyalty": "忠诚", "The Shepherds Sandals": "牧羊人的凉鞋", "The Shortcut": "捷径",
    "The Mercenary": "佣兵", "The Enthusiasts": "古道热肠", "Gift Of Asenath": "安赛娜丝的馈赠",
    "The Trial": "远征", "Darker Half": "黑暗半面", "The Breach": "The 裂隙",
    "Gemcutters Mercy": "宝石匠的仁慈", "The Wolverine": "金刚狼", "The Porcupine": "射成筛子",
    "A Fate Worse Than Death": "比死亡更悲惨的命运", "The Celestial Justicar": "天堂执法官",
    "The Polymath": "博学者", "Lysahs Respite": "莉莎之息", "Bijoux": "地摊货",
    "A Sea Of Blue": "蔚蓝之海", "The Spark And The Flame": "闪光与火焰", "The Eye Of Terror": "恐怖之眼",
    "Home": "家园", "Wealth And Power": "钱与权", "The Offspring": "苗裔",
    "The Tinkerers Table": "修补匠之桌", "The Artist": "艺者", "The Fiend": "劣魔",
    "Ever Changing": "变幻无定", "The Dragons Heart": "龙之心", "The Eldritch Decay": "裂界之殇",
    "The Gemcutter": "珠宝匠", "Left To Fate": "听天由命", "The Poet": "诗人",
    "The Dreamer": "追梦者", "The Battle Born": "战火锻造", "Baited Expectations": "前程的诱惑",
    "Diallas Subjugation": "达拉夫人的宝石", "The Enlightened": "智慧启蒙", "Costly Curio": "无价之宝",
    "The Dungeon Master": "地下城大师", "The Kings Heart": "王者之心", "The Blessing Of Moosh": "穆希保佑",
    "The Bitter Blossom": "猛烈绽放", "Toxic Tidings": "剧毒浪潮", "Bound By Flame": "烈焰缠身",
    "Jack In The Box": "惊喜盒", "The Garish Power": "炫耀之力", "Azyrans Reward": "阿祖兰的奖赏",
    "A Dusty Memory": "尘封记忆", "The Thaumaturgist": "大奇术师", "The Eye Of The Dragon": "龙之眼",
    "Hope": "希望", "The Throne": "王座", "The Slumbering Beast": "沉睡之兽",
    "Heterochromia": "阴阳眼", "The Mad King": "狂王", "Peaceful Moments": "安宁之时",
    "The Feast": "盛宴", "The Spoiled Prince": "骄纵皇子", "The Unexpected Prize": "意外收获",
    "Temperance": "千锤百炼", "History": "历史", "Love Through Ice": "跨冰之恋",
    "Underground Forest": "地下森林", "The Heroic Shot": "英勇打击", "Echoes Of Love": "爱的回音",
    "The Gambler": "赌徒", "The Soul": "灵魂", "The Conduit": "雷针",
    "The Side Quest": "支线任务", "Mawr Blaidd": "狼之信物", "The Wedding Gift": "新婚赠礼",
    "No Traces": "无迹可寻", "The Chosen": "天选", "The Fletcher": "制箭者",
    "Chasing Risk": "风险追逐", "The Dragon": "巨龙", "The Saints Treasure": "圣人之礼",
    "The Everlasting": "永世长存", "The Stormcaller": "风暴使者", "The Last One Standing": "屹立不败之人",
    "Altered Perception": "改变知觉", "Vinias Token": "薇妮雅的信物", "The Gentleman": "绅士之风",
    "The Shieldbearer": "持盾人", "The Forgotten Treasure": "被遗忘的宝藏", "The Journalist": "狗仔队",
    "The Insane Cat": "失智猫咪", "A Modest Request": "微末的请求", "The Rite Of Elements": "元素祭祀",
    "The Price Of Prescience": "预见的代价", "The Standoff": "对峙", "The Academic": "学院派",
    "The Aspirant": "The Aspirant", "Sambodhis Wisdom": "萨博辛之智", "The Finishing Touch": "终结一触",
    "The Calling": "越界的呼唤", "A Chilling Wind": "一股寒风", "Cursed Words": "恶言诅咒",
    "Reckless Ambition": "莽撞的野心", "The Price Of Devotion": "虔诚的代价", "The Road To Power": "力量之道",
    "The Metalsmiths Gift": "铁匠的赠礼", "The Mayor": "庄园主", "Acclimatisation": "气候适应",
    "The Demon": "恶魔", "The Fishmonger": "鱼贩", "Luminous Trove": "锃亮的宝箱",
    "The Master Artisan": "工匠大师", "The Samurais Eye": "武士之眼", "Avian Pursuit": "猛禽追猎",
    "The Dapper Prodigy": "极致不凡", "Fire Of Unknown Origin": "无根之火", "Eternal Bonds": "永恒羁绊",
    "The Explorer": "探险家", "Desecrated Virtue": "被亵渎的美德", "The Innocent": "无辜者",
    "The Professor": "教授", "Energy Sword": "能量 Sword", "The Reflection Of The Heart": "心之倒影",
    "One Last Score": "最后一票", "The Cursed King": "诅咒之王", "When Currents Blaze": "炽焰疾电",
    "The Strategist": "兵法家", "The Wolfs Legacy": "狼王的遗产", "Lethean Temptation": "遗忘诱惑",
    "Lonely Warrior": "孤胆英雄", "The Deep Ones": "深渊之子", "The Lake": "卡兰德之湖",
    "The Fox": "狡狐", "Tranquillity": "宁静", "Pride Before The Fall": "骄者必败",
    "The Endless Darkness": "无尽黑暗", "The Enforcer": "执行官", "The Last Supper": "最后的晚餐",
    "Turn The Other Cheek": "忍辱", "Succor Of The Sinless": "无罪之援", "The Eternal War": "永恆戰爭",
    "Eldritch Perfection": "古灵完满", "Etched In Blood": "以血镌刻", "From Bone To Ashes": "从骨到灰",
    "The Formless Sea": "无迹之海", "Forbidden Power": "禁忌之力", "Guardians Challenge": "守卫的挑战",
    "The Insatiable": "永不满足", "Imperial Legacy": "帝国的遗产", "The Cataclysm": "巨变",
    "Deathly Designs": "致命谋划", "Desperate Crusade": "绝望圣战", "I See Brothers": "兄弟之容",
    "Justified Ambition": "志向高远", "The Magma Crab": "熔岩蟹", "The Gulf": "天人永隔",
    "The Offering": "奉献", "The Deceiver": "狡徒", "The Lion": "雄狮",
    "Apocalypse": "天启", "Remembrance": "铭记", "Who Asked": "求取之人",
    "The Vast": "平壤", "Time Lost Relic": "失落遗骨", "Friendship": "友谊",
    "Squandered Prosperity": "挥霍无度", "A Mothers Parting Gift": "母亲的礼物", "Divine Justice": "神圣的正义",
    "The Progeny Of Lunaris": "月影的子嗣", "The Tumbleweed": "风滚草", "The Cacophony": "不协之音",
    "The Price Of Loyalty": "忠诚的代价", "The Realm": "家的捷径", "Death": "死亡",
    "Humility": "谦逊", "Anarchys Price": "混乱代价", "Vanity": "虚荣",
    "Assassins Favour": "暗影恩惠", "The Chains That Bind": "束缚之链", "Fathers Love": "慈父之爱",
    "Outfoxed": "以计取胜", "The Darkest Dream": "深深黑梦", "Checkmate": "挫败",
    "Poisoned Faith": "毒浸信仰", "Terrible Secret Of Space": "洪荒秘辛", "The Leviathan": "海怪",
    "Choking Guilt": "窒息愧疚", "Rebirth And Renewal": "重生与新生", "The Destination": "目的地",
    "The Fox In The Brambles": "荆林之狐", "The Harvester": "The Harvester", "The World Eater": "噬界者",
    "The Cache": "密藏", "The Journey": "旅程", "Audacity": "胆识",
    "Coveted Possession": "饥渴之占", "Rebirth": "重生", "Alone In The Darkness": "黑暗中独行",
    "The Bones": "骸骨", "Lucky Deck": "命运垂青", "The Lich": "巫妖",
    "The Sigil": "魔符", "The Surgeon": "外科医师", "Dementophobia": "恐魔症",
    "Fateful Meeting": "命運大會", "The Brittle Emperor": "枯骨皇帝", "The Greatest Intentions": "至高之愿",
    "The Wolven Kings Bite": "狼王之弦", "The Brawny Battle Mage": "强壮的战斗法师", "The Hoarder": "宝箱",
    "The Penitent": "忏悔者", "The Tyrant": "暴虐之灵", "The Undisputed": "无可争议者",
    "Assassins Gift": "刺客的馈赠", "Dark Temptation": "黑暗的引诱", "The One That Got Away": "离开的人是你",
    "Triskaidekaphobia": "十三大忌", "The Army Of Blood": "鲜血大军", "Treasure Hunter": "赏金猎手",
    "Call To The First Ones": "远古召唤", "Brotherhood In Exile": "流放兄弟会", "Brothers Stash": "兄弟的秘藏",
    "Gift Of The Gemling Queen": "宝石皇后的赠礼", "Haunting Shadows": "幽影纠缠", "The Astromancer": "星象学家",
    "The Avenger": "复仇者", "The Catch": "隐情", "The Celestial Stone": "天堂之石",
    "The Rusted Bard": "锈铁诗人", "The Miracle": "奇迹", "The Body": "血肉之躯",
    "The Ruthless Ceinture": "残酷之环", "A Dab Of Ink": "墨水点滴", "Alluring Bounty": "诱人的奖赏",
    "A Note In The Wind": "风中之语", "Astral Protection": "星界防护", "Brothers Gift": "兄弟赐福",
    "Runic Luck": "符文幸运", "The Adventuring Spirit": "冒险精神", "The Ethereal": "空灵",
    "The Hunger": "饥饿", "Thirst For Knowledge": "求知若渴", "Doedres Madness": "德瑞竞之狂",
    "Immortal Resolve": "不朽决心", "Misery In Darkness": "黑暗之苦", "The Admirer": "仰慕者",
    "The Coming Storm": "风暴来袭", "The Hermit": "隐士", "The Life Thief": "生命窃贼",
    "The Minds Eyes": "心灵之眼", "Abandoned Wealth": "弃财求生", "Broken Truce": "破碎休战",
    "Boon Of The First Ones": "先祖赐福", "Might Is Right": "正气", "Scholar Of The Seas": "海洋学者",
    "The Blazing Fire": "灼热之火", "The Dreamland": "梦境之地", "The Hive Of Knowledge": "知识之巢",
    "The Lord Of Celebration": "欢庆领主", "The Return Of The Rat": "硕鼠归来", "Disdain": "蔑视",
    "Pearls Before Swine": "Pearls Before Swine", "Dying Light": "消逝的光芒", "Endless Night": "无尽夜晚",
    "Last Stand": "背水一战", "Struck By Lightning": "雷劈", "The Beast": "狂兽",
    "The Craving": "渴求", "The Damned": "咒诅之灵", "The Inventor": "发明家",
    "The Jester": "小丑", "The Lord In Black": "暗黑之王", "The Siren": "海妖",
    "The Survivalist": "求生专家", "The Twilight Moon": "暮光之月", "Winters Embrace": "凛冬之拥",
    "Azure Rage": "天蓝之怒", "Bowyers Dream": "弓匠的梦想", "A Familiar Call": "熟悉的呼唤",
    "Alivias Grace": "艾莉薇娅之雅", "Ambitious Obsession": "野心执念", "Auspicious Ambitions": "吉庆雄心",
    "Boon Of Justice": "司法的恩赐", "Boundless Realms": "无边之境", "Cartographers Delight": "制图师之悦",
    "Council Of Cats": "猫咪议会", "Deadly Joy": "致命之愉", "Demigods Wager": "半神的赌局",
    "Duality": "二刀流", "Keepers Corruption": "守护者之腐", "Lucky Bastion": "幸运堡垒",
    "Mitts": "露指手套", "Nooks Crown": "诺克之冠", "Prometheus Armoury": "普罗米修斯之备",
    "The Fathomless Depths": "无底深渊", "The Fool": "愚人", "The Hale Heart": "壮心不已",
    "The Long Watch": "漫长守望", "The Oath": "力之誓言", "The Old Man": "老人",
    "The Opulent": "净白", "The Pack Leader": "群聚之首", "The Pact": "契约",
    "The Sacrifice": "牺牲", "The Seeker": "寻觅者", "The Sword Kings Salute": "剑圣的致敬",
    "The Transformation": "变身", "The Visionary": "梦想家", "The Web": "命运之网",
    "The White Knight": "白衣骑士", "The Wind": "风", "Dark Dreams": "黑暗之梦",
    "Divine Shard": "神圣碎片", "Hunters Resolve": "猎者之愿", "Judging Voices": "审判之音",
    "Light And Truth": "光与真实", "Rats": "鼠辈", "The Archmages Right Hand": "大法师的右手",
    "The Awakened": "觉醒者", "The Dark Mage": "黑暗术者", "The Long Con": "长线钓鱼",
    "The Scarred Meadow": "创痕之原", "The Wolfs Shadow": "狼的影子", "Void Of The Elements": "元素虚空",
    "The Summoner": "召喚師", "The Incantation": "咒语"
}

# 将所有 Key 变成小写，实现终极无视大小写匹配
NAME_MAPPING = {k.lower(): v for k, v in RAW_MAPPING.items()}
# ==========================================

def get_league_id(target_name):
    url = f"{BASE_URL}/leagues"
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
    url = f"{BASE_URL}/exchange/current/overview?league={league_id}&type=Currency"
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
        # 统一转小写查字典，解决 API 大小写混乱的问题
        return NAME_MAPPING.get(en_name.strip().lower(), en_name)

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
