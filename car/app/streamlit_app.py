"""Streamlit前端 - 汽车搜索推荐系统"""
import sys
from pathlib import Path
from dotenv import load_dotenv

# 优先加载环境变量配置（必须在任何其他模块导入之前执行）
load_dotenv()

sys.path.insert(0, str(Path(__file__).parent.parent))

import re
import pandas as pd

import streamlit as st
from langchain_core.messages import HumanMessage

from src.agent.graph import create_agent_graph
from src.database.queries import (
    search_by_budget, get_all_brands, search_models, get_model_by_id, get_model_trims,
    compare_models_detailed, filter_and_sort_models, get_used_car_prices_with_filters
)
from src.database.car_images import get_car_image_url
from src.database.user_manager import (
    register_user, login_user, add_favorite, remove_favorite,
    get_favorites, add_browsing_history, get_browsing_history, is_favorite
)
from src.tools.car_calculator import calculate_loan, calculate_installment_plans, get_finance_summary
from src.database.used_car_manager import get_used_car_prices, estimate_used_car_price, search_used_cars
from src.agent.chat_tool import OnlineConsultation
from src.models.used_car_price_model import UsedCarPricePredictor
from app.components.comparison_table import (
    render_comparison_table, render_comparison_charts,
    render_price_trend_chart, render_depreciation_chart
)


# 页面配置
st.set_page_config(
    page_title="汽车智能推荐助手",
    page_icon="🚗",
    layout="wide",
)

# 自定义CSS
st.markdown("""
<style>
    .car-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 15px;
        margin: 10px 0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        position: relative;
    }
    .car-card h3 { margin-top: 0; }
    .car-card .favorite-btn {
        position: absolute;
        top: 10px;
        right: 10px;
        font-size: 24px;
        cursor: pointer;
    }
    .pro { color: #90EE90; }
    .con { color: #FFB6C1; }
    .stChat .stChatMessage {
        padding: 12px;
    }
    .login-box {
        max-width: 400px;
        margin: 0 auto;
        padding: 20px;
    }
    .calc-card {
        background: #f8f9fa;
        border-radius: 12px;
        padding: 20px;
        margin: 10px 0;
    }
    .price-highlight {
        font-size: 24px;
        font-weight: bold;
        color: #e74c3c;
    }
</style>
""", unsafe_allow_html=True)


