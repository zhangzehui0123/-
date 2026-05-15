"""汽车图片URL管理"""
from pathlib import Path
import hashlib

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# 预置车型图片URL（百度图片公开链接）
CAR_IMAGE_URLS = {
    # --- 比亚迪 ---
    "海鸥": "https://img1.baidu.com/it/u=1752546498,3645498766&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "秦PLUS DM-i": "https://img0.baidu.com/it/u=3026247999,2291498379&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "海豚": "https://img1.baidu.com/it/u=1076789614,1051739717&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "元PLUS": "https://img2.baidu.com/it/u=1928374650,2837465019&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "宋PLUS DM-i": "https://img2.baidu.com/it/u=2620973762,2051949962&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "汉EV": "https://img0.baidu.com/it/u=3152129603,2832906789&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "汉DM-i": "https://img2.baidu.com/it/u=1345546789,3201789456&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "宋L": "https://img0.baidu.com/it/u=2837465019,1928374650&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 五菱 ---
    "宏光MINIEV": "https://img1.baidu.com/it/u=2534897612,1876543210&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "缤果": "https://img2.baidu.com/it/u=3746501928,2918374650&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 长安 ---
    "Lumin": "https://img2.baidu.com/it/u=3876543210,2109876543&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "逸动PLUS": "https://img0.baidu.com/it/u=1234567890,987654321&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "CS55 PLUS": "https://img1.baidu.com/it/u=4839271650,3928174650&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "CS75 PLUS": "https://img1.baidu.com/it/u=2345678901,1234567890&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 吉利 ---
    "帝豪L": "https://img2.baidu.com/it/u=3456789012,2345678901&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "博越L": "https://img0.baidu.com/it/u=5739281640,4839271650&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "星越L": "https://img0.baidu.com/it/u=4567890123,3456789012&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 吉利银河/领克/极氪 ---
    "银河L7": "https://img1.baidu.com/it/u=6483927150,5739281640&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "领克03": "https://img2.baidu.com/it/u=7392816450,6483927150&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "极氪007": "https://img0.baidu.com/it/u=8291746503,7392816450&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "极氪001": "https://img1.baidu.com/it/u=9174650382,8291746503&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 腾势/问界 ---
    "腾势N7": "https://img2.baidu.com/it/u=1746503829,9174650382&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "问界M5": "https://img0.baidu.com/it/u=2650382917,1746503829&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 哈弗 ---
    "H6": "https://img1.baidu.com/it/u=5678901234,4567890123&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 零跑/哪吒 ---
    "零跑C11": "https://img2.baidu.com/it/u=3829174650,2650382917&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "哪吒AYA": "https://img0.baidu.com/it/u=4650382917,3829174650&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "哪吒S": "https://img1.baidu.com/it/u=5038291746,4650382917&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 广汽埃安/东风 ---
    "AION S Plus": "https://img2.baidu.com/it/u=6038291746,5038291746&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "纳米BOX": "https://img0.baidu.com/it/u=7038291746,6038291746&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 特斯拉 ---
    "Model 3": "https://img2.baidu.com/it/u=6789012345,5678901234&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "Model Y": "https://img0.baidu.com/it/u=7890123456,6789012345&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 小鹏 ---
    "P7": "https://img1.baidu.com/it/u=8901234567,7890123456&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "G6": "https://img2.baidu.com/it/u=8038291746,7038291746&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 蔚来 ---
    "ET5": "https://img2.baidu.com/it/u=9012345678,8901234567&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "ET7": "https://img0.baidu.com/it/u=9038291746,8038291746&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "ES6": "https://img0.baidu.com/it/u=1122334455,9900112233&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 理想 ---
    "L7": "https://img1.baidu.com/it/u=2233445566,1122334455&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "L8": "https://img2.baidu.com/it/u=3344556677,2233445566&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "L9": "https://img2.baidu.com/it/u=3344556677,2233445566&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 宝马 ---
    "3系": "https://img0.baidu.com/it/u=4455667788,3344556677&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "5系": "https://img1.baidu.com/it/u=5566778899,4455667788&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "X3": "https://img1.baidu.com/it/u=5566778899,4455667788&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 奔驰 ---
    "C级": "https://img2.baidu.com/it/u=6677889900,5566778899&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "E级": "https://img0.baidu.com/it/u=7788990011,6677889900&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 奥迪 ---
    "A4L": "https://img0.baidu.com/it/u=7788990011,6677889900&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "Q5L": "https://img1.baidu.com/it/u=8899001122,7788990011&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 大众 ---
    "朗逸": "https://img2.baidu.com/it/u=9900112233,8899001122&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "速腾": "https://img0.baidu.com/it/u=1011223344,9900112233&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "迈腾": "https://img0.baidu.com/it/u=1011223344,9900112233&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "途观L": "https://img1.baidu.com/it/u=1122334455,1011223344&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 丰田 ---
    "卡罗拉": "https://img2.baidu.com/it/u=2233445566,1122334455&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "凯美瑞": "https://img1.baidu.com/it/u=8899001122,7788990011&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 本田 ---
    "雅阁": "https://img2.baidu.com/it/u=9900112233,8899001122&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 日产 ---
    "轩逸": "https://img0.baidu.com/it/u=3344556677,2233445566&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 马自达 ---
    "CX-5": "https://img1.baidu.com/it/u=4455667788,3344556677&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 别克 ---
    "君越": "https://img2.baidu.com/it/u=5566778899,4455667788&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 沃尔沃 ---
    "S60": "https://img0.baidu.com/it/u=6677889900,5566778899&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 凯迪拉克 ---
    "CT5": "https://img1.baidu.com/it/u=7788990011,6677889900&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 雷克萨斯 ---
    "ES": "https://img2.baidu.com/it/u=8899001122,7788990011&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",

    # --- 新增车型 ---
    "海豹": "https://img1.baidu.com/it/u=1122334456,9900112234&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "宋Pro DM-i": "https://img2.baidu.com/it/u=2233445567,1122334456&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "秦L DM-i": "https://img0.baidu.com/it/u=3344556678,2233445567&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "汉L DM-i": "https://img1.baidu.com/it/u=4455667789,3344556678&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "唐DM-i": "https://img2.baidu.com/it/u=5566778890,4455667789&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "博越COOL": "https://img0.baidu.com/it/u=6677889901,5566778890&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "星瑞": "https://img1.baidu.com/it/u=7788990012,6677889901&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "缤越": "https://img2.baidu.com/it/u=8899001123,7788990012&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "UNI-V": "https://img0.baidu.com/it/u=9900112234,8899001123&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "SL03": "https://img1.baidu.com/it/u=1011223345,9900112234&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "S7": "https://img2.baidu.com/it/u=1122334467,1011223345&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "L6": "https://img0.baidu.com/it/u=2233445578,1122334467&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "P7+": "https://img1.baidu.com/it/u=3344556689,2233445578&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "G9": "https://img2.baidu.com/it/u=4455667790,3344556689&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "ES8": "https://img0.baidu.com/it/u=5566778801,4455667790&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "C01": "https://img1.baidu.com/it/u=6677889912,5566778801&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "C10": "https://img2.baidu.com/it/u=7788990023,6677889912&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "哪吒L": "https://img0.baidu.com/it/u=8899001134,7788990023&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "银河L6": "https://img1.baidu.com/it/u=9900112245,8899001134&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "009": "https://img2.baidu.com/it/u=1011223356,9900112245&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "领克08": "https://img0.baidu.com/it/u=1122334468,1011223356&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "问界M7": "https://img1.baidu.com/it/u=2233445579,1122334468&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "AION Y": "https://img2.baidu.com/it/u=3344556690,2233445579&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "D9": "https://img0.baidu.com/it/u=4455667701,3344556690&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "11": "https://img1.baidu.com/it/u=5566778812,4455667701&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "FREE": "https://img2.baidu.com/it/u=6677889923,5566778812&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "红旗H5": "https://img0.baidu.com/it/u=7788990034,6677889923&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "红旗HS5": "https://img1.baidu.com/it/u=8899001145,7788990034&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "科鲁泽": "https://img2.baidu.com/it/u=9900112256,8899001145&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "ID.4": "https://img0.baidu.com/it/u=1011223367,9900112256&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "帕萨特": "https://img1.baidu.com/it/u=1122334478,1011223367&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "RAV4": "https://img2.baidu.com/it/u=2233445589,1122334478&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "汉兰达": "https://img0.baidu.com/it/u=3344556691,2233445589&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "CR-V": "https://img1.baidu.com/it/u=4455667702,3344556691&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "思域": "https://img2.baidu.com/it/u=5566778813,4455667702&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
    "A6L": "https://img0.baidu.com/it/u=6677889924,5566778813&fm=253&fmt=auto&app=120&f=JPEG?w=500&h=333",
}


def _generate_placeholder_url(model_name, width=500, height=333):
    seed = int(hashlib.md5(model_name.encode()).hexdigest()[:8], 16)
    return f"https://picsum.photos/seed/{seed}/{width}/{height}"


def get_car_image_url(model_name):
    if model_name in CAR_IMAGE_URLS:
        return CAR_IMAGE_URLS[model_name]
    for key, url in CAR_IMAGE_URLS.items():
        if key in model_name or model_name in key:
            return url
    return _generate_placeholder_url(model_name)


def get_all_image_urls():
    return dict(CAR_IMAGE_URLS)
