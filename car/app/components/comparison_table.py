"""对比表格UI组件 - 支持可视化图表"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def render_comparison_table(cars: list[dict]):
    """渲染多车对比表格"""
    if not cars:
        st.warning("暂无对比数据")
        return

    st.subheader("📊 基础参数对比")

    comparison_data = []
    for car in cars:
        brand_name = car.get('brand', car.get('brand_name', ''))
        model_name = car.get('model', car.get('model_name', ''))
        trims = car.get('trims', [])
        trim = trims[0] if trims else {}

        comparison_data.append({
            "品牌": brand_name,
            "车型": model_name,
            "价格(万)": trim.get('msrp', 'N/A'),
            "马力(Ps)": trim.get('horsepower', 'N/A'),
            "扭矩(N·m)": trim.get('torque', 'N/A'),
            "油耗(L/100km)": trim.get('fuel_consumption', 'N/A'),
            "纯电续航(km)": trim.get('electric_range', 'N/A'),
            "0-100加速(秒)": trim.get('zero_to_hundred', 'N/A'),
            "车身长度(mm)": trim.get('length', 'N/A'),
            "轴距(mm)": trim.get('wheelbase', 'N/A'),
        })

    df = pd.DataFrame(comparison_data)
    st.dataframe(df, use_container_width=True, hide_index=True)

    pros_cons_data = []
    for car in cars:
        brand_name = car.get('brand', car.get('brand_name', ''))
        model_name = car.get('model', car.get('model_name', ''))
        pros = car.get('pros', [])
        cons = car.get('cons', [])
        pros_cons_data.append({
            "品牌车型": f"{brand_name} {model_name}",
            "优点": "\n".join(pros[:3]) if pros else "暂无",
            "缺点": "\n".join(cons[:2]) if cons else "暂无",
        })

    st.markdown("---")
    st.subheader("✅ 优点 vs ⚠️ 缺点")
    pc_df = pd.DataFrame(pros_cons_data)
    for idx, row in pc_df.iterrows():
        with st.container():
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**{row['品牌车型']}**")
                st.markdown(f":green[✅ 优点]: {row['优点']}")
            with col2:
                st.markdown(f"**{row['品牌车型']}**")
                st.markdown(f":red[⚠️ 缺点]: {row['缺点']}")


def render_comparison_charts(cars: list[dict]):
    """渲染可视化对比图表"""
    if not cars:
        return

    st.markdown("---")
    st.subheader("📈 可视化对比")

    comparison_data = []
    for car in cars:
        brand_name = car.get('brand', car.get('brand_name', ''))
        model_name = car.get('model', car.get('model_name', ''))
        trims = car.get('trims', [])
        trim = trims[0] if trims else {}

        comparison_data.append({
            "车型": f"{brand_name} {model_name}",
            "价格(万)": trim.get('msrp', 0) or 0,
            "马力(Ps)": trim.get('horsepower', 0) or 0,
            "扭矩(N·m)": trim.get('torque', 0) or 0,
            "油耗(L/100km)": trim.get('fuel_consumption', 0) or 0,
            "纯电续航(km)": trim.get('electric_range', 0) or 0,
            "0-100加速(秒)": trim.get('zero_to_hundred', 0) or 0,
            "车身长度(mm)": trim.get('length', 0) or 0,
            "轴距(mm)": trim.get('wheelbase', 0) or 0,
        })

    df = pd.DataFrame(comparison_data)

    tab1, tab2, tab3, tab4 = st.tabs(["🚗 价格与动力", "⛽ 能耗对比", "📐 车身尺寸", "🎯 雷达图"])

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            fig_price = px.bar(
                df, x='车型', y='价格(万)',
                title='价格对比 (万元)',
                color='车型',
                text_auto=True
            )
            fig_price.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig_price, use_container_width=True)

        with col2:
            fig_hp = px.bar(
                df, x='车型', y='马力(Ps)',
                title='马力对比 (Ps)',
                color='车型',
                text_auto=True
            )
            fig_hp.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig_hp, use_container_width=True)

        col3, col4 = st.columns(2)
        with col3:
            fig_torque = px.bar(
                df, x='车型', y='扭矩(N·m)',
                title='扭矩对比 (N·m)',
                color='车型',
                text_auto=True
            )
            fig_torque.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig_torque, use_container_width=True)

        with col4:
            fig_accel = px.bar(
                df, x='车型', y='0-100加速(秒)',
                title='0-100km/h加速时间 (秒) - 越小越好',
                color='车型',
                text_auto=True,
                color_discrete_sequence=['#FF6B6B']
            )
            fig_accel.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig_accel, use_container_width=True)

    with tab2:
        col1, col2 = st.columns(2)
        with col1:
            fig_fuel = px.bar(
                df, x='车型', y='油耗(L/100km)',
                title='油耗对比 (L/100km) - 越小越好',
                color='车型',
                text_auto=True,
                color_discrete_sequence=['#4ECDC4']
            )
            fig_fuel.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig_fuel, use_container_width=True)

        with col2:
            fig_ev = px.bar(
                df, x='车型', y='纯电续航(km)',
                title='纯电续航对比 (km) - 越大越好',
                color='车型',
                text_auto=True,
                color_discrete_sequence=['#95E1D3']
            )
            fig_ev.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig_ev, use_container_width=True)

    with tab3:
        col1, col2 = st.columns(2)
        with col1:
            fig_length = px.bar(
                df, x='车型', y='车身长度(mm)',
                title='车身长度对比 (mm)',
                color='车型',
                text_auto=True,
                color_discrete_sequence=['#A8D8EA']
            )
            fig_length.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig_length, use_container_width=True)

        with col2:
            fig_wheelbase = px.bar(
                df, x='车型', y='轴距(mm)',
                title='轴距对比 (mm) - 越大空间越好',
                color='车型',
                text_auto=True,
                color_discrete_sequence=['#AA96DA']
            )
            fig_wheelbase.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig_wheelbase, use_container_width=True)

    with tab4:
        categories = ['价格', '马力', '扭矩', '油耗\n(倒)', '纯电续航', '加速\n(倒)', '车身长度', '轴距']
        fig = go.Figure()

        for idx, row in df.iterrows():
            values = [
                row['价格(万)'] / 100 * 5,
                row['马力(Ps)'] / 500 * 5,
                row['扭矩(N·m)'] / 1000 * 5,
                (15 - row['油耗(L/100km)']) / 15 * 5 if row['油耗(L/100km)'] > 0 else 2.5,
                row['纯电续航(km)'] / 600 * 5,
                (15 - row['0-100加速(秒)']) / 15 * 5 if row['0-100加速(秒)'] > 0 else 2.5,
                row['车身长度(mm)'] / 5000 * 5,
                row['轴距(mm)'] / 3000 * 5,
            ]

            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=categories,
                fill='toself',
                name=row['车型'],
                opacity=0.6
            ))

        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 5])),
            showlegend=True,
            height=500,
            title='多维度综合对比雷达图'
        )
        st.plotly_chart(fig, use_container_width=True)


def render_price_trend_chart(price_history: list[dict], model_name: str):
    """渲染价格趋势图表"""
    if not price_history:
        st.info(f"暂无 {model_name} 的价格趋势数据")
        return

    df = pd.DataFrame(price_history)

    st.subheader(f"📈 {model_name} 价格趋势")

    tab1, tab2, tab3 = st.tabs(["折线图", "柱状图", "年份对比"])

    with tab1:
        fig_line = px.line(
            df, x='year', y='price',
            title='价格随年份变化趋势',
            markers=True,
            color='mileage_group' if 'mileage_group' in df.columns else None,
            labels={'year': '年份', 'price': '价格(万元)', 'mileage_group': '里程区间'}
        )
        fig_line.update_layout(height=400)
        st.plotly_chart(fig_line, use_container_width=True)

    with tab2:
        fig_bar = px.bar(
            df, x='year', y='price',
            title='各年份平均价格',
            color='price',
            color_continuous_scale='RdYlGn_r',
            labels={'year': '年份', 'price': '价格(万元)'}
        )
        fig_bar.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)

    with tab3:
        pivot_data = df.pivot_table(
            values='price',
            index='year',
            columns='mileage_group' if 'mileage_group' in df.columns else None,
            aggfunc='mean'
        ).reset_index()

        fig_group = go.Figure()
        for col in pivot_data.columns:
            if col != 'year' and col is not None:
                fig_group.add_trace(go.Bar(
                    name=str(col),
                    x=pivot_data['year'],
                    y=pivot_data[col]
                ))

        fig_group.update_layout(
            title='不同里程区间的价格对比',
            xaxis_title='年份',
            yaxis_title='价格(万元)',
            barmode='group',
            height=400
        )
        st.plotly_chart(fig_group, use_container_width=True)


def render_depreciation_chart(brand: str, model: str, years: list, prices: list):
    """渲染折旧率图表"""
    if not years or not prices:
        return

    depreciation_data = []
    initial_price = prices[0] if prices else 0

    for year, price in zip(years, prices):
        if initial_price > 0:
            dep_rate = (initial_price - price) / initial_price * 100
        else:
            dep_rate = 0
        depreciation_data.append({
            'year': year,
            'price': price,
            'depreciation_rate': dep_rate
        })

    df = pd.DataFrame(depreciation_data)

    st.subheader(f"📉 {brand} {model} 折旧分析")

    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('价格变化', '折旧率'),
        specs=[[{"type": "scatter"}, {"type": "bar"}]]
    )

    fig.add_trace(
        go.Scatter(x=df['year'], y=df['price'], mode='lines+markers', name='价格'),
        row=1, col=1
    )

    fig.add_trace(
        go.Bar(x=df['year'], y=df['depreciation_rate'], name='折旧率(%)'),
        row=1, col=2
    )

    fig.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)


def render_market_comparison_chart(car_data: dict, market_avg: float):
    """渲染性价比对比图表"""
    if not car_data:
        return

    comparison = {
        '车型': car_data.get('model_name', '该车'),
        '市场价格': car_data.get('price', 0),
        '市场平均': market_avg
    }

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=list(comparison.keys()),
        y=list(comparison.values()),
        text=[f'{v}万' for v in comparison.values()],
        textposition='auto',
        colors=['#667eea' if k == '车型' else '#764ba2' for k in comparison.keys()]
    ))

    fig.update_layout(
        title='与市场平均价格对比',
        height=350,
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)