def init_session():
    """初始化会话状态"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "graph" not in st.session_state:
        st.session_state.graph = None
    if "user" not in st.session_state:
        st.session_state.user = None
    if "page" not in st.session_state:
        st.session_state.page = "home"
    if "favorites" not in st.session_state:
        st.session_state.favorites = []


@st.cache_resource
def load_agent():
    """加载Agent(缓存)"""
    return create_agent_graph()


def render_car_card(car: dict, show_favorite=True):
    """渲染汽车推荐卡片"""
    is_fav = False
    model_id = car.get('model_id') or car.get('id')
    if st.session_state.user and show_favorite and model_id:
        is_fav = is_favorite(st.session_state.user["id"], model_id)
    
    fav_icon = "❤️" if is_fav else "🤍"
    
    # 构建收藏按钮HTML
    fav_html = ''
    if show_favorite and model_id:
        fav_html = f'<span class="favorite-btn" onclick="window.location.href=\'?fav={model_id}\'">{fav_icon}</span>'
    
    # 构建参数行
    params_html = ''
    if car.get('displacement'):
        params_html += f'<p>⚡ 排量: {car.get("displacement")}</p>'
    if car.get('horsepower'):
        params_html += f'<p>💪 马力: {car.get("horsepower")}Ps</p>'
    if car.get('fuel_consumption'):
        params_html += f'<p>⛽ 油耗: {car.get("fuel_consumption")}L/100km</p>'
    if car.get('transmission'):
        params_html += f'<p>🔧 变速箱: {car.get("transmission")}</p>'
    
    brand_name = car.get('brand_name', car.get('brand', ''))
    model_name = car.get('model_name', car.get('model', car.get('name', '')))
    price = car.get('msrp', car.get('price', 'N/A'))
    
    st.markdown(f"""
    <div class="car-card">
        {fav_html}
        <h3>{brand_name} {model_name}</h3>
        <p>💰 价格: {price}万</p>
        {params_html}
    </div>
    """, unsafe_allow_html=True)


def render_message_with_images(content: str):
    """渲染包含图片标记的消息"""
    pattern = r'\[图片:\s*(https?://[^\]\s]+)\]'
    parts = re.split(pattern, content)

    for i, part in enumerate(parts):
        if i % 2 == 0:
            if part.strip():
                st.markdown(part)
        else:
            url = part.strip()
            try:
                st.image(url, width=400, caption="")
            except Exception:
                st.markdown(f"[查看图片]({url})")


def handle_favorite_action(model_id):
    """处理收藏操作"""
    if not st.session_state.user:
        st.warning("请先登录")
        return
    
    user_id = st.session_state.user["id"]
    
    if is_favorite(user_id, model_id):
        remove_favorite(user_id, model_id)
        st.success("已取消收藏")
    else:
        add_favorite(user_id, model_id)
        st.success("已添加收藏")
    
    # 刷新收藏列表
    st.session_state.favorites = get_favorites(user_id)


def login_page():
    """登录页面"""
    st.title("🔐 用户登录")
    
    with st.container():
        username = st.text_input("用户名")
        password = st.text_input("密码", type="password")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("登录"):
                if username and password:
                    user = login_user(username, password)
                    if user:
                        st.session_state.user = user
                        st.session_state.page = "home"
                        st.success("登录成功")
                        st.rerun()
                    else:
                        st.error("用户名或密码错误")
                else:
                    st.warning("请输入用户名和密码")
        
        with col2:
            if st.button("注册"):
                st.session_state.page = "register"
                st.rerun()


def register_page():
    """注册页面"""
    st.title("📝 用户注册")
    
    with st.container():
        username = st.text_input("用户名")
        email = st.text_input("邮箱")
        phone = st.text_input("手机号")
        password = st.text_input("密码", type="password")
        confirm_password = st.text_input("确认密码", type="password")
        
        if st.button("注册"):
            if not username or not password:
                st.warning("请填写用户名和密码")
            elif password != confirm_password:
                st.error("两次输入的密码不一致")
            else:
                if register_user(username, password, email, phone):
                    st.success("注册成功，请登录")
                    st.session_state.page = "login"
                    st.rerun()
                else:
                    st.error("注册失败，用户名可能已存在")
        
        if st.button("返回登录"):
            st.session_state.page = "login"
            st.rerun()


def car_calculator_page():
    """购车计算器页面"""
    st.title("💰 购车计算器")
    
    # 输入区域
    col1, col2 = st.columns(2)
    with col1:
        car_price = st.number_input("车辆价格(万元)", min_value=5.0, max_value=200.0, value=15.0, step=1.0)
        down_payment_ratio = st.selectbox("首付比例", [0.2, 0.3, 0.4, 0.5], format_func=lambda x: f"{int(x*100)}%")
    with col2:
        loan_term = st.selectbox("贷款期限", [12, 24, 36, 48, 60], format_func=lambda x: f"{int(x/12)}年")
        interest_rate = st.slider("年利率(%)", min_value=3.0, max_value=8.0, value=4.2, step=0.1) / 100
    
    # 计算结果
    if st.button("计算"):
        result = get_finance_summary(car_price, down_payment_ratio, loan_term)
        
        st.subheader("贷款方案")
        with st.container():
            st.write(f"- 首付金额: **{result['loan']['down_payment']}万元**")
            st.write(f"- 贷款金额: **{result['loan']['loan_amount']}万元**")
            st.write(f"- 月供: **{result['loan']['monthly_payment']}万元** ({result['loan']['monthly_payment']*10000:.2f}元)")
            st.write(f"- 总利息: **{result['loan']['total_interest']}万元**")
        
        st.subheader("保险费用")
        with st.container():
            st.write(f"- 交强险: {result['insurance']['compulsory_insurance']}元")
            st.write(f"- 商业险: {result['insurance']['total'] - result['insurance']['compulsory_insurance']:.2f}元")
            st.write(f"- **总计: {result['insurance']['total']:.2f}元**")
        
        st.subheader("养车成本(5年)")
        with st.container():
            st.write(f"- 每年保养: {result['maintenance']['annual_maintenance']}元")
            st.write(f"- 每年燃油: {result['maintenance']['annual_fuel']:.2f}元")
            st.write(f"- 每年停车: {result['maintenance']['annual_parking']}元")
            st.write(f"- **5年总计: {result['maintenance']['total_for_years']:.2f}元**")
        
        st.subheader("车辆折旧(5年)")
        with st.container():
            for year_info in result['depreciation']['annual_values']:
                st.write(f"- 第{year_info['year']}年: {year_info['value']}万元 (折旧{year_info['depreciation_rate']*100:.0f}%)")
            st.write(f"- **5年后残值: {result['depreciation']['final_value']}万元**")


def comparison_page():
    """车型对比页面"""
    st.title("📊 车型对比")
    st.caption("选择多款车型进行详细对比")

    all_brands = get_all_brands()
    brand_options = {b['name']: b['id'] for b in all_brands}

    st.subheader("选择要对比的车型")
    col1, col2, col3 = st.columns(3)

    selected_models = []

    with col1:
        st.markdown("**车型 1**")
        brand1 = st.selectbox("品牌", ["请选择"] + list(brand_options.keys()), key="comp_brand1")
        model1_name = st.text_input("车型名称", key="comp_model1", placeholder="如：秦PLUS DM-i")

    with col2:
        st.markdown("**车型 2**")
        brand2 = st.selectbox("品牌", ["请选择"] + list(brand_options.keys()), key="comp_brand2")
        model2_name = st.text_input("车型名称", key="comp_model2", placeholder="如：宋PLUS DM-i")

    with col3:
        st.markdown("**车型 3（可选）**")
        brand3 = st.selectbox("品牌", ["请选择"] + list(brand_options.keys()), key="comp_brand3")
        model3_name = st.text_input("车型名称", key="comp_model3", placeholder="如：汉EV")

    if st.button("🔍 开始对比"):
        models_to_compare = []

        for brand_key, model_name in [(brand1, model1_name), (brand2, model2_name), (brand3, model3_name)]:
            if brand_key and brand_key != "请选择" and model_name:
                results = search_models(model_name)
                if results:
                    for r in results:
                        if r['brand_name'] == brand_key:
                            models_to_compare.append(r['id'])
                            break

        if len(models_to_compare) < 2:
            st.warning("请至少选择2个有效的车型进行对比")
        else:
            with st.spinner("加载对比数据..."):
                comparison_results = compare_models_detailed(models_to_compare)

            if comparison_results:
                st.markdown("---")
                render_comparison_table(comparison_results)
                render_comparison_charts(comparison_results)
            else:
                st.warning("未找到匹配的车型数据")

    st.markdown("---")
    st.subheader("🔍 快速筛选车型")

    st.markdown("**高级筛选**")
    col1, col2, col3 = st.columns(3)

    categories = st.multiselect(
        "车型分类",
        ["轿车", "SUV", "MPV", "新能源", "皮卡"],
        default=[]
    )

    fuel_types = st.multiselect(
        "燃油类型",
        ["汽油", "柴油", "纯电", "插混", "增程", "氢能源"],
        default=[]
    )

    body_types = st.multiselect(
        "车身类型",
        ["微型车", "小型车", "紧凑型", "中型", "中大型", "大型"],
        default=[]
    )

    min_price, max_price = st.slider(
        "价格范围 (万元)",
        min_value=5.0, max_value=200.0,
        value=(10.0, 30.0), step=1.0
    )

    sort_by = st.selectbox(
        "排序方式",
        ["价格", "马力", "油耗", "续航", "年份"],
        format_func=lambda x: {"价格": "价格从低到高", "马力": "马力从高到低", "油耗": "油耗从低到高", "续航": "续航从高到低", "年份": "年份从新到旧"}[x]
    )

    if st.button("🔎 筛选车型"):
        sort_mapping = {"价格": "msrp", "马力": "horsepower", "油耗": "fuel_consumption", "续航": "electric_range", "年份": "year"}
        sort_field = sort_mapping.get(sort_by, "msrp")

        brand_ids = [brand_options[b] for b in [brand1, brand2, brand3] if b and b != "请选择"]

        results = filter_and_sort_models(
            brand_ids=brand_ids if brand_ids else None,
            categories=categories if categories else None,
            body_types=body_types if body_types else None,
            fuel_types=fuel_types if fuel_types else None,
            min_price=min_price,
            max_price=max_price,
            sort_by=sort_field,
            sort_order="asc" if sort_by in ["价格", "油耗"] else "desc",
            limit=20
        )

        if results:
            st.success(f"找到 {len(results)} 款符合条件的车型")

            for r in results:
                with st.container():
                    col1, col2, col3 = st.columns([3, 1, 1])
                    with col1:
                        st.markdown(f"**{r['brand_name']} {r['model_name']}**")
                        st.caption(f"{r.get('category', '')} | {r.get('body_type', '')}")
                    with col2:
                        st.metric("价格", f"{r.get('min_msrp', 'N/A')}万")
                    with col3:
                        if st.button("加入对比", key=f"add_{r['id']}"):
                            st.info(f"已将 {r['brand_name']} {r['model_name']} 加入对比")
        else:
            st.warning("未找到符合条件的车型")


def used_car_page():
    """二手车价格页面"""
    st.title("🔄 二手车市场")
    
    # 搜索区域
    keyword = st.text_input("搜索车型")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        min_price = st.number_input("最低价格(万)", min_value=0.0, value=0.0)
    with col2:
        max_price = st.number_input("最高价格(万)", min_value=0.0, value=100.0)
    with col3:
        min_year = st.number_input("最早年份", min_value=2000, max_value=2025, value=2015)
    with col4:
        max_year = st.number_input("最晚年份", min_value=2000, max_value=2025, value=2025)
    
    if st.button("搜索二手车"):
        results = search_used_cars(keyword, min_price, max_price, min_year, max_year)
        if results:
            for car in results:
                render_car_card(car, show_favorite=False)
        else:
            st.warning("未找到匹配的二手车")
    
    # 价格估算工具（使用机器学习模型）
    st.subheader("💰 二手车价格估算")
    st.markdown("基于机器学习模型的智能价格预测")
    
    brand_options = ["请选择品牌", "奔驰", "宝马", "奥迪", "大众", "丰田", "本田", "日产", 
                     "别克", "雪佛兰", "福特", "现代", "起亚", "比亚迪", "特斯拉", 
                     "蔚来", "小鹏", "理想", "吉利", "哈弗", "长安", "奇瑞"]
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        brand = st.selectbox("品牌", brand_options)
    with col2:
        model_name = st.text_input("车型")
    with col3:
        year = st.number_input("年份", min_value=2000, max_value=2025, value=2020)
    with col4:
        mileage = st.number_input("里程(万公里)", min_value=0.0, max_value=50.0, value=5.0)
    
    if st.button("🔮 智能估算"):
        if brand == "请选择品牌":
            st.warning("请选择品牌")
        elif not model_name:
            st.warning("请输入车型名称")
        else:
            with st.spinner("正在分析..."):
                # 加载并使用价格预测模型
                predictor = UsedCarPricePredictor()
                
                # 尝试加载已训练的模型，如果没有则使用默认估算
                if predictor.load_model():
                    result = predictor.predict_price_detailed(brand, model_name, str(year), str(mileage))
                    st.success(f"✅ **{brand}{model_name} {year}款**")
                    st.info(f"行驶里程: {mileage}万公里")
                    st.markdown(f"""
                    <div class="calc-card">
                        <p>💰 预估价格: <span class="price-highlight">{result['predicted_price']}万元</span></p>
                        <p>📊 置信度: {result['confidence']*100:.1f}%</p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    # 模型未训练，使用简化估算
                    base_price = year * 0.45
                    mileage_depreciation = mileage * 0.25
                    estimated_price = max(2, base_price - mileage_depreciation)
                    price_range_low = estimated_price * 0.9
                    price_range_high = estimated_price * 1.1
                    
                    st.success(f"✅ **{brand}{model_name} {year}款**")
                    st.info(f"行驶里程: {mileage}万公里")
                    st.markdown(f"""
                    <div class="calc-card">
                        <p>💰 预估价格范围: <span class="price-highlight">{price_range_low:.2f} - {price_range_high:.2f}万元</span></p>
                        <p>💡 提示: 完整的价格预测模型需要先训练数据</p>
                    </div>
                    """, unsafe_allow_html=True)
    
    # 价格趋势分析
    st.subheader("📈 价格趋势分析")
    trend_brand = st.selectbox("选择品牌分析趋势", brand_options, key="trend_brand")
    trend_model = st.text_input("车型名称", key="trend_model")

    if st.button("📊 查看趋势"):
        if trend_brand != "请选择品牌" and trend_model:
            predictor = UsedCarPricePredictor()
            trend_data = predictor.analyze_price_trend(trend_brand, trend_model)

            st.success(f"📈 **{trend_brand}{trend_model} 价格趋势**")
            st.info(trend_data['analysis'])

            trend_df = pd.DataFrame(trend_data['trend'])

            years = trend_df['year'].tolist()
            prices = trend_df['price'].tolist()
            render_depreciation_chart(trend_brand, trend_model, years, prices)

            st.markdown("---")
            st.subheader("📋 详细数据")
            st.dataframe(trend_df[['year', 'price', 'depreciation_rate']].rename(columns={
                'year': '年份',
                'price': '预估价格(万)',
                'depreciation_rate': '折旧率'
            }), use_container_width=True, hide_index=True)
        else:
            st.warning("请选择品牌并输入车型")


