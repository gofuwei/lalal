import csv
import os
import time
import re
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

# 📖 终极绝对硬编码字典（从你发来的所有 csv 文件中提取并补全）
NAME_MAPPING = {
    # ================= 命运卡 =================
    "The Endurance": "耐久者", "The Scholar": "学者", "The Valkyrie": "女之武神",
    "The Wilted Rose": "枯萎玫瑰", "The Wretched": "死灵遗物", "The One With All": "完人",
    "Matryoshka": "套娃", "The Doppelganger": "傀儡", "The Lover": "情人", "The Risk": "危机",
    "Something Dark": "黑暗之物", "The Patient": "病患", "The Doctor": "疯医",
    "Lachrymal Necrosis": "泪腺坏死", "The Apothecary": "药剂师", "The Forbidden Fruit": "禁忌果实",
    "The Carrion Crow": "食腐掠鸦", "The Union": "联姻", "The Messenger": "信使",
    "The Primordial": "起源", "The Sephirot": "生命之树", "Divine Beauty": "至美圣容",
    "The Immortal": "永恒不朽", "The Finishing Touch": "终结一触", "The Easy Stroll": "轻松漫步",
    "The Innocent": "无辜者", "The Pack Leader": "群聚之首", "Monochrome": "黑白世界",
    "The Hook": "钩子", "The Nurse": "照料者", "Seven Years Bad Luck": "七年厄运",
    "The Catalyst": "灾变", "The Offering": "奉献", "Who Asked": "求取之人", "Darker Half": "黑暗半面",
    "The Thaumaturgist": "大奇术师", "The Polymath": "博学者", "The Fishmonger": "鱼贩",
    "The Gemcutter": "珠宝匠", "The Cursed King": "诅咒之王", "Home": "家园",
    "The Skeleton": "魔侍", "The Garish Power": "炫耀之力", "The Fiend": "劣魔",
    "The Slumbering Beast": "沉睡之兽", "The Artist": "艺者", "The Insane Cat": "失智猫咪",
    "The Mad King": "狂王", "Mawr Blaidd": "狼之信物", "Love Through Ice": "跨冰之恋",
    "The Enlightened": "智慧启蒙", "The Poet": "诗人", "The Throne": "王座",
    "The Insatiable": "永不满足", "The Everlasting": "永世长存", "The Side Quest": "支线任务",
    "The Shieldbearer": "持盾人", "The Forgotten Treasure": "被遗忘的宝藏", "The Realm": "家的捷径",
    "Peaceful Moments": "安宁之时", "The Last One Standing": "屹立不败之人", "Altered Perception": "改变知觉",
    "The Academic": "学院派", "The Heroic Shot": "英勇打击", "The Battle Born": "战火锻造",
    "The Mountain": "山脉", "The Mayor": "庄园主", "The Soul": "灵魂", "The Lion": "雄狮",
    "The Mercenary": "佣兵", "Avian Pursuit": "猛禽追猎", "Desecrated Virtue": "被亵渎的美德",
    "The Demon": "恶魔", "Luminous Trove": "锃亮的宝箱", "A Modest Request": "微末的请求",
    "The Chosen": "天选", "The Inoculated": "移花接木", "The Opulent": "净白",
    "Temperance": "千锤百炼", "Tranquillity": "宁静", "Energy Sword": "能量之刃",
    "The Damned": "咒诅之灵", "Lethean Temptation": "遗忘诱惑", "The Last Supper": "最后的晚餐",
    "The Vast": "平壤", "I See Brothers": "兄弟之容", "The Admirer": "仰慕者",
    "The Eternal War": "永恒之战", "The Lake": "卡兰德之湖", "Apocalypse": "天启",
    "Divine Justice": "神圣的正义", "Rebirth": "重生", "The Gulf": "天人永隔",
    "Lonely Warrior": "孤胆英雄", "The Avenger": "复仇者", "The Endless Darkness": "无尽黑暗",
    "Remembrance": "铭记", "The Destination": "目的地", "The Leviathan": "海怪",
    "The World Eater": "噬界者", "Fire Of Unknown Origin": "无根之火", "The Feast": "盛宴",
    "The Formless Sea": "无迹之海", "Choking Guilt": "窒息愧疚", "Outfoxed": "以计取胜",
    "Squandered Prosperity": "挥霍无度", "The Journey": "旅程", "The Long Con": "长线钓鱼",
    "The Ruthless Ceinture": "残酷之环", "Fateful Meeting": "命中注定", "The Deceiver": "狡徒",
    "The Drunken Aristocrat": "酒醉贵族", "The Fletcher": "制箭者", "The Professor": "教授",
    "The Rusted Bard": "锈铁诗人", "Pearls Before Swine": "明珠暗投", "The Miracle": "奇迹",
    "The Beast": "狂兽", "The Cache": "密藏", "The Queen": "女王", "Auspicious Ambitions": "吉庆雄心",
    "The Astromancer": "星象学家", "The Brittle Emperor": "枯骨皇帝", "The Fox": "狡狐",
    "The Gambler": "赌徒", "The One That Got Away": "离开的人是你", "The Pact": "契约",
    "The Brawny Battle Mage": "强壮的战斗法师", "The Craving": "渴求", "The Gentleman": "绅士之风",
    "The Jester": "小丑", "The Porcupine": "射成筛子", "Lucky Bastion": "幸运堡垒",
    "The Tumbleweed": "风滚草", "Lost Worlds": "失落帝国", "House Of Mirrors": "明镜",
    "Damnation": "咒缚", "Unrequited Love": "一厢情愿", "The Prince Of Darkness": "黑暗君王",
    "The Eye Of Terror": "恐怖之眼", "The Master Artisan": "工匠大师", "History": "历史",
    "The Price Of Devotion": "虔诚的代价", "Assassins Favour": "暗影恩惠", "The Eye Of The Dragon": "龙之眼",
    "Succor Of The Sinless": "无罪之援", "One Last Score": "最后一票", "The Progeny Of Lunaris": "月影的子嗣",
    "Terrible Secret Of Space": "洪荒秘辛", "Treasure Hunter": "赏金猎手", "Boon Of The First Ones": "初子赐福",
    "The Hive Of Knowledge": "知识之巢", "The Return Of The Rat": "硕鼠归来", "Glimmer Of Hope": "希望微光",
    "The Price Of Loyalty": "忠诚的代价", "Divine Shard": "神圣碎片", "A Familiar Call": "熟悉的呼唤",
    "The 虚空": "The 虚空", "The 裂隙": "The 裂隙", "House of Mirrors": "明镜", "The Void": "The 虚空", "The Breach": "The 裂隙",
    "The Floras Gift": "芙劳拉的赠礼", "The Flora's Gift": "芙劳拉的赠礼",

    # ================= 通货 =================
    "Stacked Deck": "未知的命运卡", "Ancient Orb": "远古石", "Lesser Eldritch Ember": "次级古灵余烬",
    "Lesser Eldritch Ichor": "次级古灵溶液", "Grand Eldritch Ichor": "上级古灵溶液",
    "Greater Eldritch Ember": "高级古灵余烬", "Greater Eldritch Ichor": "高级古灵溶液",
    "Enkindling Orb": "启明石", "Grand Eldritch Ember": "上级古灵余烬", "Intrinsic Catalyst": "内在催化剂",
    "Instilling Orb": "灌顶石", "Tainted Chromatic Orb": "污秽幻色石", "Foulborn Exalted Orb": "秽生崇高石",
    "Fertile Catalyst": "丰沃催化剂", "Eldritch Chaos Orb": "古灵混沌石", "Prismatic Catalyst": "棱光催化剂",
    "Turbulent Catalyst": "猛烈催化剂", "Foulborn Regal Orb": "秽生富豪石", "Imbued Catalyst": "灌注催化剂",
    "Abrasive Catalyst": "研磨催化剂", "Noxious Catalyst": "有害催化剂", "Unstable Catalyst": "不稳定的催化剂",
    "Tempering Catalyst": "回火催化剂", "Sacred Orb": "崇神石", "Tainted Catalyst": "污秽催化剂",
    "Eldritch Exalted Orb": "古灵崇高石", "Primordial Exalted Orb": "远古崇高石", "Accelerating Catalyst": "加速催化剂",
    "Dextral Catalyst": "右旋催化剂", "Sinistral Catalyst": "左旋催化剂", "Fracturing Orb": "破溃宝珠",
    "Veiled Chaos Orb": "加密混沌石", "Exceptional Eldritch Ichor": "卓越古灵溶液", "Mavens Chisel Of Threads": "线缕之贤主钉",
    "Tainted Mythic Orb": "污秽神秘石", "Fracturing Shard": "破溃碎片", "Tempering Orb": "回火石",
    "Tailoring Orb": "裁剪石", "Tainted Exalted Orb": "污秽崇高石", "Exceptional Eldritch Ember": "卓越古灵余烬",
    "Reflecting Mist": "倒映薄雾", "Veiled Exalted Orb": "加密崇高石", "Tainted Chaos Orb": "污秽混沌石",
    "Tainted Divine Teardrop": "污染神泪", "Orb Of Intention": "意念石", "Orb Of Unmaking": "粉碎石",
    "Eldritch Orb Of Annulment": "古灵剥离石", "Foulborn Orb Of Augmentation": "秽生增幅石",
    "Tainted Orb Of Fusing": "污秽链结石", "Orb Of Conflict": "冲突石", "Orb Of Remembrance": "铭记石",
    "Orb Of Unravelling": "解析石", "Mavens Chisel Of Avarice": "贪婪之贤主钉", "Mavens Chisel Of Procurement": "征用之贤主钉",
    "Mavens Chisel Of Proliferation": "激增之贤主钉", "Mavens Chisel Of Divination": "神恩之贤主钉",
    "Tainted Divine Orb": "污秽神圣石", "Originators Exalted Orb": "Originator's 崇高石",
    "Tainted Armourers Scrap": "污秽护甲片", "Tainted Jewellers Orb": "污秽工匠石", "Tainted Blacksmiths Whetstone": "污秽磨刀石",
    "Soul 核心 of Instability": "Soul 核心 of Instability", "Soul 核心 of Intellect": "Soul 核心 of Intellect",
    "Soul 核心 of Might": "Soul 核心 of Might", "Vivid Lifeforce": "活性黄晶命能",
    "Primal Lifeforce": "原始蓝晶命能", "Wild Lifeforce": "狂野紫晶命能", "Rogues Marker": "赏金猎人印记",
    "Alt": "改造石", "Fusing": "链结石", "Alch": "点金石", "Scour": "重铸石",
    "Jewellers": "工匠石", "Portal": "传送卷轴", "Transmute": "蜕变石", "Wisdom": "知识卷轴",
    "Vaal": "瓦尔宝珠", "Aug": "增幅石", "Chrome": "幻色石", "Exalted": "崇高石", "Gcp": "宝石匠的棱镜",
    "Regret": "后悔石", "Scrap": "护甲片", "Regal": "富豪石", "Bauble": "玻璃弹珠", "Chance": "机会石",
    "Annul": "剥离石", "Whetstone": "磨刀石", "Blessed": "祝福石", "Chaos Orb": "混沌石", "Divine Orb": "神圣石",
    "Mirror": "卡兰德的魔镜", "Mirror Shard": "卡兰德的魔镜碎片", "Hinekoras Lock": "辛格拉的发辫",
    "Awakeners Orb": "觉醒者之石", "Elders Exalted Orb": "裂界者的崇高石", "Shapers Exalted Orb": "塑界者的崇高石",
    "Redeemers Exalted Orb": "救赎者的崇高石", "Hunters Exalted Orb": "猎人的崇高石", "Warlords Exalted Orb": "督军的崇高石",
    "Crusaders Exalted Orb": "圣战者的崇高石", "Mavens Orb": "贤主宝珠", "Flesh Of Xesht": "薛斯的血肉",
    "Sacred Lifeforce": "神圣白晶命能", "Sandswept Lifeforce": "流沙命能", "Cluster Fog": "折射之雾",

    # ================= 精华 =================
    "Essence Of Trickery": "诡计精华", "Muttering Essence Of Anger": "愤怒之呢喃精华",
    "Wailing Essence Of Torment": "折磨之哀嚎精华", "Weeping Essence Of Doubt": "疑惑之啼泣精华",
    "Muttering Essence Of Hatred": "憎恨之呢喃精华", "Wailing Essence Of Rage": "肆虐之哀嚎精华",
    "Wailing Essence Of Doubt": "疑惑之哀嚎精华", "Deafening Essence Of Scorn": "傲视之破空精华",
    "Deafening Essence Of Zeal": "热情之破空精华", "Deafening Essence Of Contempt": "轻视之破空精华",
    "Deafening Essence Of Woe": "悲痛之破空精华", "Deafening Essence Of Rage": "肆虐之破空精华",
    "Deafening Essence Of Envy": "忌妒之破空精华", "Essence Of Horror": "极恐精华",
    "Deafening Essence Of Sorrow": "哀惜之破空精华", "Deafening Essence Of Spite": "刻毒之破空精华",
    "Deafening Essence Of Torment": "折磨之破空精华", "Deafening Essence Of Anger": "愤怒之破空精华",
    "Deafening Essence Of Fear": "恐惧之破空精华", "Deafening Essence Of Loathing": "厌恶之破空精华",
    "Deafening Essence Of Wrath": "雷霆之破空精华", "Deafening Essence Of Greed": "贪婪之破空精华",
    "Deafening Essence Of Hatred": "憎恨之破空精华", "Deafening Essence Of Doubt": "疑惑之破空精华",
    "Deafening Essence Of Suffering": "苦难之破空精华", "Deafening Essence Of Anguish": "煎熬之破空精华",
    "Deafening Essence Of Misery": "凄惨之破空精华", "Deafening Essence Of Dread": "忌惮之破空精华",
    "Essence Of Delirium": "谵妄精华", "Essence Of Insanity": "错乱精华", "Essence Of Hysteria": "浮夸精华",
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
    "Essence Of Desolation": "哀恸精华",

    # ================= 碎片 =================
    "Simulacrum Splinter": "梦魇拟像裂片", "Reality Fragment": "现实碎片", "Awakening Fragment": "觉醒碎片",
    "Devouring Fragment": "灭界碎片", "Synthesising Fragment": "追忆碎片", "Blazing Fragment": "焚焰碎片",
    "Decaying Fragment": "枯败碎片", "Divine Vessel": "禁灵之瓶", "An Audience With The King": "谒王之约",
    "Hivebrain Gland": "虫脑腺体", "Timeless Karui Emblem": "永恒卡鲁印记", "Voidborn Reliquary Key": "圣物厅钥匙：虚空血脉",
    "Timeless Eternal Emblem": "永恒帝国印记", "Timeless Vaal Emblem": "永恒瓦尔印记", "Timeless Maraketh Emblem": "永恒马拉克斯印记",
    "Timeless Templar Emblem": "永恒圣堂印记", "The Black Barya": "漆黑巴雅", "Simulacrum": "梦魇拟像",
    "Timeless Maraketh Splinter": "永恒马拉克斯裂片", "Reverent Fragment": "虔敬碎片", "Lonely Fragment": "孤寂碎片",
    "Timeless Karui Splinter": "永恒卡鲁裂片", "Timeless Templar Splinter": "永恒圣堂裂片", "Ritual Vessel": "驱灵法器",
    "Traumatic Fragment": "创痛碎片", "Timeless Eternal Empire Splinter": "永恒帝国裂片", "Crescent Splinter": "新月裂片",
    "Timeless Vaal Splinter": "永恒瓦尔裂片", "Cosmic Fragment": "寰宇碎片", "Ritual Splinter": "驱灵裂片",
    "Sacred Blossom": "神圣之花", "Droxs Crest": "狄洛克斯之冠", "Veritanias Crest": "维利塔妮娅之冠",
    "Barans Crest": "巴兰之冠", "Phoenix": "记忆碎片(不死鸟)", "Minot": "记忆碎片(牛头人)",
    "Chimer": "记忆碎片(奇美拉)", "Al Hezmins Crest": "阿尔赫兹敏之冠", "Hydra": "记忆碎片(九头蛇)",
    "Syndicate Medallion": "辛迪加徽章", "Valdos Puzzle Box": "瓦尔多的谜之匣", "Memory Of Reverence": "敬仰之回忆",
    "Echo Of Reverence": "敬仰之回响", "Fragment Of Eradication": "裂界守卫：寂灭碎片", "Fragment Of Enslavement": "裂界守卫：奴役碎片",
    "Fragment Of Purification": "裂界守卫：净世碎片", "Fragment Of Constriction": "裂界守卫：约束碎片",
    "Fragment Of Shape": "塑形碎片", "Fragment Of Emptiness": "空虚碎片", "Fragment Of Terror": "恐怖碎片",
    "Fragment Of Knowledge": "知识碎片", "Echo Of Loneliness": "孤寂之回响", "Echo Of Trauma": "创伤之回响",
    "Memory Of Loneliness": "孤寂之回忆", "Memory Of Trauma": "创伤之回忆", "Offer": "女神祭品(系列)",
    "Offer Dedication": "女神祭献", "Offer Gift": "女神之礼", "Offer Tribute": "女神贡品",
    "The Mavens Writ": "贤主敕令", "Cursed Poppet": "诅咒 Poppet", "Royal Visage": "Royal Visage",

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
}

# ================= 核心：构建绝对安全的模糊匹配字典 =================
def normalize_key(text):
    """把英文全部转小写，并且去掉所有非字母数字的字符（空格、撇号、连字符等）"""
    if not text: return ""
    text = text.lower()
    return re.sub(r'[^a-z0-9]', '', text)

NORMALIZED_MAPPING = {normalize_key(k): v for k, v in NAME_MAPPING.items()}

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
        
        # 1. 查精准字典
        if en_name in NAME_MAPPING: 
            return NAME_MAPPING[en_name]
        
        # 2. 查模糊字典（无视大小写和标点）
        norm = normalize_key(en_name)
        if norm in NORMALIZED_MAPPING:
            return NORMALIZED_MAPPING[norm]
            
        # 3. 如果实在查不到，才返回原英文并打印警告
        print(f"  [!] 发现未翻译词条: {en_name}")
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
