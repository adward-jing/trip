"""酒店数据"""

HOTELS = [
    # ===== 杭州 =====
    {"id": "hz-h1", "name": "西湖边民宿", "city": "杭州", "price_per_night": 320,
     "rating": 4.5, "lat": 30.2400, "lng": 120.1500, "address": "西湖区龙井路"},
    {"id": "hz-h2", "name": "杭州如家酒店", "city": "杭州", "price_per_night": 180,
     "rating": 3.8, "lat": 30.2700, "lng": 120.1600, "address": "上城区解放路"},
    {"id": "hz-h3", "name": "杭州全季酒店", "city": "杭州", "price_per_night": 260,
     "rating": 4.3, "lat": 30.2600, "lng": 120.1700, "address": "下城区体育场路"},

    # ===== 成都 =====
    {"id": "cd-h1", "name": "成都太古里酒店", "city": "成都", "price_per_night": 380,
     "rating": 4.6, "lat": 30.6500, "lng": 104.0800, "address": "锦江区中纱帽街"},
    {"id": "cd-h2", "name": "成都汉庭酒店", "city": "成都", "price_per_night": 160,
     "rating": 3.9, "lat": 30.6700, "lng": 104.0600, "address": "武侯区一环路"},
    {"id": "cd-h3", "name": "成都亚朵酒店", "city": "成都", "price_per_night": 280,
     "rating": 4.4, "lat": 30.6600, "lng": 104.0700, "address": "青羊区光华村街"},

    # ===== 苏州 =====
    {"id": "sz-h1", "name": "苏州园林酒店", "city": "苏州", "price_per_night": 350,
     "rating": 4.5, "lat": 31.3100, "lng": 120.6200, "address": "姑苏区平江路"},
    {"id": "sz-h2", "name": "苏州7天连锁", "city": "苏州", "price_per_night": 140,
     "rating": 3.7, "lat": 31.3200, "lng": 120.6000, "address": "姑苏区干将路"},
    {"id": "sz-h3", "name": "苏州桔子水晶", "city": "苏州", "price_per_night": 240,
     "rating": 4.3, "lat": 31.3000, "lng": 120.6100, "address": "工业园区星海街"},

    # ===== 南京 =====
    {"id": "nj-h1", "name": "南京夫子庙酒店", "city": "南京", "price_per_night": 300,
     "rating": 4.4, "lat": 32.0200, "lng": 118.7900, "address": "秦淮区夫子庙"},
    {"id": "nj-h2", "name": "南京莫泰酒店", "city": "南京", "price_per_night": 150,
     "rating": 3.8, "lat": 32.0600, "lng": 118.7900, "address": "玄武区中山路"},
    {"id": "nj-h3", "name": "南京丽枫酒店", "city": "南京", "price_per_night": 220,
     "rating": 4.2, "lat": 32.0500, "lng": 118.8000, "address": "鼓楼区中央路"},
    # ===== 北京 =====
    {"id": "bj-h1", "name": "北京王府井希尔顿", "city": "北京", "price_per_night": 680,
     "rating": 4.7, "lat": 39.9140, "lng": 116.4100, "address": "东城区王府井大街"},
    {"id": "bj-h2", "name": "北京如家前门店", "city": "北京", "price_per_night": 220,
     "rating": 3.8, "lat": 39.8980, "lng": 116.3950, "address": "西城区前门大街"},
    {"id": "bj-h3", "name": "北京全季西单店", "city": "北京", "price_per_night": 380,
     "rating": 4.3, "lat": 39.9080, "lng": 116.3740, "address": "西城区西单北大街"},

    # ===== 上海 =====
    {"id": "sh-h1", "name": "上海外滩茂悦", "city": "上海", "price_per_night": 720,
     "rating": 4.7, "lat": 31.2450, "lng": 121.4900, "address": "黄浦区中山东一路"},
    {"id": "sh-h2", "name": "上海汉庭南京路店", "city": "上海", "price_per_night": 230,
     "rating": 3.9, "lat": 31.2360, "lng": 121.4790, "address": "黄浦区南京东路"},
    {"id": "sh-h3", "name": "上海全季陆家嘴店", "city": "上海", "price_per_night": 420,
     "rating": 4.4, "lat": 31.2390, "lng": 121.5050, "address": "浦东新区陆家嘴"},

    # ===== 西安 =====
    {"id": "xa-h1", "name": "西安钟楼希尔顿", "city": "西安", "price_per_night": 450,
     "rating": 4.6, "lat": 34.2610, "lng": 108.9400, "address": "碑林区东大街"},
    {"id": "xa-h2", "name": "西安如家钟楼店", "city": "西安", "price_per_night": 160,
     "rating": 3.8, "lat": 34.2640, "lng": 108.9430, "address": "莲湖区西大街"},
    {"id": "xa-h3", "name": "西安亚朵大雁塔店", "city": "西安", "price_per_night": 300,
     "rating": 4.4, "lat": 34.2230, "lng": 108.9580, "address": "雁塔区小寨东路"},

    # ===== 重庆 =====
    {"id": "cq-h1", "name": "重庆解放碑洲际", "city": "重庆", "price_per_night": 500,
     "rating": 4.6, "lat": 29.5550, "lng": 106.5780, "address": "渝中区民族路"},
    {"id": "cq-h2", "name": "重庆汉庭洪崖洞店", "city": "重庆", "price_per_night": 180,
     "rating": 3.9, "lat": 29.5650, "lng": 106.5770, "address": "渝中区沧白路"},
    {"id": "cq-h3", "name": "重庆亚朵观音桥店", "city": "重庆", "price_per_night": 280,
     "rating": 4.3, "lat": 29.5720, "lng": 106.5500, "address": "江北区观音桥"},

    # ===== 广州 =====
    {"id": "gz-h1", "name": "广州天河希尔顿", "city": "广州", "price_per_night": 550,
     "rating": 4.6, "lat": 23.1360, "lng": 113.3250, "address": "天河区天河路"},
    {"id": "gz-h2", "name": "广州如家北京路店", "city": "广州", "price_per_night": 190,
     "rating": 3.8, "lat": 23.1270, "lng": 113.2630, "address": "越秀区北京路"},
    {"id": "gz-h3", "name": "广州全季珠江新城店", "city": "广州", "price_per_night": 350,
     "rating": 4.3, "lat": 23.1200, "lng": 113.3270, "address": "天河区珠江新城"},

    # ===== 三亚 =====
    {"id": "sy-h1", "name": "三亚亚龙湾丽思卡尔顿", "city": "三亚", "price_per_night": 1200,
     "rating": 4.8, "lat": 18.1910, "lng": 109.6370, "address": "吉阳区亚龙湾"},
    {"id": "sy-h2", "name": "三亚湾海景公寓", "city": "三亚", "price_per_night": 280,
     "rating": 4.0, "lat": 18.2060, "lng": 109.5030, "address": "天涯区三亚湾路"},
    {"id": "sy-h3", "name": "三亚海棠湾万豪", "city": "三亚", "price_per_night": 850,
     "rating": 4.6, "lat": 18.2310, "lng": 109.7330, "address": "海棠区海棠湾"},

    # ===== 厦门 =====
    {"id": "xm-h1", "name": "厦门鹭江宾馆", "city": "厦门", "price_per_night": 480,
     "rating": 4.6, "lat": 24.4630, "lng": 118.0830, "address": "思明区鹭江道"},
    {"id": "xm-h2", "name": "厦门如家曾厝垵店", "city": "厦门", "price_per_night": 170,
     "rating": 3.8, "lat": 24.4360, "lng": 118.1080, "address": "思明区曾厝垵"},
    {"id": "xm-h3", "name": "厦门全季中山路店", "city": "厦门", "price_per_night": 290,
     "rating": 4.3, "lat": 24.4580, "lng": 118.0870, "address": "思明区中山路"},

    # ===== 桂林 =====
    {"id": "gl-h1", "name": "桂林漓江大瀑布饭店", "city": "桂林", "price_per_night": 380,
     "rating": 4.5, "lat": 25.2700, "lng": 110.2900, "address": "秀峰区滨江路"},
    {"id": "gl-h2", "name": "桂林如家十字街店", "city": "桂林", "price_per_night": 140,
     "rating": 3.7, "lat": 25.2730, "lng": 110.2980, "address": "秀峰区中山中路"},
    {"id": "gl-h3", "name": "桂林阳朔悦榕庄", "city": "桂林", "price_per_night": 680,
     "rating": 4.7, "lat": 24.7730, "lng": 110.4880, "address": "阳朔县西街"},

    # ===== 昆明 =====
    {"id": "km-h1", "name": "昆明翠湖宾馆", "city": "昆明", "price_per_night": 360,
     "rating": 4.5, "lat": 25.0510, "lng": 102.7050, "address": "五华区翠湖西路"},
    {"id": "km-h2", "name": "昆明如家南屏街店", "city": "昆明", "price_per_night": 150,
     "rating": 3.8, "lat": 25.0390, "lng": 102.7100, "address": "五华区南屏步行街"},
    {"id": "km-h3", "name": "昆明全季金马碧鸡坊店", "city": "昆明", "price_per_night": 260,
     "rating": 4.2, "lat": 25.0380, "lng": 102.7040, "address": "西山区金碧路"},

    # ===== 哈尔滨 =====
    {"id": "hrb-h1", "name": "哈尔滨香格里拉", "city": "哈尔滨", "price_per_night": 520,
     "rating": 4.6, "lat": 45.7700, "lng": 126.6200, "address": "道里区友谊路"},
    {"id": "hrb-h2", "name": "哈尔滨如家中央大街店", "city": "哈尔滨", "price_per_night": 180,
     "rating": 3.8, "lat": 45.7730, "lng": 126.6260, "address": "道里区中央大街"},
    {"id": "hrb-h3", "name": "哈尔滨全季索菲亚店", "city": "哈尔滨", "price_per_night": 280,
     "rating": 4.3, "lat": 45.7730, "lng": 126.6310, "address": "道里区兆麟街"},

    # ===== 长沙 =====
    {"id": "cs-h1", "name": "长沙尼依格罗", "city": "长沙", "price_per_night": 580,
     "rating": 4.7, "lat": 28.1970, "lng": 112.9750, "address": "芙蓉区五一大道"},
    {"id": "cs-h2", "name": "长沙如家黄兴路店", "city": "长沙", "price_per_night": 170,
     "rating": 3.8, "lat": 28.1940, "lng": 112.9760, "address": "芙蓉区黄兴中路"},
    {"id": "cs-h3", "name": "长沙亚朵五一广场店", "city": "长沙", "price_per_night": 300,
     "rating": 4.4, "lat": 28.2000, "lng": 112.9730, "address": "芙蓉区五一大道"},

    # ===== 青岛 =====
    {"id": "qd-h1", "name": "青岛海尔洲际", "city": "青岛", "price_per_night": 450,
     "rating": 4.6, "lat": 36.0640, "lng": 120.3880, "address": "市南区澳门路"},
    {"id": "qd-h2", "name": "青岛如家栈桥店", "city": "青岛", "price_per_night": 160,
     "rating": 3.8, "lat": 36.0590, "lng": 120.3160, "address": "市南区太平路"},
    {"id": "qd-h3", "name": "青岛全季五四广场店", "city": "青岛", "price_per_night": 260,
     "rating": 4.3, "lat": 36.0640, "lng": 120.3880, "address": "市南区山东路"},
]
