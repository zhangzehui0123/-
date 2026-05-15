"""预置汽车数据 - 覆盖各价位段80+款车型"""
import json
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import DB_PATH, SAMPLE_DATA_DIR
from src.database.db_manager import (
    get_connection, init_database,
    insert_brand, insert_model, insert_trim,
    insert_feature, link_trim_feature, insert_pros_cons, insert_review
)
from src.database.car_images import get_car_image_url

# ============ 品牌数据 ============
BRANDS = [
    # 中国品牌
    ("比亚迪", "中国", "新能源汽车领导者，刀片电池技术领先"),
    ("长安", "中国", "百年车企，蓝鲸动力技术"),
    ("吉利", "中国", "自主品牌领军，收购沃尔沃"),
    ("哈弗", "中国", "长城旗下SUV专业品牌"),
    ("五菱", "中国", "人民的代步车，微型车之王"),
    ("小鹏", "中国", "智能电动汽车，XNGP辅助驾驶"),
    ("蔚来", "中国", "高端智能电动，换电模式开创者"),
    ("理想", "中国", "家庭智能电动车，增程式技术"),
    ("吉利银河", "中国", "吉利中高端新能源系列"),
    ("领克", "中国", "吉利与沃尔沃合资高端品牌"),
    ("极氪", "中国", "吉利旗下高端纯电品牌"),
    ("腾势", "中国", "比亚迪旗下高端品牌"),
    ("问界", "中国", "华为深度赋能的智能汽车"),
    ("零跑", "中国", "全域自研的造车新势力"),
    ("哪吒", "中国", "主打性价比的新能源品牌"),
    ("广汽埃安", "中国", "广汽集团旗下新能源品牌"),
    ("东风", "中国", "国有大型汽车集团"),
    ("红旗", "中国", "中国豪华汽车品牌"),
    ("深蓝", "中国", "长安旗下新能源品牌"),
    ("阿维塔", "中国", "长安/华为/宁德时代合资高端品牌"),
    ("岚图", "中国", "东风旗下高端新能源品牌"),
    # 合资/外资品牌
    ("特斯拉", "美国", "全球电动汽车先驱"),
    ("宝马", "德国", "豪华汽车品牌，操控标杆"),
    ("奔驰", "德国", "百年豪华汽车品牌"),
    ("奥迪", "德国", "科技豪华汽车品牌"),
    ("大众", "德国", "欧洲最大汽车集团"),
    ("丰田", "日本", "全球最大汽车制造商之一"),
    ("本田", "日本", "技术驱动型车企"),
    ("日产", "日本", "舒适性著称的日系品牌"),
    ("马自达", "日本", "驾驶乐趣优先的品牌"),
    ("别克", "美国", "美系舒适性代表"),
    ("雪佛兰", "美国", "通用旗下大众化品牌"),
    ("沃尔沃", "瑞典", "安全性能全球领先"),
    ("凯迪拉克", "美国", "美系豪华品牌"),
    ("雷克萨斯", "日本", "丰田旗下豪华品牌"),
]

