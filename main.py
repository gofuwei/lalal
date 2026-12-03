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

# 📖 严格基于你的 CSV 实际返回英文进行绝对精确映射
NAME_MAPPING = {
    # ================= 命运卡 (修正大小写及遗漏) =================
    "Rain Of Chaos": "混沌之雨", "Shard Of Fate": "命运之晶", "The Floras Gift": "芙劳拉的赠礼",
    "Emperors Luck": "帝运", "Loyalty": "忠诚", "Gemcutters Promise": "宝石匠的允诺",
    "Volatile Power": "不稳定的力量", "The Watcher": "凝视者", "The Void": "The 虚空",
    "The Hoarder": "宝箱", "Three Faces In The Dark": "黑暗三面", "The Summoner": "召喚師",
    "The Sword Kings Salute": "剑圣的致敬", "Chaotic Disposition": "浑沌性情",
    "The Forward Gaze": "放远目光", "The Warden": "典狱长", "Hubris": "狂妄",
    "Dying Anguish": "消逝之怒", "The Tinkerers Table": "修补匠之桌", "The Last Laugh": "笑到最后",
    "The Stormcaller": "风暴使者", "Lingering Remnants": "稍纵即逝", "Earth Drinker": "大地吞食者",
    "Akils Prophecy": "阿凯的预言", "The Undaunted": "无畏者", "Arrogance Of The Vaal": "瓦尔的傲慢",
    "Left To Fate": "听天由命", "Destined To Crumble": "殒落的命运", "The Dapper Prodigy": "极致不凡",
    "The Breach": "The 裂隙", "The Cataclysm": "巨变", "Forbidden Power": "禁忌之力",
    "Justified Ambition": "志向高远", "The Blessing Of Moosh": "穆希保佑", "The Price Of Protection": "保护的代价",
    "The Tireless Extractor": "恒久榨取", "Deathly Designs": "致命谋划", "The Bitter Blossom": "猛烈绽放",
    "Lucky Connections": "好运连连", "Gemcutters Mercy": "宝石匠的仁慈", "Merciless Armament": "无情军械",
    "Acclimatisation": "气候适应", "Gift Of Asenath": "安赛娜丝的馈赠", "Prejudice": "成见",
    "The Price Of Prescience": "预见的代价", "Brush Paint And Palette": "笔墨横姿", "The Wolverine": "金刚狼",
    "A Stone Perfected": "完美之石", "The Spark And The Flame": "闪光与火焰", "The Escape": "逃亡",
    "The Offspring": "苗裔", "Atziris Arsenal": "阿兹里的武器库", "Alluring Bounty": "诱人的奖赏",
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
    "The Web": "命运之网", "Divine Shard": "Divine Shard", "Imperfect Memories": "不完美的回忆",
    "Perfection": "至臻完美", "Void Of The Elements": "元素虚空",
    
    # 之前已经存在且没问题的命运卡 (保留部分常用的)
    "The Apothecary": "药剂师", "Pearls Before Swine": "明珠暗投", "The Price of Devotion": "虔诚的代价",
    "The Demon": "恶魔", "The Slumbering Beast": "沉睡之兽", "The Eye of Terror": "恐怖之眼",
    "Fire Of Unknown Origin": "无根之火", "Choking Guilt": "窒息愧疚", "The Doctor": "疯医",
    "The Miracle": "奇迹", "The Insane Cat": "失智猫咪", "The Fiend": "劣魔", "Divine Justice": "神圣的正义",
    "The Immortal": "永恒不朽", "I See Brothers": "兄弟之容", "Love Through Ice": "跨冰之恋",
    "Reflection of the Heart": "心之倒影", "Brother's Gift": "兄弟赐福", "Seven Years Bad Luck": "七年厄运",
    "Desecrated Virtue": "被亵渎的美德", "Succor of the Sinless": "无罪之援", "Luminous Trove": "锃亮的宝箱",
    "The Soul": "灵魂", "The Nurse": "照料者", "Lucky Bastion": "幸运堡垒", "Mawr Blaidd": "狼之信物",
    "Apocalypse": "天启", "Squandered Prosperity": "挥霍无度", "Remembrance": "铭记", "The Endless Darkness": "无尽黑暗",
    "Outfoxed": "以计取胜", "The Progeny of Lunaris": "月影的子嗣", "The Destination": "目的地",
    "The Sephirot": "生命之树", "The Gulf": "天人永隔", "The Chosen": "天选", "Energy Sword": "能量之刃",
    "The Eternal War": "永恒之战", "Home": "家园", "Divine Beauty": "至美圣容", "Rebirth": "重生",
    "Peaceful Moments": "安宁之时", "The Price of Loyalty": "忠诚的代价", "The Lake": "卡兰德之湖",
    "Temperance": "千锤百炼", "The Artist": "艺者", "The Mayor": "庄园主", "The Forbidden Fruit": "禁忌果实",
    "Altered Perception": "改变知觉", "The Patient": "病患", "The Journey": "旅程", "Monochrome": "黑白世界",
    "The Leviathan": "海怪", "The Shieldbearer": "持盾人", "The Fox in the Brambles": "荆林之狐",
    "Lonely Warrior": "孤胆英雄", "The King's Heart": "王者之心", "The Everlasting": "永世长存",
    "Darker Half": "黑暗半面", "Winter's Embrace": "凛冬之拥", "The Twilight Moon": "暮光之月",
    "The World Eater": "噬界者", "The Eye of the Dragon": "龙之眼", "The Garish Power": "炫耀之力",
    "The Vast": "平壤", "The Fortunate": "垂青之运", "The Prince of Darkness": "黑暗君王", "Lachrymal Necrosis": "泪腺坏死",
    "The Hook": "钩子", "Boon of the First Ones": "初子赐福", "Matryoshka": "套娃", "A Modest Request": "微末的请求",
    "The Fishmonger": "鱼贩", "The Mad King": "狂王", "Who Asked": "求取之人", "The Side Quest": "支线任务",
    "Terrible Secret of Space": "洪荒秘辛", "Something Dark": "黑暗之物", "The Throne": "王座",
    "Auspicious Ambitions": "吉庆雄心", "The Last Supper": "最后的晚餐", "Tranquillity": "宁静",
    "The Hive of Knowledge": "知识之巢", "The Catch": "隐情", "The Heroic Shot": "英勇打击",
    "The Fletcher": "制箭者", "Avian Pursuit": "猛禽追猎", "The Admirer": "仰慕者", "The Deceiver": "狡徒",
    "The Long Watch": "漫长守望", "The Enlightened": "智慧启蒙", "The Thaumaturgist": "大奇术师",
    "The Formless Sea": "无迹之海", "Lethean Temptation": "遗忘诱惑", "The Tumbleweed": "风滚草",
    "The Inoculated": "移花接木", "Fateful Meeting": "命中注定", "The Wretched": "死灵遗物",
    "The Wilted Rose": "枯萎玫瑰", "The Endurance": "耐久者", "The Valkyrie": "女之武神", "The Union": "联姻",
    "The Surgeon": "外科医师", "The Scholar": "学者", "The Risk": "危机", "The Rabid Rhoa": "疯狂恐喙鸟",
    "The Primordial": "起源", "The Professor": "教授", "The Offering": "奉献", "The Old Man": "老人",
    "The One With All": "完人", "The One That Got Away": "离开的人是你", "The Opulent": "净白",
    "The Messenger": "信使", "The Mercenary": "佣兵", "The Lunaris Priestess": "月影女祭司",
    "The Lover": "情人", "The Lord of Celebration": "欢庆领主", "The Lion": "雄狮",
    "The Last One Standing": "屹立不败之人", "The King's Blade": "国王之刃", "The Jester": "小丑",
    "The Iron Bard": "钢铁诗人", "The Insatiable": "永不满足", "The Innocent": "无辜者", "The Hale Heart": "壮心不已",
    "The Gemcutter": "珠宝匠", "The Gambler": "赌徒", "The Forsaken": "遗弃之物", "The Fool": "愚人",
    "The Feast": "盛宴", "The Easy Stroll": "轻松漫步", "The Dragon": "巨龙", "The Doppelganger": "傀儡",
    "The Dark Mage": "黑暗术者", "The Darkest Dream": "深深黑梦", "The Craving": "渴求", "The Carrion Crow": "食腐掠鸦",
    "The Catalyst": "灾变", "The Calling": "越界的呼唤", "The Brittle Emperor": "枯骨皇帝",
    "The Brawny Battle Mage": "强壮的战斗法师", "The Body": "血肉之躯", "The Blazing Fire": "灼热之火",
    "The Beast": "狂兽", "The Battle Born": "战火锻造", "The Bear Woman": "熊女", "The Avenger": "复仇者",
    "The Astromancer": "星象学家", "The Arena Champion": "竞技场冠军", "The Archmage's Right Hand": "大法师的右手",
    "The Adventuring Spirit": "冒险精神", "The Academic": "学院派", "The Thief": "盗贼", "The Skeleton": "魔侍",
    "The Sigil": "魔符", "The Saint's Treasure": "圣人之礼", "The Ruthless Ceinture": "残酷之环",
    "The Rusted Bard": "锈铁诗人", "The Return of the Rat": "硕鼠归来", "The Realm": "家的捷径", "The Queen": "女王",
    "The Puzzle": "谜题", "The Porcupine": "射成筛子", "The Polymath": "博学者", "The Poet": "诗人",
    "The Pack Leader": "群聚之首", "The Pact": "契约", "The Mountain": "山脉", "The Moth": "飞蛾",
    "The Lord in Black": "暗黑之王", "The Long Con": "长线钓鱼", "The Lich": "巫妖", "The Jeweller's Boon": "珠宝匠的福祉",
    "The Hermit": "隐士", "The Harvester": "收获者", "The Gully": "沟壑", "The Growth": "生长",
    "The Great Design": "伟大设计", "The Grave Knowledge": "亡灵智慧", "The Gentleman": "绅士之风",
    "The Geomancer": "风水师", "The Fox": "狡狐", "The Forgotten Treasure": "被遗忘的宝藏",
    "The Finishing Touch": "终结一触", "The Emptiness": "空虚", "The Drunken Aristocrat": "酒醉贵族",
    "The Dog": "狗", "The Deep Ones": "深渊之子", "The Deal": "交易", "The Damned": "咒诅之灵",
    "The Cursed King": "诅咒之王", "The Coming Storm": "风暴来袭", "The Cache": "密藏",
    
    # ================= 通货 =================
    "Vivid Lifeforce": "活性黄晶命能", "Primal Lifeforce": "原始蓝晶命能", "Wild Lifeforce": "狂野紫晶命能",
    "Rogues Marker": "赏金猎人印记", "Alt": "改造石", "Fusing": "链结石", "Alch": "点金石",
    "Scour": "重铸石", "Jewellers": "工匠石", "Portal": "传送卷轴", "Transmute": "蜕变石", "Wisdom": "知识卷轴",
    "Vaal": "瓦尔宝珠", "Aug": "增幅石", "Chrome": "幻色石", "Exalted": "崇高石", "Gcp": "宝石匠的棱镜",
    "Regret": "后悔石", "Scrap": "护甲片", "Regal": "富豪石", "Bauble": "玻璃弹珠", "Chance": "机会石",
    "Annul": "剥离石", "Whetstone": "磨刀石", "Blessed": "祝福石", "Originators Exalted Orb": "Originator's 崇高石",
    "Tainted Armourers Scrap": "污秽护甲片", "Tainted Jewellers Orb": "污秽工匠石", "Tainted Blacksmiths Whetstone": "污秽磨刀石",
    "Mavens Chisel Of Avarice": "贪婪之贤主钉", "Tainted Divine Orb": "污秽神圣石", "Mavens Chisel Of Procurement": "征用之贤主钉",
    "Mavens Chisel Of Proliferation": "激增之贤主钉", "Mavens Chisel Of Divination": "神恩之贤主钉",
    "Mavens Chisel Of Threads": "Maven's Chisel of Threads", "Soul 核心 of Instability": "Soul 核心 of Instability",
    "Elders Exalted Orb": "裂界者的崇高石", "Hinekoras Lock": "辛格拉的发辫", "Shapers Exalted Orb": "塑界者的崇高石",
    "Awakeners Orb": "觉醒者之石", "Redeemers Exalted Orb": "救赎者的崇高石", "Mavens Orb": "贤主宝珠",
    "Hunters Exalted Orb": "猎人的崇高石", "Warlords Exalted Orb": "督军的崇高石", "Crusaders Exalted Orb": "圣战者的崇高石",
    "Soul 核心 of Intellect": "Soul 核心 of Intellect", "Mirror": "卡兰德的魔镜", "Soul 核心 of Might": "Soul 核心 of Might",
    "Cluster Fog": "折射之雾", "Sacred Lifeforce": "神圣白晶命能", "Sandswept Lifeforce": "流沙命能",
    
    # 补充之前就有的通货项
    "Abrasive Catalyst": "研磨催化剂", "Accelerating Catalyst": "加速催化剂", "Ancient Orb": "远古石",
    "Armourer's Scrap": "护甲片", "Awakener's Orb": "觉醒者之石", "Blacksmith's Whetstone": "磨刀石",
    "Blessed Orb": "祝福石", "Chaos Orb": "混沌石", "Chromatic Orb": "幻色石", "Crusader's Exalted Orb": "圣战者的崇高石",
    "Crystallised Rancour": "憎恨结晶", "Dextral Catalyst": "右旋催化剂", "Divine Orb": "神圣石",
    "Elder's Exalted Orb": "裂界者的崇高石", "Eldritch Chaos Orb": "古灵混沌石", "Eldritch Exalted Orb": "古灵崇高石",
    "Eldritch Orb of Annulment": "古灵剥离石", "Enkindling Orb": "启明石", "Exalted Orb": "崇高石",
    "Exceptional Eldritch Ember": "卓越古灵余烬", "Exceptional Eldritch Ichor": "卓越古灵溶液", "Fertile Catalyst": "丰沃催化剂",
    "Flesh of Xesht": "薛斯的血肉", "Foulborn Exalted Orb": "秽生崇高石", "Foulborn Orb of Augmentation": "秽生增幅石",
    "Foulborn Regal Orb": "秽生富豪石", "Fracturing Orb": "破溃宝珠", "Fracturing Shard": "破溃碎片",
    "Gemcutter's Prism": "宝石匠的棱镜", "Glassblower's Bauble": "玻璃弹珠", "Grand Eldritch Ember": "上级古灵余烬",
    "Grand Eldritch Ichor": "上级古灵溶液", "Greater Eldritch Ember": "高级古灵余烬", "Greater Eldritch Ichor": "高级古灵溶液",
    "Hinekora's Lock": "辛格拉的发辫", "Hunter's Exalted Orb": "猎人的崇高石", "Imbued Catalyst": "灌注催化剂",
    "Instilling Orb": "灌顶石", "Intrinsic Catalyst": "内在催化剂", "Jeweller's Orb": "工匠石",
    "Lesser Eldritch Ember": "次级古灵余烬", "Lesser Eldritch Ichor": "次级古灵溶液", "Maven's Chisel of Avarice": "贪婪之贤主钉",
    "Maven's Chisel of Divination": "神恩之贤主钉", "Maven's Chisel of Procurement": "征用之贤主钉",
    "Maven's Chisel of Proliferation": "激增之贤主钉", "Maven's Chisel of Threads": "Maven's Chisel of Threads",
    "Mirror Shard": "卡兰德的魔镜碎片", "Mirror of Kalandra": "卡兰德的魔镜", "Noxious Catalyst": "有害催化剂",
    "Orb of Alchemy": "点金石", "Orb of Alteration": "改造石", "Orb of Annulment": "剥离石", "Orb of Augmentation": "增幅石",
    "Orb of Chance": "机会石", "Orb of Conflict": "冲突石", "Orb of Dominance": "统御宝珠", "Orb of Fusing": "链结石",
    "Orb of Intention": "意念石", "Orb of Regret": "后悔石", "Orb of Remembrance": "铭记石", "Orb of Scouring": "重铸石",
    "Orb of Transmutation": "蜕变石", "Orb of Unmaking": "粉碎石", "Orb of Unravelling": "解析石",
    "Originator's Exalted Orb": "Originator's 崇高石", "Portal Scroll": "传送卷轴", "Primal Crystallised Lifeforce": "原始蓝晶命能",
    "Primordial Exalted Orb": "起源珠宝 崇高石", "Prismatic Catalyst": "棱光催化剂", "Redeemer's Exalted Orb": "救赎者的崇高石",
    "Reflecting Mist": "倒映薄雾", "Refracting Fog": "折射之雾", "Regal Orb": "富豪石", "Rogue's Marker": "赏金猎人印记",
    "Sacred Crystallised Lifeforce": "神圣白晶命能", "Sacred Orb": "崇神石", "Scroll of Wisdom": "知识卷轴",
    "Shaper's Exalted Orb": "塑界者的崇高石", "Sinistral Catalyst": "左旋催化剂", "Soul Core of Finesse": "灵核娴熟之",
    "Soul Core of Instability": "Soul 核心 of Instability", "Soul Core of Intellect": "Soul 核心 of Intellect",
    "Soul Core of Might": "Soul 核心 of Might", "Stacked Deck": "未知的命运卡", "Tailoring Orb": "裁剪石",
    "Tainted Armourer's Scrap": "污秽护甲片", "Tainted Blacksmith's Whetstone": "污秽磨刀石", "Tainted Catalyst": "污秽催化剂",
    "Tainted Chaos Orb": "污秽混沌石", "Tainted Chromatic Orb": "污秽幻色石", "Tainted Divine Teardrop": "污染神泪",
    "Tainted Exalted Orb": "污秽崇高石", "Tainted Jeweller's Orb": "污秽工匠石", "Tainted Mythic Orb": "污秽神秘石",
    "Tainted Orb of Fusing": "污秽链结石", "Tempering Catalyst": "回火催化剂", "Tempering Orb": "回火石",
    "Transmutation Shard": "蜕变石碎片", "Turbulent Catalyst": "猛烈催化剂", "Unstable Catalyst": "不稳定的催化剂",
    "Vaal Orb": "瓦尔宝珠", "Veiled Chaos Orb": "加密混沌石", "Veiled Exalted Orb": "加密崇高石",
    "Vivid Crystallised Lifeforce": "活性黄晶命能", "Volatile Vaal Orb": "无常瓦尔宝珠", "Warlord's Exalted Orb": "督军的崇高石",
    "Wild Crystallised Lifeforce": "狂野紫晶命能", "Alchemy Shard": "点金石碎片",
    
    # ================= 精华 =================
    "Essence of Trickery": "Essence of Trickery", "Muttering Essence Of Anger": "愤怒之呢喃精华",
    "Wailing Essence Of Doubt": "疑惑之哀嚎精华", "Wailing Essence Of Torment": "折磨之哀嚎精华",
    "Weeping Essence Of Doubt": "疑惑之啼泣精华", "Muttering Essence Of Hatred": "憎恨之呢喃精华",
    "Wailing Essence Of Rage": "肆虐之哀嚎精华",
    # 补充之前的精华
    "Deafening Essence of Zeal": "热情之破空精华", "Deafening Essence of Scorn": "傲视之破空精华",
    "Deafening Essence of Contempt": "轻视之破空精华", "Deafening Essence of Woe": "悲痛之破空精华",
    "Deafening Essence of Rage": "肆虐之破空精华", "Deafening Essence of Envy": "忌妒之破空精华",
    "Essence of Horror": "极恐精华", "Deafening Essence of Sorrow": "哀惜之破空精华",
    "Deafening Essence of Spite": "刻毒之破空精华", "Deafening Essence of Torment": "折磨之破空精华",
    "Deafening Essence of Anger": "愤怒之破空精华", "Deafening Essence of Fear": "恐惧之破空精华",
    "Deafening Essence of Loathing": "厌恶之破空精华", "Deafening Essence of Wrath": "雷霆之破空精华",
    "Deafening Essence of Greed": "贪婪之破空精华", "Deafening Essence of Hatred": "憎恨之破空精华",
    "Deafening Essence of Doubt": "疑惑之破空精华", "Deafening Essence of Suffering": "苦难之破空精华",
    "Deafening Essence of Anguish": "煎熬之破空精华", "Deafening Essence of Misery": "凄惨之破空精华",
    "Deafening Essence of Dread": "忌惮之破空精华", "Essence of Delirium": "谵妄精华",
    "Essence of Insanity": "错乱精华", "Essence of Hysteria": "浮夸精华",
    "Shrieking Essence of Contempt": "轻视之尖啸精华", "Shrieking Essence of Zeal": "热情之尖啸精华",
    "Shrieking Essence of Scorn": "傲视之尖啸精华", "Shrieking Essence of Rage": "肆虐之尖啸精华",
    "Shrieking Essence of Sorrow": "哀惜之尖啸精华", "Shrieking Essence of Loathing": "厌恶之尖啸精华",
    "Shrieking Essence of Woe": "悲痛之尖啸精华", "Shrieking Essence of Torment": "折磨之尖啸精华",
    "Shrieking Essence of Greed": "贪婪之尖啸精华", "Shrieking Essence of Envy": "忌妒之尖啸精华",
    "Shrieking Essence of Fear": "恐惧之尖啸精华", "Shrieking Essence of Anger": "愤怒之尖啸精华",
    "Shrieking Essence of Spite": "刻毒之尖啸精华", "Shrieking Essence of Wrath": "雷霆之尖啸精华",
    "Shrieking Essence of Suffering": "苦难之尖啸精华", "Shrieking Essence of Hatred": "憎恨之尖啸精华",
    "Shrieking Essence of Doubt": "疑惑之尖啸精华", "Shrieking Essence of Dread": "忌惮之尖啸精华",
    "Shrieking Essence of Misery": "凄惨之尖啸精华", "Shrieking Essence of Anguish": "煎熬之尖啸精华",
    "Screaming Essence of Zeal": "热情之咆哮精华", "Screaming Essence of Suffering": "苦难之咆哮精华",
    "Screaming Essence of Greed": "贪婪之咆哮精华", "Screaming Essence of Hatred": "憎恨之咆哮精华",
    "Screaming Essence of Wrath": "雷霆之咆哮精华", "Screaming Essence of Torment": "折磨之咆哮精华",
    "Screaming Essence of Envy": "忌妒之咆哮精华", "Screaming Essence of Contempt": "轻视之咆哮精华",
    "Screaming Essence of Woe": "悲痛之咆哮精华", "Screaming Essence of Anguish": "煎熬之咆哮精华",
    "Screaming Essence of Fear": "恐惧之咆哮精华", "Screaming Essence of Scorn": "傲视之咆哮精华",
    "Screaming Essence of Anger": "愤怒之咆哮精华", "Screaming Essence of Sorrow": "哀惜之咆哮精华",
    "Screaming Essence of Spite": "刻毒之咆哮精华", "Screaming Essence of Rage": "肆虐之咆哮精华",
    "Screaming Essence of Doubt": "疑惑之咆哮精华", "Screaming Essence of Dread": "忌惮之咆哮精华",
    "Screaming Essence of Loathing": "厌恶之咆哮精华", "Screaming Essence of Misery": "凄惨之咆哮精华",
    "Wailing Essence of Contempt": "轻视之哀嚎精华", "Wailing Essence of Suffering": "苦难之哀嚎精华",
    "Wailing Essence of Zeal": "热情之哀嚎精华", "Wailing Essence of Anguish": "煎熬之哀嚎精华",
    "Wailing Essence of Hatred": "憎恨之哀嚎精华", "Wailing Essence of Fear": "恐惧之哀嚎精华",
    "Wailing Essence of Greed": "贪婪之哀嚎精华", "Wailing Essence of Loathing": "厌恶之哀嚎精华",
    "Wailing Essence of Sorrow": "哀惜之哀嚎精华", "Wailing Essence of Spite": "刻毒之哀嚎精华",
    "Wailing Essence of Woe": "悲痛之哀嚎精华", "Wailing Essence of Wrath": "雷霆之哀嚎精华",
    "Wailing Essence of Anger": "愤怒之哀嚎精华",
    "Weeping Essence of Fear": "恐惧之啼泣精华", "Weeping Essence of Wrath": "雷霆之啼泣精华",
    "Weeping Essence of Anger": "愤怒之啼泣精华", "Weeping Essence of Contempt": "轻视之啼泣精华",
    "Weeping Essence of Hatred": "憎恨之啼泣精华", "Weeping Essence of Rage": "肆虐之啼泣精华",
    "Weeping Essence of Sorrow": "哀惜之啼泣精华", "Weeping Essence of Greed": "贪婪之啼泣精华",
    "Weeping Essence of Torment": "折磨之啼泣精华", "Weeping Essence of Woe": "悲痛之啼泣精华",
    "Weeping Essence of Suffering": "苦难之啼泣精华",
    "Muttering Essence of Greed": "贪婪之呢喃精华", "Muttering Essence of Sorrow": "哀惜之呢喃精华",
    "Muttering Essence of Contempt": "轻视之呢喃精华", "Muttering Essence of Fear": "恐惧之呢喃精华",
    "Muttering Essence of Woe": "悲痛之呢喃精华",
    "Whispering Essence of Hatred": "憎恨之低语精华", "Whispering Essence of Woe": "悲痛之低语精华",
    "Whispering Essence of Contempt": "轻视之低语精华", "Whispering Essence of Greed": "贪婪之低语精华",
    "Essence of Desolation": "哀恸精华",

    # ================= 碎片 =================
    "Valdos Puzzle Box": "瓦尔多的谜之匣", "The Mavens Writ": "贤主敕令", "Cursed Poppet": "诅咒 Poppet",
    "Royal Visage": "Royal Visage", "Veritanias Crest": "维利塔妮娅之冠", "Droxs Crest": "狄洛克斯之冠",
    "Phoenix": "记忆碎片(不死鸟)", "Barans Crest": "巴兰之冠", "Chimer": "记忆碎片(奇美拉)",
    "Minot": "记忆碎片(牛头人)", "Al Hezmins Crest": "阿尔赫兹敏之冠", "Hydra": "记忆碎片(九头蛇)",
    "Offer": "女神祭品(系列)", "Offer Dedication": "女神祭献", "Offer Gift": "女神之礼", "Offer Tribute": "女神贡品",
    # 补充之前的碎片
    "The Black Barya": "漆黑巴雅", "Zorath's Eye of the Inevitable": "必然之佐拉斯之眼",
    "Voidborn Reliquary Key": "圣物厅钥匙：虚空血脉", "Gift to the Goddess": "女神之礼",
    "Syndicate Medallion": "辛迪加徽章", "Echo of Reverence": "敬仰之回响", "Simulacrum": "梦魇拟像",
    "Devouring Fragment": "灭界碎片", "Dedication to the Goddess": "女神祭献", "Reality Fragment": "现实碎片",
    "Fragment of Knowledge": "知识碎片", "Decaying Fragment": "枯败碎片", "Cosmic Fragment": "寰宇碎片",
    "Fragment of Shape": "塑形碎片", "Reverent Fragment": "虔敬碎片", "Memory of Reverence": "敬仰之回忆",
    "Echo of Loneliness": "孤寂之回响", "Echo of Trauma": "创伤之回响", "Blazing Fragment": "焚焰碎片",
    "Fragment of Terror": "恐怖碎片", "Sacred Blossom": "神圣之花", "An Audience With The King": "谒王之约",
    "Fragment of Emptiness": "空虚碎片", "Zorath's Eye of Authority": "威权之佐拉斯之眼",
    "Zorath's Eye of Malevolence": "恶意之佐拉斯之眼", "Fragment of Eradication": "裂界守卫：寂灭碎片",
    "Fragment of Enslavement": "裂界守卫：奴役碎片", "Timeless Maraketh Emblem": "永恒马拉克斯印记",
    "Fragment of Purification": "裂界守卫：净世碎片", "Ritual Vessel": "驱灵法器", "Fragment of Constriction": "裂界守卫：约束碎片",
    "The Maven's Writ": "贤主敕令", "Tribute to the Goddess": "女神贡品", "Fragment of the Chimera": "记忆碎片(奇美拉)",
    "Timeless Vaal Emblem": "永恒瓦尔印记", "Timeless Templar Emblem": "永恒圣堂印记", "Timeless Eternal Emblem": "永恒帝国印记",
    "Zorath's Eye of the Endless": "无尽之佐拉斯之眼", "Timeless Karui Emblem": "永恒卡鲁印记",
    "Synthesising Fragment": "追忆碎片", "Lonely Fragment": "孤寂碎片", "Fragment of the Hydra": "记忆碎片(九头蛇)",
    "Hivebrain Gland": "虫脑腺体", "Fragment of the Minotaur": "记忆碎片(牛头人)", "Traumatic Fragment": "创痛碎片",
    "Memory of Trauma": "创伤之回忆", "Fragment of the Phoenix": "记忆碎片(不死鸟)", "Crescent Splinter": "新月裂片",
    "Memory of Loneliness": "孤寂之回忆", "Offering to the Goddess": "女神祭品", "Baran's Crest": "巴兰之冠",
    "Drox's Crest": "狄洛克斯之冠", "Veritania's Crest": "维利塔妮娅之冠", "Awakening Fragment": "觉醒碎片",
    "Al-Hezmin's Crest": "阿尔赫兹敏之冠", "Divine Vessel": "禁灵之瓶", "Ritual Splinter": "驱灵裂片",
    "Simulacrum Splinter": "梦魇拟像裂片", "Timeless Eternal Empire Splinter": "永恒帝国裂片",
    "Timeless Templar Splinter": "永恒圣堂裂片", "Timeless Maraketh Splinter": "永恒马拉克斯裂片",
    "Timeless Vaal Splinter": "永恒瓦尔裂片", "Timeless Karui Splinter": "永恒卡鲁裂片",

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

    # --- 必须兼容大小写变体 (因为 API 总是胡乱大写) ---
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
        # 强制精确匹配，不再做任何 replace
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
