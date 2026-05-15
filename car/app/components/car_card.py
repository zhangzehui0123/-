"""汽车卡片UI组件"""
import streamlit as st


def render_car_detail_card(car: dict):
    """渲染汽车详情卡片（带图片）"""
    with st.container():
        col1, col2 = st.columns([1, 2])

        with col1:
            image_url = car.get("image_url", "")
            if image_url:
                try:
                    st.image(image_url, use_container_width=True)
                except Exception:
                    st.image("https://via.placeholder.com/300x200?text=No+Image", use_container_width=True)
            else:
                st.image("https://via.placeholder.com/300x200?text=No+Image", use_container_width=True)

        with col2:
            st.markdown(f"### {car.get('brand', '')} {car.get('model', '')}")
            st.markdown(f"**类型:** {car.get('category', '')} | **年份:** {car.get('year', '')}")

            trims = car.get("trims", [])
            if trims:
                price_min = min(t.get("msrp", 0) for t in trims)
                price_max = max(t.get("msrp", 0) for t in trims)
                st.markdown(f"**价格:** {price_min}-{price_max}万元")

            # 优缺点
            pros = car.get("pros", [])
            cons = car.get("cons", [])
            if pros:
                st.markdown("**优点:**")
                for p in pros[:3]:
                    st.markdown(f"- {p}")
            if cons:
                st.markdown("**缺点:**")
                for c in cons[:2]:
                    st.markdown(f"- {c}")


def render_car_list_card(car: dict):
    """渲染简化的汽车列表卡片（带图片）"""
    col1, col2 = st.columns([1, 3])

    with col1:
        image_url = car.get("image_url", "")
        if image_url:
            try:
                st.image(image_url, use_container_width=True)
            except Exception:
                pass

    with col2:
        st.markdown(f"**{car.get('brand_name', '')} {car.get('model_name', '')}**")
        st.markdown(f"配置: {car.get('trim_name', '')} | 价格: {car.get('msrp', '')}万")
        st.markdown(f"动力: {car.get('horsepower', '')}马力 / {car.get('transmission', '')}")
        st.markdown(f"油耗: {car.get('fuel_consumption', '')}L/100km")