# ============ 车型数据 ============
# 格式: (品牌名, 车系名, 类别, 车身类型, 年份, [(配置名, 价格, 参数dict), ...], 优点列表, 缺点列表)
CARS = [
    # ======================================================================
    #                          10万以下
    # ======================================================================
    ("比亚迪", "海鸥", "新能源", "小型车", 2024, [
        ("活力版", 6.98, {"engine":"永磁同步电机","horsepower":75,"torque":135,"transmission":"单速","drive_type":"前驱","fuel_type":"纯电","electric_range":305,"length":3780,"width":1715,"height":1540,"wheelbase":2500,"fuel_consumption":0}),
        ("飞翔版", 7.58, {"engine":"永磁同步电机","horsepower":75,"torque":135,"transmission":"单速","drive_type":"前驱","fuel_type":"纯电","electric_range":405,"length":3780,"width":1715,"height":1540,"wheelbase":2500,"fuel_consumption":0}),
    ], ["价格亲民，入门门槛低", "城市代步灵活方便", "刀片电池安全性高"], ["空间偏小，仅适合短途", "高速续航打折明显", "配置较低"]),
    ("五菱", "宏光MINIEV", "新能源", "微型车", 2024, [
        ("轻松款", 3.28, {"engine":"永磁同步电机","horsepower":27,"torque":85,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":120,"length":2920,"width":1493,"height":1621,"wheelbase":1940,"fuel_consumption":0}),
        ("马卡龙版", 4.38, {"engine":"永磁同步电机","horsepower":41,"torque":110,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":170,"length":2920,"width":1493,"height":1621,"wheelbase":1940,"fuel_consumption":0}),
    ], ["极致低价，买菜代步神器", "停车方便，小巧灵活"], ["续航太短，只适合市区", "安全性一般", "没有快充"]),
    ("长安", "Lumin", "新能源", "微型车", 2024, [
        ("155km清甜款", 4.89, {"engine":"永磁同步电机","horsepower":41,"torque":110,"transmission":"单速","drive_type":"前驱","fuel_type":"纯电","electric_range":155,"length":3270,"width":1700,"height":1545,"wheelbase":1980,"fuel_consumption":0}),
        ("301km蜜甜款", 6.19, {"engine":"永磁同步电机","horsepower":61,"torque":125,"transmission":"单速","drive_type":"前驱","fuel_type":"纯电","electric_range":301,"length":3270,"width":1700,"height":1545,"wheelbase":1980,"fuel_consumption":0}),
    ], ["外观可爱，女性用户喜欢", "内饰质感不错", "301km续航够用"], ["后排空间局促", "后备箱很小"]),
    ("五菱", "缤果", "新能源", "小型车", 2024, [
        ("333km灵犀版", 7.38, {"engine":"永磁同步电机","horsepower":68,"torque":150,"transmission":"单速","drive_type":"前驱","fuel_type":"纯电","electric_range":333,"length":3950,"width":1708,"height":1580,"wheelbase":2560,"fuel_consumption":0}),
        ("410km灵犀版", 8.38, {"engine":"永磁同步电机","horsepower":68,"torque":150,"transmission":"单速","drive_type":"前驱","fuel_type":"纯电","electric_range":410,"length":3950,"width":1708,"height":1580,"wheelbase":2560,"fuel_consumption":0}),
    ], ["外观时尚，女性首选", "空间比海鸥大", "410km续航实用"], ["动力偏弱", "后排头部空间一般"]),
    ("哪吒", "AYA", "新能源", "小型SUV", 2024, [
        ("401km版", 7.28, {"engine":"永磁同步电机","horsepower":95,"torque":150,"transmission":"单速","drive_type":"前驱","fuel_type":"纯电","electric_range":401,"length":4070,"width":1690,"height":1540,"wheelbase":2420,"fuel_consumption":0}),
    ], ["SUV造型，通过性好", "续航401km够用", "价格便宜"], ["品牌知名度低", "做工一般", "保值率低"]),
    ("东风", "纳米BOX", "新能源", "小型SUV", 2024, [
        ("331km进阶版", 6.57, {"engine":"永磁同步电机","horsepower":68,"torque":125,"transmission":"单速","drive_type":"前驱","fuel_type":"纯电","electric_range":331,"length":3730,"width":1630,"height":1525,"wheelbase":2360,"fuel_consumption":0}),
    ], ["价格低，入门新能源SUV", "底盘通过性好"], ["续航偏短", "品牌影响力弱"]),

    # ======================================================================
    #                          10-15万
    # ======================================================================
    ("比亚迪", "秦PLUS DM-i", "新能源", "紧凑型轿车", 2024, [
        ("55km领先型", 9.98, {"engine":"1.5L+电机","horsepower":110,"torque":135,"transmission":"E-CVT","drive_type":"前驱","fuel_type":"插混","electric_range":55,"length":4765,"width":1837,"height":1495,"wheelbase":2718,"fuel_consumption":3.8,"zero_to_hundred":7.9}),
        ("120km旗舰型", 13.58, {"engine":"1.5L+电机","horsepower":110,"torque":135,"transmission":"E-CVT","drive_type":"前驱","fuel_type":"插混","electric_range":120,"length":4765,"width":1837,"height":1495,"wheelbase":2718,"fuel_consumption":3.8,"zero_to_hundred":7.3}),
    ], ["油耗极低，亏电仅3.8L", "配置丰富，性价比高", "纯电续航满足日常通勤", "品牌保有量大，保值率高"], ["后排中间地台隆起", "高速风噪较大", "内饰用料一般"]),
    ("比亚迪", "海豚", "新能源", "小型车", 2024, [
        ("时尚版", 10.28, {"engine":"永磁同步电机","horsepower":95,"torque":180,"transmission":"单速","drive_type":"前驱","fuel_type":"纯电","electric_range":401,"length":4150,"width":1770,"height":1570,"wheelbase":2700,"fuel_consumption":0}),
        ("骑士版", 12.28, {"engine":"永磁同步电机","horsepower":177,"torque":290,"transmission":"单速","drive_type":"前驱","fuel_type":"纯电","electric_range":401,"length":4150,"width":1770,"height":1570,"wheelbase":2700,"fuel_consumption":0,"zero_to_hundred":7.0}),
    ], ["空间利用率高，轴距出色", "驾驶质感好", "刀片电池安全"], ["高速续航衰减明显", "后备箱空间一般"]),
    ("比亚迪", "元PLUS", "新能源", "小型SUV", 2024, [
        ("430km豪华型", 12.98, {"engine":"永磁同步电机","horsepower":150,"torque":310,"transmission":"单速","drive_type":"前驱","fuel_type":"纯电","electric_range":430,"length":4455,"width":1875,"height":1615,"wheelbase":2720,"fuel_consumption":0,"zero_to_hundred":7.3}),
        ("510km旗舰型", 15.98, {"engine":"永磁同步电机","horsepower":150,"torque":310,"transmission":"单速","drive_type":"前驱","fuel_type":"纯电","electric_range":510,"length":4455,"width":1875,"height":1615,"wheelbase":2720,"fuel_consumption":0,"zero_to_hundred":7.3}),
    ], ["纯电SUV性价比之王", "外观运动时尚", "空间宽敞"], ["后备箱偏小", "高速风噪明显"]),
    ("长安", "逸动PLUS", "轿车", "紧凑型轿车", 2024, [
        ("1.4T DCT尊贵型", 8.99, {"engine":"1.4T","horsepower":160,"torque":260,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4730,"width":1820,"height":1505,"wheelbase":2700,"fuel_consumption":6.2}),
    ], ["动力充沛，1.4T够用", "底盘调校舒适", "配置丰富"], ["品牌溢价不高", "变速箱低速顿挫"]),
    ("吉利", "帝豪L", "轿车", "紧凑型轿车", 2024, [
        ("1.5T DCT旗舰型", 9.99, {"engine":"1.5T","horsepower":181,"torque":290,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4735,"width":1815,"height":1495,"wheelbase":2700,"fuel_consumption":6.5}),
    ], ["动力同级领先", "空间宽敞", "配置越级"], ["品牌认知度待提升", "后悬挂偏硬"]),
    ("哈弗", "H6", "SUV", "紧凑型SUV", 2024, [
        ("1.5T DCT都市版", 10.89, {"engine":"1.5T","horsepower":150,"torque":230,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4653,"width":1886,"height":1730,"wheelbase":2738,"fuel_consumption":7.0}),
        ("2.0T DCT四驱版", 13.49, {"engine":"2.0T","horsepower":211,"torque":325,"transmission":"7DCT","drive_type":"四驱","fuel_type":"汽油","length":4653,"width":1886,"height":1730,"wheelbase":2738,"fuel_consumption":7.8}),
    ], ["SUV销量冠军，口碑好", "空间宽敞实用", "底盘扎实"], ["油耗偏高", "内饰设计略显老气"]),
    ("长安", "CS55 PLUS", "SUV", "紧凑型SUV", 2024, [
        ("1.5T DCT豪华型", 9.29, {"engine":"1.5T","horsepower":188,"torque":300,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4515,"width":1865,"height":1680,"wheelbase":2656,"fuel_consumption":6.8}),
    ], ["蓝鲸动力强劲", "颜值高", "配置丰富", "性价比突出"], ["后排空间一般", "后备箱偏小"]),
    ("吉利", "博越L", "SUV", "紧凑型SUV", 2024, [
        ("1.5TD DCT豪华型", 11.57, {"engine":"1.5T","horsepower":181,"torque":290,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4670,"width":1900,"height":1706,"wheelbase":2777,"fuel_consumption":7.2}),
        ("2.0TD DCT旗舰型", 14.57, {"engine":"2.0T","horsepower":218,"torque":325,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4670,"width":1900,"height":1706,"wheelbase":2777,"fuel_consumption":7.8}),
    ], ["CMA架构，底盘质感好", "空间宽敞", "智能座舱好用"], ["油耗偏高", "后备箱地台偏高"]),
    ("大众", "朗逸", "轿车", "紧凑型轿车", 2024, [
        ("1.5L 自动风尚版", 11.29, {"engine":"1.5L","horsepower":113,"torque":145,"transmission":"6AT","drive_type":"前驱","fuel_type":"汽油","length":4670,"width":1806,"height":1474,"wheelbase":2688,"fuel_consumption":6.1}),
        ("1.5T DSG豪华版", 14.39, {"engine":"1.5T","horsepower":160,"torque":250,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4670,"width":1806,"height":1474,"wheelbase":2688,"fuel_consumption":6.0}),
    ], ["销量常青树，保值率高", "底盘扎实", "品牌认知度高"], ["内饰设计保守", "低配配置低", "1.5L动力弱"]),
    ("丰田", "卡罗拉", "轿车", "紧凑型轿车", 2024, [
        ("1.5L CVT先锋版", 11.98, {"engine":"1.5L","horsepower":121,"torque":148,"transmission":"CVT","drive_type":"前驱","fuel_type":"汽油","length":4635,"width":1780,"height":1435,"wheelbase":2700,"fuel_consumption":5.6}),
        ("1.8L双擎精英版", 14.38, {"engine":"1.8L+电机","horsepower":122,"torque":142,"transmission":"E-CVT","drive_type":"前驱","fuel_type":"油混","length":4635,"width":1780,"height":1435,"wheelbase":2700,"fuel_consumption":4.1}),
    ], ["全球销量王，可靠性极高", "混动油耗极低", "保值率高"], ["动力一般", "内饰廉价感", "隔音差"]),
    ("日产", "轩逸", "轿车", "紧凑型轿车", 2024, [
        ("1.6L CVT舒享版", 11.90, {"engine":"1.6L","horsepower":135,"torque":168,"transmission":"CVT","drive_type":"前驱","fuel_type":"汽油","length":4649,"width":1815,"height":1450,"wheelbase":2712,"fuel_consumption":6.1}),
        ("e-POWER超智驾Max", 15.59, {"engine":"1.2L+电机","horsepower":136,"torque":300,"transmission":"单速","drive_type":"前驱","fuel_type":"油混","length":4649,"width":1815,"height":1450,"wheelbase":2712,"fuel_consumption":4.1}),
    ], ["沙发厂名不虚传，座椅极舒适", "油耗低", "空间宽敞"], ["动力偏弱", "隔音一般", "操控平庸"]),
    ("零跑", "C11", "新能源", "中型SUV", 2024, [
        ("500km舒享版", 14.98, {"engine":"永磁同步电机","horsepower":272,"torque":360,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":500,"length":4780,"width":1905,"height":1675,"wheelbase":2930,"fuel_consumption":0,"zero_to_hundred":7.5}),
        ("580km四驱性能版", 17.98, {"engine":"双电机","horsepower":544,"torque":720,"transmission":"单速","drive_type":"四驱","fuel_type":"纯电","electric_range":580,"length":4780,"width":1905,"height":1675,"wheelbase":2930,"fuel_consumption":0,"zero_to_hundred":4.5}),
    ], ["配置堆料王，性价比极高", "空间大，轴距长", "全域自研技术"], ["品牌知名度低", "售后网点少", "车机偶有卡顿"]),
    ("哪吒", "S", "新能源", "中型轿车", 2024, [
        ("520km后驱版", 14.98, {"engine":"永磁同步电机","horsepower":231,"torque":310,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":520,"length":4810,"width":1880,"height":1450,"wheelbase":2800,"fuel_consumption":0}),
    ], ["性价比高", "运动外观", "续航实在"], ["品牌口碑一般", "内饰质感一般"]),

    # ======================================================================
    #                          15-20万
    # ======================================================================
    ("比亚迪", "宋PLUS DM-i", "新能源", "紧凑型SUV", 2024, [
        ("110km旗舰Plus", 15.98, {"engine":"1.5L+电机","horsepower":110,"torque":135,"transmission":"E-CVT","drive_type":"前驱","fuel_type":"插混","electric_range":110,"length":4785,"width":1890,"height":1660,"wheelbase":2765,"fuel_consumption":4.4,"zero_to_hundred":7.9}),
    ], ["插混SUV标杆", "油耗极低，纯电通勤", "空间宽敞", "配置丰富"], ["纯电续航打折", "快充速度一般"]),
    ("比亚迪", "汉EV", "新能源", "中大型轿车", 2024, [
        ("610km尊贵型", 20.98, {"engine":"永磁同步电机","horsepower":228,"torque":350,"transmission":"单速","drive_type":"前驱","fuel_type":"纯电","electric_range":610,"length":4995,"width":1910,"height":1495,"wheelbase":2920,"fuel_consumption":0,"zero_to_hundred":7.9}),
    ], ["续航长，610km无焦虑", "底盘调校优秀", "NVH出色", "DiLink系统好用"], ["车重影响能耗", "后排头部空间一般"]),
    ("长安", "CS75 PLUS", "SUV", "紧凑型SUV", 2024, [
        ("1.5T DCT豪华型", 12.49, {"engine":"1.5T","horsepower":188,"torque":300,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4700,"width":1865,"height":1710,"wheelbase":2710,"fuel_consumption":7.1}),
        ("2.0T DCT旗舰型", 15.49, {"engine":"2.0T","horsepower":233,"torque":360,"transmission":"8AT","drive_type":"前驱","fuel_type":"汽油","length":4700,"width":1865,"height":1710,"wheelbase":2710,"fuel_consumption":7.5}),
    ], ["蓝鲸动力强劲", "颜值高，内饰精致", "智能配置丰富"], ["油耗略高", "后排中间地台隆起"]),
    ("吉利", "星越L", "SUV", "紧凑型SUV", 2024, [
        ("2.0T DCT两驱旗舰", 15.52, {"engine":"2.0T","horsepower":238,"torque":350,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4770,"width":1895,"height":1689,"wheelbase":2842,"fuel_consumption":7.6}),
        ("2.0T DCT四驱旗舰", 17.52, {"engine":"2.0T","horsepower":238,"torque":350,"transmission":"7DCT","drive_type":"四驱","fuel_type":"汽油","length":4770,"width":1895,"height":1689,"wheelbase":2842,"fuel_consumption":8.1}),
    ], ["CMA架构，底盘质感好", "2.0T动力充沛", "内饰豪华感强"], ["油耗偏高", "后备箱空间一般"]),
    ("吉利银河", "L7", "新能源", "紧凑型SUV", 2024, [
        ("115km Pro", 13.87, {"engine":"1.5T+电机","horsepower":120,"torque":255,"transmission":"DHT","drive_type":"前驱","fuel_type":"插混","electric_range":115,"length":4700,"width":1905,"height":1685,"wheelbase":2785,"fuel_consumption":5.2,"zero_to_hundred":6.9}),
        ("115km Max", 16.37, {"engine":"1.5T+电机","horsepower":120,"torque":255,"transmission":"DHT","drive_type":"前驱","fuel_type":"插混","electric_range":115,"length":4700,"width":1905,"height":1685,"wheelbase":2785,"fuel_consumption":5.2,"zero_to_hundred":6.9}),
    ], ["雷神混动技术先进", "三挡DHT换挡丝滑", "配置越级", "颜值高"], ["纯电续航一般", "后备箱偏小"]),
    ("领克", "03", "轿车", "紧凑型轿车", 2024, [
        ("1.5TD DCT劲Plus", 15.08, {"engine":"1.5T","horsepower":181,"torque":265,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4657,"width":1840,"height":1460,"wheelbase":2730,"fuel_consumption":6.8}),
        ("2.0TD 自动劲Pro", 17.68, {"engine":"2.0T","horsepower":254,"torque":350,"transmission":"8AT","drive_type":"前驱","fuel_type":"汽油","length":4657,"width":1840,"height":1460,"wheelbase":2730,"fuel_consumption":7.5}),
    ], ["运动轿跑风格", "沃尔沃技术加持", "底盘调校出色", "配置高"], ["后排空间偏小", "油耗偏高"]),
    ("特斯拉", "Model 3", "新能源", "中型轿车", 2024, [
        ("后驱版", 23.19, {"engine":"永磁同步电机","horsepower":299,"torque":340,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":606,"length":4720,"width":1848,"height":1442,"wheelbase":2875,"fuel_consumption":0,"zero_to_hundred":6.1}),
        ("长续航全驱版", 28.59, {"engine":"双电机","horsepower":450,"torque":559,"transmission":"单速","drive_type":"四驱","fuel_type":"纯电","electric_range":713,"length":4720,"width":1848,"height":1442,"wheelbase":2875,"fuel_consumption":0,"zero_to_hundred":4.4}),
    ], ["辅助驾驶领先", "OTA持续升级", "保值率高", "充电网络完善"], ["内饰简陋", "做工一般", "后排空间不足"]),
    ("广汽埃安", "AION S Plus", "新能源", "紧凑型轿车", 2024, [
        ("70km版", 14.98, {"engine":"永磁同步电机","horsepower":204,"torque":225,"transmission":"单速","drive_type":"前驱","fuel_type":"纯电","electric_range":510,"length":4810,"width":1880,"height":1515,"wheelbase":2750,"fuel_consumption":0}),
        ("80km版", 16.98, {"engine":"永磁同步电机","horsepower":204,"torque":225,"transmission":"单速","drive_type":"前驱","fuel_type":"纯电","electric_range":610,"length":4810,"width":1880,"height":1515,"wheelbase":2750,"fuel_consumption":0}),
    ], ["续航扎实，实际达标率高", "空间宽敞", "弹匣电池安全"], ["品牌溢价不高", "智能座舱一般"]),
    ("丰田", "凯美瑞", "轿车", "中型轿车", 2024, [
        ("2.0G 豪华版", 17.98, {"engine":"2.0L","horsepower":178,"torque":210,"transmission":"CVT","drive_type":"前驱","fuel_type":"汽油","length":4885,"width":1840,"height":1455,"wheelbase":2825,"fuel_consumption":6.0}),
        ("2.5HG 混动版", 21.98, {"engine":"2.5L+电机","horsepower":218,"torque":221,"transmission":"E-CVT","drive_type":"前驱","fuel_type":"油混","length":4885,"width":1840,"height":1455,"wheelbase":2825,"fuel_consumption":4.1}),
    ], ["可靠性高，省心", "混动油耗极低", "保值率高", "乘坐舒适"], ["动力一般", "内饰廉价感", "配置低"]),
    ("本田", "雅阁", "轿车", "中型轿车", 2024, [
        ("260TURBO 豪华版", 17.98, {"engine":"1.5T","horsepower":194,"torque":260,"transmission":"CVT","drive_type":"前驱","fuel_type":"汽油","length":4980,"width":1862,"height":1449,"wheelbase":2830,"fuel_consumption":6.5}),
        ("e:PHEV 旗舰版", 22.98, {"engine":"2.0L+电机","horsepower":184,"torque":315,"transmission":"E-CVT","drive_type":"前驱","fuel_type":"插混","electric_range":106,"length":4980,"width":1862,"height":1449,"wheelbase":2830,"fuel_consumption":4.9}),
    ], ["1.5T动力好", "空间大", "操控好", "i-MMD混动优秀"], ["隔音一般", "内饰设计普通"]),
    ("大众", "速腾", "轿车", "紧凑型轿车", 2024, [
        ("1.5T DSG超越版", 15.39, {"engine":"1.5T","horsepower":160,"torque":250,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4791,"width":1801,"height":1465,"wheelbase":2731,"fuel_consumption":6.0}),
    ], ["MQB-Evo平台，行驶质感好", "空间宽敞", "品牌保值"], ["双离合低速顿挫", "内饰老气"]),

    # ======================================================================
    #                          20-30万
    # ======================================================================
    ("比亚迪", "汉DM-i", "新能源", "中大型轿车", 2024, [
        ("121km尊贵型", 21.98, {"engine":"1.5T+电机","horsepower":139,"torque":231,"transmission":"E-CVT","drive_type":"前驱","fuel_type":"插混","electric_range":121,"length":4975,"width":1910,"height":1495,"wheelbase":2920,"fuel_consumption":4.2,"zero_to_hundred":7.9}),
    ], ["插混无续航焦虑", "豪华感强", "底盘舒适"], ["纯电续航一般", "快充不支持"]),
    ("比亚迪", "宋L", "新能源", "中型SUV", 2024, [
        ("602km后驱版", 20.98, {"engine":"永磁同步电机","horsepower":230,"torque":360,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":602,"length":4840,"width":1950,"height":1560,"wheelbase":2930,"fuel_consumption":0,"zero_to_hundred":6.9}),
    ], ["e平台3.0技术", "外观运动", "空间宽敞", "刀片电池安全"], ["纯电续航高速打折", "快充速度一般"]),
    ("小鹏", "P7", "新能源", "中型轿车", 2024, [
        ("610Max", 23.99, {"engine":"永磁同步电机","horsepower":299,"torque":440,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":610,"length":4888,"width":1896,"height":1450,"wheelbase":2998,"fuel_consumption":0,"zero_to_hundred":6.4}),
    ], ["智能座舱体验好", "XNGP辅助驾驶出色", "颜值高"], ["底盘偏硬", "后排空间一般", "售后网点少"]),
    ("小鹏", "G6", "新能源", "中型SUV", 2024, [
        ("580km长续航Pro", 20.99, {"engine":"永磁同步电机","horsepower":296,"torque":440,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":580,"length":4753,"width":1920,"height":1650,"wheelbase":2890,"fuel_consumption":0,"zero_to_hundred":6.7}),
        ("755km超长续航Max", 25.99, {"engine":"永磁同步电机","horsepower":296,"torque":440,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":755,"length":4753,"width":1920,"height":1650,"wheelbase":2890,"fuel_consumption":0,"zero_to_hundred":6.7}),
    ], ["800V超快充", "XNGP辅助驾驶", "空间大", "性价比高"], ["品牌溢价不高", "内饰用料一般"]),
    ("蔚来", "ET5", "新能源", "中型轿车", 2024, [
        ("75kWh标准版", 29.80, {"engine":"双电机","horsepower":490,"torque":605,"transmission":"单速","drive_type":"四驱","fuel_type":"纯电","electric_range":530,"length":4790,"width":1960,"height":1499,"wheelbase":2888,"fuel_consumption":0,"zero_to_hundred":4.0}),
        ("100kWh长续航版", 35.60, {"engine":"双电机","horsepower":490,"torque":605,"transmission":"单速","drive_type":"四驱","fuel_type":"纯电","electric_range":710,"length":4790,"width":1960,"height":1499,"wheelbase":2888,"fuel_consumption":0,"zero_to_hundred":4.0}),
    ], ["换电补能快", "双电机四驱性能强", "NOMI交互体验好", "服务体系完善"], ["价格偏高", "续航一般", "换电站覆盖有限"]),
    ("极氪", "007", "新能源", "中型轿车", 2024, [
        ("688km后驱智驾版", 20.99, {"engine":"永磁同步电机","horsepower":422,"torque":440,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":688,"length":4865,"width":1900,"height":1450,"wheelbase":2928,"fuel_consumption":0,"zero_to_hundred":5.6}),
        ("616km四驱性能版", 25.99, {"engine":"双电机","horsepower":646,"torque":768,"transmission":"单速","drive_type":"四驱","fuel_type":"纯电","electric_range":616,"length":4865,"width":1900,"height":1450,"wheelbase":2928,"fuel_consumption":0,"zero_to_hundred":2.84}),
    ], ["800V超快充，15分钟充80%", "性能强悍", "底盘调校优秀", "外观前卫"], ["品牌较新", "售后网点少"]),
    ("腾势", "N7", "新能源", "中型SUV", 2024, [
        ("702km长续航版", 23.98, {"engine":"永磁同步电机","horsepower":313,"torque":360,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":702,"length":4860,"width":1935,"height":1602,"wheelbase":2940,"fuel_consumption":0,"zero_to_hundred":6.7}),
    ], ["比亚迪技术背书", "底盘调校舒适", "配置豪华"], ["品牌认知度待提升", "价格偏高"]),
    ("问界", "M5", "新能源", "中型SUV", 2024, [
        ("增程标准版", 24.98, {"engine":"1.5T增程器+电机","horsepower":272,"torque":360,"transmission":"单速","drive_type":"后驱","fuel_type":"增程","electric_range":200,"length":4785,"width":1930,"height":1620,"wheelbase":2880,"fuel_consumption":6.5,"zero_to_hundred":7.1}),
        ("纯电四驱性能版", 28.98, {"engine":"双电机","horsepower":496,"torque":675,"transmission":"单速","drive_type":"四驱","fuel_type":"纯电","electric_range":540,"length":4785,"width":1930,"height":1620,"wheelbase":2880,"fuel_consumption":0,"zero_to_hundred":4.4}),
    ], ["鸿蒙座舱体验极佳", "华为智驾技术", "做工精致"], ["价格偏高", "纯电续航一般"]),
    ("理想", "L7", "新能源", "中大型SUV", 2024, [
        ("Air", 31.98, {"engine":"1.5T增程器+双电机","horsepower":449,"torque":620,"transmission":"单速","drive_type":"四驱","fuel_type":"增程","electric_range":175,"length":5050,"width":1995,"height":1750,"wheelbase":3005,"fuel_consumption":6.6,"zero_to_hundred":5.3}),
        ("Max", 37.98, {"engine":"1.5T增程器+双电机","horsepower":449,"torque":620,"transmission":"单速","drive_type":"四驱","fuel_type":"增程","electric_range":175,"length":5050,"width":1995,"height":1750,"wheelbase":3005,"fuel_consumption":6.6,"zero_to_hundred":5.3}),
    ], ["无续航焦虑", "空间巨大", "冰箱彩电大沙发", "家庭用车标杆"], ["纯电续航偏短", "亏电油耗高", "增程器噪音"]),
    ("宝马", "3系", "轿车", "中型轿车", 2024, [
        ("325Li M运动套装", 29.99, {"engine":"2.0T","horsepower":184,"torque":300,"transmission":"8AT","drive_type":"后驱","fuel_type":"汽油","length":4838,"width":1827,"height":1454,"wheelbase":2961,"fuel_consumption":6.5,"zero_to_hundred":7.3}),
        ("330Li M运动曜夜套装", 36.39, {"engine":"2.0T","horsepower":245,"torque":400,"transmission":"8AT","drive_type":"后驱","fuel_type":"汽油","length":4838,"width":1827,"height":1454,"wheelbase":2961,"fuel_consumption":6.9,"zero_to_hundred":5.9}),
    ], ["操控同级标杆", "品牌价值高", "后驱驾驶乐趣"], ["配置偏低需选装", "后排中间地台高", "保养贵"]),
    ("奔驰", "C级", "轿车", "中型轿车", 2024, [
        ("C200L", 32.52, {"engine":"1.5T","horsepower":170,"torque":250,"transmission":"9AT","drive_type":"后驱","fuel_type":"汽油","length":4882,"width":1820,"height":1461,"wheelbase":2954,"fuel_consumption":6.4,"zero_to_hundred":7.7}),
        ("C260L", 35.12, {"engine":"1.5T","horsepower":204,"torque":300,"transmission":"9AT","drive_type":"后驱","fuel_type":"汽油","length":4882,"width":1820,"height":1461,"wheelbase":2954,"fuel_consumption":6.5,"zero_to_hundred":7.1}),
    ], ["内饰豪华感最强", "品牌溢价高", "乘坐舒适"], ["1.5T动力一般", "配置选装多", "后期保养贵"]),
    ("大众", "迈腾", "轿车", "中型轿车", 2024, [
        ("330TSI DSG豪华型", 21.99, {"engine":"2.0T","horsepower":186,"torque":320,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4933,"width":1832,"height":1466,"wheelbase":2871,"fuel_consumption":6.7}),
        ("380TSI DSG旗舰型", 25.39, {"engine":"2.0T","horsepower":220,"torque":350,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4933,"width":1832,"height":1466,"wheelbase":2871,"fuel_consumption":7.1}),
    ], ["商务气息浓厚", "底盘扎实", "空间宽敞"], ["双离合低速顿挫", "内饰设计保守"]),
    ("大众", "途观L", "SUV", "中型SUV", 2024, [
        ("330TSI 自动两驱智享版", 21.58, {"engine":"2.0T","horsepower":186,"torque":320,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4735,"width":1859,"height":1677,"wheelbase":2791,"fuel_consumption":7.0}),
    ], ["大众品质，底盘扎实", "空间宽敞", "保值率高"], ["内饰设计老旧", "双离合顿挫", "配置低"]),
    ("马自达", "CX-5", "SUV", "紧凑型SUV", 2024, [
        ("2.0L 自动两驱智尚型", 17.58, {"engine":"2.0L","horsepower":155,"torque":200,"transmission":"6AT","drive_type":"前驱","fuel_type":"汽油","length":4575,"width":1842,"height":1685,"wheelbase":2700,"fuel_consumption":7.3}),
    ], ["操控同级最佳", "创驰蓝天技术", "外观魂动设计"], ["空间偏小", "配置低", "隔音一般"]),

    # ======================================================================
    #                          30万以上
    # ======================================================================
    ("特斯拉", "Model Y", "新能源", "中型SUV", 2024, [
        ("后驱版", 26.39, {"engine":"永磁同步电机","horsepower":299,"torque":340,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":554,"length":4750,"width":1921,"height":1624,"wheelbase":2890,"fuel_consumption":0,"zero_to_hundred":5.9}),
        ("长续航版", 29.99, {"engine":"双电机","horsepower":450,"torque":559,"transmission":"单速","drive_type":"四驱","fuel_type":"纯电","electric_range":688,"length":4750,"width":1921,"height":1624,"wheelbase":2890,"fuel_consumption":0,"zero_to_hundred":5.0}),
    ], ["SUV销量冠军", "辅助驾驶好用", "保值率高", "空间实用"], ["做工粗糙", "悬挂偏硬", "隔音一般"]),
    ("蔚来", "ES6", "新能源", "中型SUV", 2024, [
        ("75kWh版", 33.80, {"engine":"双电机","horsepower":490,"torque":605,"transmission":"单速","drive_type":"四驱","fuel_type":"纯电","electric_range":490,"length":4854,"width":1995,"height":1703,"wheelbase":2915,"fuel_consumption":0,"zero_to_hundred":4.5}),
        ("100kWh版", 39.60, {"engine":"双电机","horsepower":490,"torque":605,"transmission":"单速","drive_type":"四驱","fuel_type":"纯电","electric_range":625,"length":4854,"width":1995,"height":1703,"wheelbase":2915,"fuel_consumption":0,"zero_to_hundred":4.5}),
    ], ["换电方便", "空间大", "NOMI智能", "服务体系好"], ["续航一般", "价格高", "车身较重"]),
    ("蔚来", "ET7", "新能源", "中大型轿车", 2024, [
        ("75kWh版", 42.80, {"engine":"双电机","horsepower":653,"torque":850,"transmission":"单速","drive_type":"四驱","fuel_type":"纯电","electric_range":530,"length":5101,"width":1987,"height":1509,"wheelbase":3060,"fuel_consumption":0,"zero_to_hundred":3.8}),
    ], ["行政级轿车", "性能强悍", "换电方便", "智能座舱顶级"], ["价格高", "续航一般", "车身重"]),
    ("理想", "L8", "新能源", "中大型SUV", 2024, [
        ("Pro", 33.98, {"engine":"1.5T增程器+双电机","horsepower":449,"torque":620,"transmission":"单速","drive_type":"四驱","fuel_type":"增程","electric_range":175,"length":5080,"width":1995,"height":1800,"wheelbase":3005,"fuel_consumption":6.7,"zero_to_hundred":5.5}),
    ], ["六座布局家庭首选", "空间巨大", "无续航焦虑", "配置豪华"], ["亏电油耗高", "操控一般", "增程器噪音"]),
    ("理想", "L9", "新能源", "全尺寸SUV", 2024, [
        ("Max", 45.98, {"engine":"1.5T增程器+双电机","horsepower":449,"torque":620,"transmission":"单速","drive_type":"四驱","fuel_type":"增程","electric_range":215,"length":5218,"width":1998,"height":1800,"wheelbase":3105,"fuel_consumption":7.0,"zero_to_hundred":5.3}),
    ], ["全家出行神器", "空间巨大", "娱乐配置拉满", "无续航焦虑"], ["价格高", "亏电油耗高", "操控一般"]),
    ("极氪", "001", "新能源", "中大型轿车", 2024, [
        ("656km后驱版", 30.00, {"engine":"永磁同步电机","horsepower":272,"torque":343,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":656,"length":4970,"width":1999,"height":1560,"wheelbase":3005,"fuel_consumption":0,"zero_to_hundred":6.9}),
        ("546km四驱性能版", 36.00, {"engine":"双电机","horsepower":544,"torque":686,"transmission":"单速","drive_type":"四驱","fuel_type":"纯电","electric_range":546,"length":4970,"width":1999,"height":1560,"wheelbase":3005,"fuel_consumption":0,"zero_to_hundred":3.8}),
    ], ["猎装轿跑造型独特", "底盘调校优秀", "性能强悍"], ["品牌较新", "售后网点少"]),
    ("宝马", "X3", "SUV", "中型SUV", 2024, [
        ("xDrive30Li", 39.98, {"engine":"2.0T","horsepower":245,"torque":350,"transmission":"8AT","drive_type":"四驱","fuel_type":"汽油","length":4755,"width":1920,"height":1660,"wheelbase":2865,"fuel_consumption":7.6,"zero_to_hundred":6.4}),
    ], ["操控出色", "四驱系统好", "品牌价值"], ["价格偏高", "后排空间一般", "配置需选装"]),
    ("宝马", "5系", "轿车", "中大型轿车", 2024, [
        ("530Li xDrive M运动套装", 47.99, {"engine":"2.0T","horsepower":258,"torque":400,"transmission":"8AT","drive_type":"四驱","fuel_type":"汽油","length":5106,"width":1868,"height":1500,"wheelbase":3105,"fuel_consumption":7.5,"zero_to_hundred":6.2}),
    ], ["行政级标杆", "操控与舒适兼顾", "品牌价值高"], ["价格高", "后排中间地台高", "选装贵"]),
    ("奔驰", "E级", "轿车", "中大型轿车", 2024, [
        ("E300L 豪华型", 46.80, {"engine":"2.0T","horsepower":258,"torque":400,"transmission":"9AT","drive_type":"后驱","fuel_type":"汽油","length":5078,"width":1860,"height":1480,"wheelbase":3079,"fuel_consumption":7.3,"zero_to_hundred":6.5}),
    ], ["豪华感最强", "后排舒适", "品牌溢价高"], ["价格高", "选装项目多", "后期保养贵"]),
    ("奥迪", "A4L", "轿车", "中型轿车", 2024, [
        ("40TFSI 豪华型", 34.38, {"engine":"2.0T","horsepower":190,"torque":320,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4858,"width":1847,"height":1439,"wheelbase":2908,"fuel_consumption":6.5,"zero_to_hundred":7.3}),
        ("45TFSI quattro 臻选型", 40.58, {"engine":"2.0T","horsepower":252,"torque":370,"transmission":"7DCT","drive_type":"四驱","fuel_type":"汽油","length":4858,"width":1847,"height":1439,"wheelbase":2908,"fuel_consumption":7.4,"zero_to_hundred":5.9}),
    ], ["quattro四驱经典", "科技感强", "底盘扎实"], ["前驱为主", "内饰设计保守", "变速箱低速顿挫"]),
    ("奥迪", "Q5L", "SUV", "中型SUV", 2024, [
        ("40TFSI 豪华致雅型", 41.58, {"engine":"2.0T","horsepower":190,"torque":320,"transmission":"7DCT","drive_type":"四驱","fuel_type":"汽油","length":4770,"width":1893,"height":1667,"wheelbase":2907,"fuel_consumption":7.5,"zero_to_hundred":8.4}),
    ], ["quattro四驱可靠", "空间宽敞", "品牌保值"], ["配置低", "后排中间地台高", "价格偏高"]),
    ("沃尔沃", "S60", "轿车", "中型轿车", 2024, [
        ("B3 智行豪华版", 30.29, {"engine":"2.0T","horsepower":163,"torque":265,"transmission":"8AT","drive_type":"前驱","fuel_type":"汽油","length":4778,"width":1850,"height":1437,"wheelbase":2872,"fuel_consumption":6.7}),
    ], ["安全性全球领先", "内饰环保无异味", "北欧简约设计"], ["动力一般", "后排空间偏小", "保值率低"]),
    ("凯迪拉克", "CT5", "轿车", "中型轿车", 2024, [
        ("28T 豪华型", 27.97, {"engine":"2.0T","horsepower":237,"torque":350,"transmission":"10AT","drive_type":"后驱","fuel_type":"汽油","length":4924,"width":1883,"height":1445,"wheelbase":2947,"fuel_consumption":7.2,"zero_to_hundred":7.3}),
    ], ["后驱操控出色", "动力强劲", "性价比高", "外观运动"], ["油耗偏高", "后排空间一般", "保值率低"]),
    ("雷克萨斯", "ES", "轿车", "中大型轿车", 2024, [
        ("ES200 卓越版", 29.69, {"engine":"2.0L","horsepower":173,"torque":208,"transmission":"CVT","drive_type":"前驱","fuel_type":"汽油","length":4975,"width":1866,"height":1447,"wheelbase":2870,"fuel_consumption":6.3}),
        ("ES300h 臻享版", 37.89, {"engine":"2.5L+电机","horsepower":178,"torque":202,"transmission":"E-CVT","drive_type":"前驱","fuel_type":"油混","length":4975,"width":1866,"height":1447,"wheelbase":2870,"fuel_consumption":4.8}),
    ], ["质量可靠性极高", "免费保养政策", "混动油耗低", "静谧性好"], ["动力弱", "配置低", "驾驶感平庸"]),
    ("别克", "君越", "轿车", "中型轿车", 2024, [
        ("28T 豪华型", 21.98, {"engine":"2.0T","horsepower":237,"torque":350,"transmission":"9AT","drive_type":"前驱","fuel_type":"汽油","length":5026,"width":1866,"height":1459,"wheelbase":2905,"fuel_consumption":7.2}),
    ], ["美式大沙发，乘坐舒适", "动力充沛", "隔音出色", "配置丰富"], ["油耗偏高", "保值率低", "品牌影响力下降"]),

    # ======================================================================
    #                     新增车型 (扩展数据)
    # ======================================================================

    # --- 比亚迪 新增 ---
    ("比亚迪", "海豹", "新能源", "中型轿车", 2024, [
        ("550km标准续航版", 17.98, {"engine":"永磁同步电机","horsepower":204,"torque":310,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":550,"length":4800,"width":1875,"height":1460,"wheelbase":2920,"fuel_consumption":0,"zero_to_hundred":7.5}),
        ("700km长续航版", 22.98, {"engine":"永磁同步电机","horsepower":313,"torque":360,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":700,"length":4800,"width":1875,"height":1460,"wheelbase":2920,"fuel_consumption":0,"zero_to_hundred":5.9}),
    ], ["操控出色，后驱驾驶乐趣", "CTB电池底盘一体化技术", "外观运动时尚", "续航扎实"], ["后排头部空间一般", "后备箱开口偏小", "悬挂偏硬"]),
    ("比亚迪", "宋Pro DM-i", "新能源", "紧凑型SUV", 2024, [
        ("71km豪华型", 12.98, {"engine":"1.5L+电机","horsepower":110,"torque":135,"transmission":"E-CVT","drive_type":"前驱","fuel_type":"插混","electric_range":71,"length":4738,"width":1860,"height":1710,"wheelbase":2712,"fuel_consumption":4.4}),
        ("110km旗舰型", 15.98, {"engine":"1.5L+电机","horsepower":110,"torque":135,"transmission":"E-CVT","drive_type":"前驱","fuel_type":"插混","electric_range":110,"length":4738,"width":1860,"height":1710,"wheelbase":2712,"fuel_consumption":4.4}),
    ], ["油耗极低，亏电仅4.4L", "空间宽敞实用", "配置丰富", "品牌保有量大"], ["纯电续航偏短", "内饰设计一般", "快充速度慢"]),
    ("比亚迪", "秦L DM-i", "新能源", "中型轿车", 2025, [
        ("80km领先型", 9.98, {"engine":"1.5L+电机","horsepower":101,"torque":125,"transmission":"E-CVT","drive_type":"前驱","fuel_type":"插混","electric_range":80,"length":4830,"width":1900,"height":1495,"wheelbase":2790,"fuel_consumption":2.9,"zero_to_hundred":7.9}),
        ("120km旗舰型", 13.98, {"engine":"1.5L+电机","horsepower":101,"torque":125,"transmission":"E-CVT","drive_type":"前驱","fuel_type":"插混","electric_range":120,"length":4830,"width":1900,"height":1495,"wheelbase":2790,"fuel_consumption":2.9,"zero_to_hundred":7.3}),
    ], ["第五代DM技术，亏电油耗仅2.9L", "中型车的尺寸紧凑车的价格", "满油满电续航超2000km", "配置越级"], ["纯电续航偏短", "后悬挂为扭力梁", "品牌溢价不高"]),
    ("比亚迪", "汉L DM-i", "新能源", "中大型轿车", 2025, [
        ("120km尊贵型", 20.98, {"engine":"1.5T+电机","horsepower":156,"torque":225,"transmission":"E-CVT","drive_type":"前驱","fuel_type":"插混","electric_range":120,"length":4975,"width":1910,"height":1495,"wheelbase":2920,"fuel_consumption":3.8,"zero_to_hundred":6.9}),
    ], ["第五代DM技术加持", "行政级空间", "底盘调校舒适", "配置豪华"], ["价格偏高", "纯电续航一般"]),
    ("比亚迪", "唐DM-i", "新能源", "中型SUV", 2024, [
        ("112km尊贵型", 20.98, {"engine":"1.5T+电机","horsepower":139,"torque":231,"transmission":"E-CVT","drive_type":"前驱","fuel_type":"插混","electric_range":112,"length":4900,"width":1950,"height":1725,"wheelbase":2820,"fuel_consumption":5.3}),
        ("200km四驱旗舰型", 24.98, {"engine":"1.5T+双电机","horsepower":272,"torque":400,"transmission":"E-CVT","drive_type":"四驱","fuel_type":"插混","electric_range":200,"length":4900,"width":1950,"height":1725,"wheelbase":2820,"fuel_consumption":5.9}),
    ], ["七座大空间SUV", "DM-i省油", "配置丰富", "刀片电池安全"], ["第三排空间局促", "亏电油耗偏高", "车身重影响操控"]),

    # --- 吉利 新增 ---
    ("吉利", "博越COOL", "SUV", "紧凑型SUV", 2024, [
        ("1.5TD DCT智享型", 10.28, {"engine":"1.5T","horsepower":181,"torque":290,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4544,"width":1855,"height":1700,"wheelbase":2670,"fuel_consumption":6.7}),
    ], ["动力同级领先", "颜值高", "配置丰富", "性价比突出"], ["后排空间一般", "后备箱偏小"]),
    ("吉利", "星瑞", "轿车", "紧凑型轿车", 2024, [
        ("2.0TD 精英型", 11.37, {"engine":"2.0T","horsepower":190,"torque":300,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4785,"width":1869,"height":1469,"wheelbase":2800,"fuel_consumption":6.7}),
        ("2.0TD 旗舰型", 14.97, {"engine":"2.0T","horsepower":190,"torque":300,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4785,"width":1869,"height":1469,"wheelbase":2800,"fuel_consumption":6.7}),
    ], ["2.0T动力同级独有", "CMA架构底盘质感好", "空间宽敞", "配置越级"], ["双离合低速偶有顿挫", "油耗偏高"]),
    ("吉利", "缤越", "SUV", "小型SUV", 2024, [
        ("1.5TD DCT荣耀版", 8.98, {"engine":"1.5T","horsepower":177,"torque":255,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4330,"width":1800,"height":1609,"wheelbase":2600,"fuel_consumption":6.1}),
    ], ["小型SUV动力最强", "外观运动", "操控灵活", "性价比高"], ["空间偏小", "后备箱小", "隔音一般"]),

    # --- 长安 新增 ---
    ("长安", "UNI-V", "轿车", "紧凑型轿车", 2024, [
        ("1.5T DCT尊贵型", 10.89, {"engine":"1.5T","horsepower":188,"torque":300,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4680,"width":1838,"height":1430,"wheelbase":2750,"fuel_consumption":6.2}),
        ("1.5T DCT旗舰型", 13.49, {"engine":"1.5T","horsepower":188,"torque":300,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4680,"width":1838,"height":1430,"wheelbase":2750,"fuel_consumption":6.2}),
    ], ["轿跑造型运动感强", "蓝鲸动力强劲", "配置丰富", "性价比高"], ["后排空间一般", "悬挂偏硬", "品牌溢价不高"]),

    # --- 深蓝 (新品牌) ---
    ("深蓝", "SL03", "新能源", "中型轿车", 2024, [
        ("515km纯电版", 14.59, {"engine":"永磁同步电机","horsepower":218,"torque":320,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":515,"length":4820,"width":1890,"height":1480,"wheelbase":2900,"fuel_consumption":0}),
        ("1200km增程版", 14.59, {"engine":"1.5L增程器+电机","horsepower":218,"torque":320,"transmission":"单速","drive_type":"后驱","fuel_type":"增程","electric_range":200,"length":4820,"width":1890,"height":1480,"wheelbase":2900,"fuel_consumption":4.5}),
    ], ["增程/纯电双动力可选", "后驱操控好", "空间大", "性价比极高"], ["品牌知名度低", "售后网点少", "内饰用料一般"]),
    ("深蓝", "S7", "新能源", "中型SUV", 2024, [
        ("520km纯电版", 14.99, {"engine":"永磁同步电机","horsepower":238,"torque":320,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":520,"length":4750,"width":1930,"height":1625,"wheelbase":2930,"fuel_consumption":0}),
        ("1120km增程版", 14.99, {"engine":"1.5L增程器+电机","horsepower":238,"torque":320,"transmission":"单速","drive_type":"后驱","fuel_type":"增程","electric_range":200,"length":4750,"width":1930,"height":1625,"wheelbase":2930,"fuel_consumption":5.0}),
    ], ["增程/纯电双动力", "空间宽敞", "配置丰富", "性价比高"], ["品牌认知度低", "底盘调校一般", "车机偶有卡顿"]),

    # --- 理想 新增 ---
    ("理想", "L6", "新能源", "中型SUV", 2025, [
        ("Pro", 24.98, {"engine":"1.5T增程器+双电机","horsepower":449,"torque":620,"transmission":"单速","drive_type":"四驱","fuel_type":"增程","electric_range":175,"length":4925,"width":1960,"height":1735,"wheelbase":2920,"fuel_consumption":6.1,"zero_to_hundred":5.4}),
        ("Max", 27.98, {"engine":"1.5T增程器+双电机","horsepower":449,"torque":620,"transmission":"单速","drive_type":"四驱","fuel_type":"增程","electric_range":175,"length":4925,"width":1960,"height":1735,"wheelbase":2920,"fuel_consumption":6.1,"zero_to_hundred":5.4}),
    ], ["理想最便宜的SUV", "冰箱彩电大沙发", "无续航焦虑", "智能座舱出色"], ["亏电油耗偏高", "纯电续航短", "增程器噪音"]),

    # --- 小鹏 新增 ---
    ("小鹏", "P7+", "新能源", "中型轿车", 2025, [
        ("602km长续航版", 18.68, {"engine":"永磁同步电机","horsepower":245,"torque":340,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":602,"length":4900,"width":1920,"height":1465,"wheelbase":2925,"fuel_consumption":0}),
        ("710km超长续航版", 21.88, {"engine":"永磁同步电机","horsepower":245,"torque":340,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":710,"length":4900,"width":1920,"height":1465,"wheelbase":2925,"fuel_consumption":0}),
    ], ["XNGP辅助驾驶全系标配", "空间比P7大", "800V快充", "性价比高"], ["品牌溢价不高", "内饰用料一般"]),
    ("小鹏", "G9", "新能源", "中大型SUV", 2024, [
        ("570km后驱版", 26.39, {"engine":"永磁同步电机","horsepower":313,"torque":430,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":570,"length":4891,"width":1937,"height":1680,"wheelbase":2998,"fuel_consumption":0}),
        ("702km四驱版", 35.99, {"engine":"双电机","horsepower":551,"torque":717,"transmission":"单速","drive_type":"四驱","fuel_type":"纯电","electric_range":650,"length":4891,"width":1937,"height":1680,"wheelbase":2998,"fuel_consumption":0,"zero_to_hundred":3.9}),
    ], ["800V超快充5分钟200km", "XNGP辅助驾驶", "空间大", "空气悬架舒适"], ["价格偏高", "品牌溢价不高", "第三排应急用"]),

    # --- 蔚来 新增 ---
    ("蔚来", "ES8", "新能源", "中大型SUV", 2024, [
        ("75kWh版", 47.80, {"engine":"双电机","horsepower":490,"torque":605,"transmission":"单速","drive_type":"四驱","fuel_type":"纯电","electric_range":465,"length":5099,"width":1989,"height":1750,"wheelbase":3070,"fuel_consumption":0,"zero_to_hundred":4.9}),
        ("100kWh版", 53.60, {"engine":"双电机","horsepower":490,"torque":605,"transmission":"单速","drive_type":"四驱","fuel_type":"纯电","electric_range":605,"length":5099,"width":1989,"height":1750,"wheelbase":3070,"fuel_consumption":0,"zero_to_hundred":4.9}),
    ], ["六/七座旗舰SUV", "换电方便", "NOMI智能", "空气悬架舒适"], ["价格高", "续航一般", "车身重"]),

    # --- 零跑 新增 ---
    ("零跑", "C01", "新能源", "中大型轿车", 2024, [
        ("500km标准续航版", 14.98, {"engine":"永磁同步电机","horsepower":272,"torque":360,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":500,"length":5050,"width":1902,"height":1509,"wheelbase":2930,"fuel_consumption":0}),
    ], ["中大型轿车价格仅15万", "空间巨大", "全域自研技术", "配置丰富"], ["品牌知名度低", "售后网点少", "车机偶有卡顿"]),
    ("零跑", "C10", "新能源", "中型SUV", 2024, [
        ("420km标准版", 12.88, {"engine":"永磁同步电机","horsepower":231,"torque":320,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":420,"length":4739,"width":1900,"height":1680,"wheelbase":2825,"fuel_consumption":0}),
        ("530km长续航版", 14.58, {"engine":"永磁同步电机","horsepower":231,"torque":320,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":530,"length":4739,"width":1900,"height":1680,"wheelbase":2825,"fuel_consumption":0}),
    ], ["价格极具竞争力", "空间宽敞", "底盘调校不错", "配置丰富"], ["品牌知名度低", "续航一般", "内饰用料一般"]),

    # --- 哪吒 新增 ---
    ("哪吒", "L", "新能源", "中型SUV", 2024, [
        ("310km增程版", 12.99, {"engine":"1.5L增程器+电机","horsepower":231,"torque":310,"transmission":"单速","drive_type":"后驱","fuel_type":"增程","electric_range":310,"length":4750,"width":1900,"height":1690,"wheelbase":2800,"fuel_consumption":5.5}),
        ("510km纯电版", 14.99, {"engine":"永磁同步电机","horsepower":231,"torque":310,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":510,"length":4750,"width":1900,"height":1690,"wheelbase":2800,"fuel_consumption":0}),
    ], ["增程/纯电双动力", "空间宽敞", "配置丰富", "性价比高"], ["品牌口碑一般", "底盘调校一般", "内饰质感一般"]),

    # --- 吉利银河 新增 ---
    ("吉利银河", "L6", "新能源", "紧凑型轿车", 2024, [
        ("115km Pro", 11.58, {"engine":"1.5T+电机","horsepower":120,"torque":255,"transmission":"DHT","drive_type":"前驱","fuel_type":"插混","electric_range":115,"length":4782,"width":1875,"height":1489,"wheelbase":2752,"fuel_consumption":4.6}),
        ("115km Max", 14.98, {"engine":"1.5T+电机","horsepower":120,"torque":255,"transmission":"DHT","drive_type":"前驱","fuel_type":"插混","electric_range":115,"length":4782,"width":1875,"height":1489,"wheelbase":2752,"fuel_consumption":4.6}),
    ], ["雷神混动省油", "三挡DHT换挡丝滑", "配置越级", "颜值高"], ["纯电续航一般", "后备箱偏小", "品牌认知度待提升"]),

    # --- 极氪 新增 ---
    ("极氪", "009", "新能源", "中大型MPV", 2024, [
        ("702km六座行政版", 49.90, {"engine":"双电机","horsepower":544,"torque":686,"transmission":"单速","drive_type":"四驱","fuel_type":"纯电","electric_range":702,"length":5209,"width":2024,"height":1856,"wheelbase":3205,"fuel_consumption":0,"zero_to_hundred":4.5}),
    ], ["纯电MPV标杆", "空间巨大", "豪华感强", "性能出色"], ["价格高", "充电不如加油方便", "车身大停车难"]),

    # --- 领克 新增 ---
    ("领克", "08", "新能源", "中型SUV", 2024, [
        ("120km Pro", 22.98, {"engine":"1.5T+电机","horsepower":120,"torque":255,"transmission":"DHT","drive_type":"前驱","fuel_type":"插混","electric_range":120,"length":4820,"width":1915,"height":1710,"wheelbase":2848,"fuel_consumption":5.5}),
        ("245km Halo", 27.98, {"engine":"1.5T+电机","horsepower":120,"torque":255,"transmission":"DHT","drive_type":"前驱","fuel_type":"插混","electric_range":245,"length":4820,"width":1915,"height":1710,"wheelbase":2848,"fuel_consumption":5.5}),
    ], ["CMA Evo架构", "插混续航长", "配置豪华", "底盘质感好"], ["价格偏高", "纯电续航一般", "后备箱偏小"]),

    # --- 问界 新增 ---
    ("问界", "M7", "新能源", "中大型SUV", 2024, [
        ("Plus 5座后驱版", 24.98, {"engine":"1.5T增程器+电机","horsepower":272,"torque":360,"transmission":"单速","drive_type":"后驱","fuel_type":"增程","electric_range":240,"length":5020,"width":1945,"height":1760,"wheelbase":2820,"fuel_consumption":6.8}),
        ("Max 6座四驱智驾版", 32.98, {"engine":"1.5T增程器+双电机","horsepower":449,"torque":660,"transmission":"单速","drive_type":"四驱","fuel_type":"增程","electric_range":200,"length":5020,"width":1945,"height":1760,"wheelbase":2820,"fuel_consumption":7.2}),
    ], ["鸿蒙座舱体验极佳", "华为智驾ADS 2.0", "空间巨大", "无续航焦虑"], ["价格偏高", "亏电油耗高", "纯电续航短"]),

    # --- 广汽埃安 新增 ---
    ("广汽埃安", "AION Y", "新能源", "紧凑型SUV", 2024, [
        ("510km版", 11.98, {"engine":"永磁同步电机","horsepower":204,"torque":225,"transmission":"单速","drive_type":"前驱","fuel_type":"纯电","electric_range":510,"length":4535,"width":1870,"height":1650,"wheelbase":2750,"fuel_consumption":0}),
    ], ["空间同级最大", "续航扎实", "弹匣电池安全", "性价比高"], ["品牌溢价不高", "底盘调校一般", "高速风噪大"]),

    # --- 腾势 新增 ---
    ("腾势", "D9", "新能源", "中大型MPV", 2024, [
        ("DM-i 98km尊享型", 34.98, {"engine":"1.5T+电机","horsepower":139,"torque":231,"transmission":"E-CVT","drive_type":"前驱","fuel_type":"插混","electric_range":98,"length":5250,"width":1960,"height":1920,"wheelbase":3110,"fuel_consumption":5.9}),
        ("EV 620km旗舰型", 46.98, {"engine":"永磁同步电机","horsepower":313,"torque":360,"transmission":"单速","drive_type":"前驱","fuel_type":"纯电","electric_range":620,"length":5250,"width":1960,"height":1920,"wheelbase":3110,"fuel_consumption":0}),
    ], ["新能源MPV标杆", "二排航空座椅舒适", "配置豪华", "DM-i无续航焦虑"], ["价格偏高", "第三排空间一般", "车身大不好停车"]),

    # --- 阿维塔 (新品牌) ---
    ("阿维塔", "11", "新能源", "中大型SUV", 2024, [
        ("长续航单电机版", 31.99, {"engine":"永磁同步电机","horsepower":313,"torque":370,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":680,"length":4880,"width":1970,"height":1601,"wheelbase":2975,"fuel_consumption":0}),
        ("双电机四驱版", 39.99, {"engine":"双电机","horsepower":578,"torque":650,"transmission":"单速","drive_type":"四驱","fuel_type":"纯电","electric_range":600,"length":4880,"width":1970,"height":1601,"wheelbase":2975,"fuel_consumption":0,"zero_to_hundred":3.9}),
    ], ["华为HI全栈智能", "外观设计前卫", "性能强悍", "底盘调校优秀"], ["价格偏高", "品牌知名度待提升", "售后网点少"]),

    # --- 岚图 (新品牌) ---
    ("岚图", "FREE", "新能源", "中大型SUV", 2024, [
        ("增程版", 26.99, {"engine":"1.5T增程器+双电机","horsepower":490,"torque":620,"transmission":"单速","drive_type":"四驱","fuel_type":"增程","electric_range":210,"length":4905,"width":1950,"height":1690,"wheelbase":2955,"fuel_consumption":6.7}),
        ("纯电版", 33.99, {"engine":"双电机","horsepower":490,"torque":620,"transmission":"单速","drive_type":"四驱","fuel_type":"纯电","electric_range":631,"length":4905,"width":1950,"height":1690,"wheelbase":2955,"fuel_consumption":0}),
    ], ["东风高端品牌", "增程/纯电双动力", "空间大", "配置豪华"], ["品牌知名度低", "售后网点少", "车机系统一般"]),

    # --- 红旗 新增 ---
    ("红旗", "H5", "轿车", "中型轿车", 2024, [
        ("1.5T DCT旗韵版", 16.98, {"engine":"1.5T","horsepower":169,"torque":258,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4945,"width":1845,"height":1470,"wheelbase":2875,"fuel_consumption":6.4}),
        ("2.0T 自动智联旗享版", 19.98, {"engine":"2.0T","horsepower":224,"torque":340,"transmission":"8AT","drive_type":"前驱","fuel_type":"汽油","length":4945,"width":1845,"height":1470,"wheelbase":2875,"fuel_consumption":7.1}),
    ], ["国产豪华品牌", "外观大气", "空间宽敞", "配置丰富"], ["品牌溢价一般", "底盘调校偏软", "油耗偏高"]),
    ("红旗", "HS5", "SUV", "中型SUV", 2024, [
        ("2.0T 自动旗享版", 19.98, {"engine":"2.0T","horsepower":224,"torque":340,"transmission":"8AT","drive_type":"前驱","fuel_type":"汽油","length":4760,"width":1907,"height":1700,"wheelbase":2870,"fuel_consumption":7.7}),
        ("2.0T 自动四驱旗领版", 24.98, {"engine":"2.0T","horsepower":224,"torque":340,"transmission":"8AT","drive_type":"四驱","fuel_type":"汽油","length":4760,"width":1907,"height":1700,"wheelbase":2870,"fuel_consumption":8.3}),
    ], ["国产豪华SUV", "外观大气", "空间宽敞", "2.0T动力充沛"], ["油耗偏高", "保值率一般", "底盘调校偏软"]),

    # --- 雪佛兰 新增 ---
    ("雪佛兰", "科鲁泽", "轿车", "紧凑型轿车", 2024, [
        ("1.5L CVT畅快版", 9.49, {"engine":"1.5L","horsepower":113,"torque":141,"transmission":"CVT","drive_type":"前驱","fuel_type":"汽油","length":4656,"width":1798,"height":1465,"wheelbase":2640,"fuel_consumption":5.9}),
    ], ["价格亲民", "油耗低", "空间够用", "合资品质"], ["动力偏弱", "配置低", "内饰廉价感"]),

    # --- 合资品牌 新增 ---
    ("大众", "ID.4", "新能源", "紧凑型SUV", 2024, [
        ("Pure 纯净版", 20.99, {"engine":"永磁同步电机","horsepower":170,"torque":310,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":425,"length":4612,"width":1852,"height":1640,"wheelbase":2765,"fuel_consumption":0}),
        ("Pro 极智长续航版", 24.99, {"engine":"永磁同步电机","horsepower":204,"torque":310,"transmission":"单速","drive_type":"后驱","fuel_type":"纯电","electric_range":607,"length":4612,"width":1852,"height":1640,"wheelbase":2765,"fuel_consumption":0}),
    ], ["大众品质，做工扎实", "底盘调校舒适", "品牌保值"], ["车机系统不好用", "续航一般", "配置偏低"]),
    ("大众", "帕萨特", "轿车", "中型轿车", 2024, [
        ("330TSI 精英版", 19.99, {"engine":"2.0T","horsepower":186,"torque":320,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4948,"width":1836,"height":1469,"wheelbase":2871,"fuel_consumption":6.3}),
        ("380TSI 旗舰版", 25.29, {"engine":"2.0T","horsepower":220,"torque":350,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":4948,"width":1836,"height":1469,"wheelbase":2871,"fuel_consumption":7.0}),
    ], ["商务气息浓厚", "底盘扎实", "空间宽敞", "品牌认知度高"], ["双离合低速顿挫", "内饰设计保守", "配置低"]),
    ("丰田", "RAV4", "SUV", "紧凑型SUV", 2024, [
        ("2.0L CVT两驱都市版", 17.98, {"engine":"2.0L","horsepower":171,"torque":209,"transmission":"CVT","drive_type":"前驱","fuel_type":"汽油","length":4600,"width":1855,"height":1680,"wheelbase":2690,"fuel_consumption":6.4}),
        ("2.5L双擎四驱旗舰版", 25.98, {"engine":"2.5L+电机","horsepower":222,"torque":323,"transmission":"E-CVT","drive_type":"四驱","fuel_type":"油混","length":4600,"width":1855,"height":1680,"wheelbase":2690,"fuel_consumption":5.0}),
    ], ["可靠性极高", "四驱系统好", "保值率高", "混动油耗低"], ["动力一般", "内饰廉价", "配置低"]),
    ("丰田", "汉兰达", "SUV", "中型SUV", 2024, [
        ("2.5L双擎两驱精英版", 27.98, {"engine":"2.5L+电机","horsepower":192,"torque":238,"transmission":"E-CVT","drive_type":"前驱","fuel_type":"油混","length":4965,"width":1930,"height":1750,"wheelbase":2850,"fuel_consumption":5.3}),
    ], ["七座SUV标杆", "混动省油", "可靠性高", "保值率极高"], ["配置低", "内饰廉价", "动力一般", "价格偏高"]),
    ("本田", "CR-V", "SUV", "紧凑型SUV", 2024, [
        ("240TURBO CVT舒适版", 18.59, {"engine":"1.5T","horsepower":193,"torque":243,"transmission":"CVT","drive_type":"前驱","fuel_type":"汽油","length":4703,"width":1866,"height":1680,"wheelbase":2701,"fuel_consumption":6.3}),
        ("e:HEV 两驱智耀版", 22.19, {"engine":"2.0L+电机","horsepower":210,"torque":335,"transmission":"E-CVT","drive_type":"前驱","fuel_type":"油混","length":4703,"width":1866,"height":1680,"wheelbase":2701,"fuel_consumption":4.9}),
    ], ["空间魔术师", "混动油耗低", "可靠性高", "保值率高"], ["1.5T动力一般", "隔音差", "配置低"]),
    ("本田", "思域", "轿车", "紧凑型轿车", 2024, [
        ("240TURBO CVT劲动版", 14.99, {"engine":"1.5T","horsepower":182,"torque":240,"transmission":"CVT","drive_type":"前驱","fuel_type":"汽油","length":4674,"width":1802,"height":1415,"wheelbase":2735,"fuel_consumption":5.8}),
    ], ["1.5T动力强劲", "操控好", "外观运动", "保值率高"], ["隔音差", "配置低", "后排空间一般"]),
    ("奥迪", "A6L", "轿车", "中大型轿车", 2024, [
        ("40TFSI 豪华型", 42.79, {"engine":"2.0T","horsepower":190,"torque":320,"transmission":"7DCT","drive_type":"前驱","fuel_type":"汽油","length":5050,"width":1886,"height":1475,"wheelbase":3024,"fuel_consumption":7.0}),
        ("45TFSI quattro 臻选型", 50.69, {"engine":"2.0T","horsepower":252,"torque":370,"transmission":"7DCT","drive_type":"四驱","fuel_type":"汽油","length":5050,"width":1886,"height":1475,"wheelbase":3024,"fuel_consumption":7.5}),
    ], ["行政级标杆", "quattro四驱经典", "科技感强", "品牌价值高"], ["价格高", "选装项目多", "前驱版操控一般"]),
]

# ============ 常见配置项 ============
FEATURES = [
    ("ESP车身稳定系统", "安全"), ("ABS防抱死", "安全"), ("EBD制动力分配", "安全"),
    ("前排安全气囊", "安全"), ("侧气囊", "安全"), ("头部气帘", "安全"),
    ("倒车影像", "安全"), ("360全景影像", "安全"), ("自动泊车", "安全"),
    ("自适应巡航", "科技"), ("车道保持辅助", "科技"), ("自动紧急制动", "科技"),
    ("盲区监测", "安全"), ("并线辅助", "安全"), ("疲劳驾驶提醒", "安全"),
    ("LED大灯", "外观"), ("自动大灯", "外观"), ("日间行车灯", "外观"),
    ("全景天窗", "外观"), ("电动后备箱", "舒适"), ("无钥匙进入", "舒适"),
    ("一键启动", "科技"), ("自动空调", "舒适"), ("后排出风口", "舒适"),
    ("座椅加热", "舒适"), ("座椅通风", "舒适"), ("座椅按摩", "舒适"),
    ("真皮方向盘", "内饰"), ("多功能方向盘", "内饰"), ("换挡拨片", "内饰"),
    ("中控大屏", "科技"), ("CarPlay", "科技"), ("CarLife", "科技"),
    ("语音控制", "科技"), ("车联网", "科技"), ("OTA升级", "科技"),
    ("无线充电", "科技"), ("蓝牙电话", "科技"), ("USB接口", "科技"),
    ("定速巡航", "科技"), ("全速自适应巡航", "科技"), ("车道偏离预警", "安全"),
    ("前雷达", "安全"), ("后雷达", "安全"), ("自动驻车", "舒适"),
    ("上坡辅助", "安全"), ("陡坡缓降", "安全"), ("差速锁", "安全"),
]


def seed_all():
    """填充所有数据"""
    init_database()
    with get_connection() as conn:
        # 插入品牌
        brand_ids = {}
        for name, country, desc in BRANDS:
            bid = insert_brand(conn, name, country, desc)
            brand_ids[name] = bid

        # 插入配置项
        feature_ids = {}
        for fname, fcat in FEATURES:
            fid = insert_feature(conn, fname, fcat)
            feature_ids[fname] = fid

        # 插入车型
        for brand_name, model_name, category, body_type, year, trims, pros, cons in CARS:
            brand_id = brand_ids[brand_name]
            image_url = get_car_image_url(model_name)
            model_id = insert_model(conn, brand_id, model_name, category, body_type, year, image_url=image_url)

            for trim_name, msrp, params in trims:
                trim_id = insert_trim(conn, model_id, trim_name, msrp, **params)

                # 为每个配置随机分配一些标配功能
                standard_features = _get_standard_features(category, msrp)
                for fname in standard_features:
                    if fname in feature_ids:
                        link_trim_feature(conn, trim_id, feature_ids[fname], 1)

            # 插入优缺点
            for p in pros:
                insert_pros_cons(conn, model_id, "pro", p)
            for c in cons:
                insert_pros_cons(conn, model_id, "con", c)

    print(f"成功导入 {len(CARS)} 款车型数据")


def _get_standard_features(category, price):
    """根据车型和价格返回合理的标配功能"""
    base = ["ESP车身稳定系统", "ABS防抱死", "EBD制动力分配", "前排安全气囊"]
    if price > 10:
        base += ["LED大灯", "自动大灯", "中控大屏", "蓝牙电话", "USB接口"]
    if price > 15:
        base += ["倒车影像", "多功能方向盘", "自动空调", "后排出风口", "无钥匙进入", "一键启动"]
    if price > 20:
        base += ["侧气囊", "定速巡航", "自动驻车", "上坡辅助", "日间行车灯"]
    if price > 25:
        base += ["全景天窗", "自适应巡航", "电动后备箱", "无线充电", "座椅加热"]
    if price > 30:
        base += ["头部气帘", "360全景影像", "车道保持辅助", "自动紧急制动", "全速自适应巡航"]
    return base


def save_sample_json():
    """将数据保存为JSON文件(供离线使用)"""
    sample = []
    for brand_name, model_name, category, body_type, year, trims, pros, cons in CARS:
        for trim_name, msrp, params in trims:
            sample.append({
                "brand": brand_name,
                "model": model_name,
                "trim": trim_name,
                "category": category,
                "body_type": body_type,
                "year": year,
                "msrp": msrp,
                "pros": pros,
                "cons": cons,
                **params
            })
    output = SAMPLE_DATA_DIR / "cars.json"
    with open(output, "w", encoding="utf-8") as f:
        json.dump(sample, f, ensure_ascii=False, indent=2)
    print(f"示例数据已保存: {output}")


if __name__ == "__main__":
    seed_all()
    save_sample_json()