def favorites_page():
    """收藏页面"""
    if not st.session_state.user:
        st.warning("请先登录")
        return
    
    st.title("❤️ 我的收藏")
    user_id = st.session_state.user["id"]
    favorites = get_favorites(user_id)
    
    if favorites:
        for fav in favorites:
            with st.container():
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.markdown(f"""
                    <div class="car-card">
                        <h3>{fav['brand_name']} {fav['model_name']}</h3>
                        <p>收藏时间: {fav['created_at']}</p>
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    st.write("")
                    st.write("")
                    model_id = None  # 需要获取model_id
                    if st.button("取消收藏", key=f"unfav_{fav['model_name']}"):
                        # 需要获取model_id才能取消收藏
                        st.info("点击车型查看详情后可取消收藏")
    else:
        st.info("暂无收藏，去逛逛吧！")


def history_page():
    """浏览历史页面"""
    if not st.session_state.user:
        st.warning("请先登录")
        return
    
    st.title("📜 浏览历史")
    user_id = st.session_state.user["id"]
    history = get_browsing_history(user_id, limit=20)
    
    if history:
        for item in history:
            st.markdown(f"""
            <div class="car-card">
                <h3>{item['brand_name']} {item['model_name']}</h3>
                <p>浏览时间: {item['viewed_at']}</p>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("暂无浏览记录")


def consultation_page():
    """在线咨询页面"""
    st.title("💬 在线咨询")
    st.caption("有任何关于汽车的问题，随时问我！")
    
    # 快捷问题
    quick_questions = [
        "什么是混动汽车？",
        "新能源车需要保养吗？",
        "购车贷款怎么计算？",
        "二手车怎么估价？",
        "车险怎么买最划算？"
    ]
    
    st.subheader("快速提问")
    col1, col2, col3 = st.columns(3)
    for i, question in enumerate(quick_questions):
        if i % 3 == 0:
            with col1:
                if st.button(question, use_container_width=True):
                    st.session_state.consultation_history.append({"role": "user", "content": question})
                    st.rerun()
        elif i % 3 == 1:
            with col2:
                if st.button(question, use_container_width=True):
                    st.session_state.consultation_history.append({"role": "user", "content": question})
                    st.rerun()
        else:
            with col3:
                if st.button(question, use_container_width=True):
                    st.session_state.consultation_history.append({"role": "user", "content": question})
                    st.rerun()
    
    st.markdown("---")
    
    # 聊天历史
    if "consultation_history" not in st.session_state:
        st.session_state.consultation_history = []
    
    for msg in st.session_state.consultation_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    
    # 用户输入
    if prompt := st.chat_input("请输入你的问题..."):
        st.session_state.consultation_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            with st.spinner("正在思考..."):
                consultant = OnlineConsultation()
                answer = consultant.get_response(prompt)
                st.markdown(answer)
                st.session_state.consultation_history.append({"role": "assistant", "content": answer})


def home_page():
    """首页 - 智能推荐"""
    # 侧边栏
    with st.sidebar:
        st.title("🚗 汽车推荐助手")
        st.markdown("---")

        # 用户信息
        if st.session_state.user:
            st.write(f"欢迎, **{st.session_state.user['username']}**")
            if st.button("退出登录"):
                st.session_state.user = None
                st.rerun()
        else:
            if st.button("登录/注册"):
                st.session_state.page = "login"
                st.rerun()
        
        st.markdown("---")
        
        # 快捷导航
        st.subheader("导航")
        nav_items = [
            ("home", "🏠 智能推荐"),
            ("compare", "📊 车型对比"),
            ("calculator", "💰 购车计算"),
            ("used_car", "🔄 二手车"),
            ("consultation", "💬 在线咨询"),
            ("favorites", "❤️ 我的收藏"),
            ("history", "📜 浏览历史"),
        ]
        for page, label in nav_items:
            if st.button(label, key=f"nav_{page}", use_container_width=True):
                st.session_state.page = page
                st.rerun()

        st.markdown("---")

        st.subheader("快捷筛选")
        budget_min, budget_max = st.slider(
            "预算范围 (万元)",
            min_value=3.0, max_value=60.0,
            value=(10.0, 20.0), step=1.0,
        )
        body_type = st.selectbox(
            "车型类别",
            ["不限", "轿车", "SUV", "MPV", "新能源"],
        )

        if st.button("🔍 快速搜索", use_container_width=True):
            bt = None if body_type == "不限" else body_type
            results = search_by_budget(budget_min, budget_max, bt)
            if results:
                st.session_state.messages.append({
                    "role": "user",
                    "content": f"帮我找{budget_min}-{budget_max}万的{body_type}车型"
                })
                result_text = f"在 {budget_min}-{budget_max}万 找到 {len(results)} 款车型：\n\n"
                for i, r in enumerate(results[:8], 1):
                    result_text += (
                        f"**{i}. {r['brand_name']} {r['model_name']} {r['trim_name']}**\n"
                        f"- 💰 价格: {r['msrp']}万\n"
                        f"- ⚡ {r.get('horsepower', '')}马力 | {r.get('transmission', '')}\n"
                        f"- ⛽ 油耗: {r.get('fuel_consumption', '')}L/100km\n\n"
                    )
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result_text
                })
                st.rerun()
            else:
                st.warning("未找到匹配车型")

        st.markdown("---")
        st.subheader("🏠 用车场景分析")
        st.markdown("描述你的生活场景，AI帮你推荐不同价位的车型")

        scenario_examples = [
            "我每天通勤30公里，家里能装充电桩，周末偶尔带家人郊游",
            "我开网约车，每天跑200公里，想要省油耐用的",
            "家里有两个小孩，需要安全座椅，经常自驾游",
        ]
        selected_example = st.selectbox(
            "选择示例场景",
            ["自定义输入"] + scenario_examples,
            key="scenario_example"
        )

        if selected_example == "自定义输入":
            scenario_input = st.text_area(
                "描述你的用车场景",
                placeholder="例如：我每天通勤30公里，家里能装充电桩...",
                height=100,
                key="scenario_text"
            )
        else:
            scenario_input = selected_example

        if st.button(" 场景分析推荐", use_container_width=True, key="scenario_btn"):
            if scenario_input:
                st.session_state.messages.append({
                    "role": "user",
                    "content": f"请根据我的用车场景推荐车型：{scenario_input}"
                })
                st.rerun()
            else:
                st.warning("请输入你的用车场景描述")

        st.markdown("---")
        if st.button("🗑️ 清空对话", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    # 主界面
    st.title("🚗 汽车智能推荐系统")
    st.caption("告诉我你的预算和需求，我来帮你选车")

    # 显示历史消息
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            if msg["role"] == "assistant":
                render_message_with_images(msg["content"])
            else:
                st.markdown(msg["content"])

    # 用户输入
    if prompt := st.chat_input("例如：15-20万的SUV推荐，要省油、空间大"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("正在分析你的需求，搜索匹配车型..."):
                try:
                    graph = load_agent()
                    config = {"configurable": {"thread_id": "streamlit"}}

                    result = graph.invoke(
                        {"messages": [HumanMessage(content=prompt)]},
                        config=config,
                    )

                    answer = result.get("final_answer", "")
                    if not answer:
                        for msg in reversed(result["messages"]):
                            if hasattr(msg, "content") and msg.content:
                                answer = msg.content
                                break

                    if not answer:
                        answer = "抱歉，暂时无法处理您的请求。请检查LLM配置是否正确。"

                except Exception as e:
                    answer = f"处理请求时出错: {str(e)}\n\n请确保已配置正确的LLM API密钥。"

                render_message_with_images(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})


def main():
    init_session()
    
    # 处理收藏操作
    query_params = st.query_params
    if "fav" in query_params and st.session_state.user:
        model_id = int(query_params["fav"])
        handle_favorite_action(model_id)
        st.query_params.clear()
        st.rerun()
    
    # 页面路由
    page = st.session_state.page
    
    if page == "login":
        login_page()
    elif page == "register":
        register_page()
    elif page == "compare":
        comparison_page()
    elif page == "calculator":
        car_calculator_page()
    elif page == "used_car":
        used_car_page()
    elif page == "consultation":
        consultation_page()
    elif page == "favorites":
        favorites_page()
    elif page == "history":
        history_page()
    else:
        home_page()


if __name__ == "__main__":
    main()
