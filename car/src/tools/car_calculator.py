"""购车计算器 - 贷款/分期计算"""

def calculate_loan(price: float, down_payment_ratio: float = 0.3, loan_term: int = 36, interest_rate: float = 0.042) -> dict:
    """
    计算贷款方案
    
    Args:
        price: 车价(万元)
        down_payment_ratio: 首付比例(默认30%)
        loan_term: 贷款期限(月，默认36个月)
        interest_rate: 年利率(默认4.2%)
    
    Returns:
        包含首付、贷款额、月供、总利息等信息的字典
    """
    # 计算首付和贷款额
    down_payment = price * down_payment_ratio
    loan_amount = price - down_payment
    
    # 计算月供 (等额本息)
    monthly_rate = interest_rate / 12
    if monthly_rate > 0:
        monthly_payment = loan_amount * monthly_rate * (1 + monthly_rate) ** loan_term / ((1 + monthly_rate) ** loan_term - 1)
        total_payment = monthly_payment * loan_term
        total_interest = total_payment - loan_amount
    else:
        monthly_payment = loan_amount / loan_term
        total_payment = loan_amount
        total_interest = 0
    
    return {
        "car_price": round(price, 2),
        "down_payment_ratio": down_payment_ratio,
        "down_payment": round(down_payment, 2),
        "loan_amount": round(loan_amount, 2),
        "loan_term": loan_term,
        "loan_term_years": round(loan_term / 12, 1),
        "annual_interest_rate": interest_rate,
        "monthly_interest_rate": round(monthly_rate, 4),
        "monthly_payment": round(monthly_payment, 2),
        "total_payment": round(total_payment, 2),
        "total_interest": round(total_interest, 2),
    }


def calculate_installment_plans(price: float) -> list[dict]:
    """
    计算多种分期方案供用户选择
    
    Args:
        price: 车价(万元)
    
    Returns:
        不同首付比例和期限的方案列表
    """
    plans = []
    
    # 常见首付比例: 20%, 30%, 40%, 50%
    down_payment_ratios = [0.2, 0.3, 0.4, 0.5]
    
    # 常见贷款期限: 12, 24, 36, 48, 60个月
    loan_terms = [12, 24, 36, 48, 60]
    
    for ratio in down_payment_ratios:
        for term in loan_terms:
            plan = calculate_loan(price, ratio, term)
            plan["label"] = f"{int(ratio*100)}%首付 {int(term/12)}年"
            plans.append(plan)
    
    return plans


def calculate_insurance(car_price: float, is_new_car: bool = True) -> dict:
    """
    计算保险费用
    
    Args:
        car_price: 车价(万元)
        is_new_car: 是否新车
    
    Returns:
        包含各项保险费用的字典
    """
    # 交强险 (固定)
    compulsory_insurance = 950
    
    # 商业险估算
    # 车损险: 约车价的0.5%-0.8%
    car_damage_rate = 0.006 if is_new_car else 0.005
    car_damage = car_price * 10000 * car_damage_rate
    
    # 第三者责任险 (100万保额)
    third_party = 1800
    
    # 车上人员险 (5座 * 1万/座)
    passenger = 100 * 5
    
    # 不计免赔
    deductible = (car_damage + third_party) * 0.15
    
    # 其他附加险
    additional = 500
    
    total = compulsory_insurance + car_damage + third_party + passenger + deductible + additional
    
    return {
        "compulsory_insurance": round(compulsory_insurance, 2),
        "car_damage": round(car_damage, 2),
        "third_party": round(third_party, 2),
        "passenger": round(passenger, 2),
        "deductible": round(deductible, 2),
        "additional": round(additional, 2),
        "total": round(total, 2),
    }


def calculate_maintenance_cost(years: int = 5) -> dict:
    """
    计算养车成本
    
    Args:
        years: 使用年限
    
    Returns:
        包含各项养车成本的字典
    """
    # 保养费用 (每年约3000-5000元)
    annual_maintenance = 4000
    
    # 燃油费用 (每年约15000公里 * 6元/升 * 油耗8L/100km)
    annual_fuel = (15000 / 100) * 8 * 6
    
    # 停车费 (每月300元)
    annual_parking = 300 * 12
    
    # 洗车费 (每月50元)
    annual_wash = 50 * 12
    
    # 违章罚款 (每年约500元)
    annual_fine = 500
    
    # 其他费用
    annual_other = 1000
    
    annual_total = annual_maintenance + annual_fuel + annual_parking + annual_wash + annual_fine + annual_other
    
    return {
        "annual_maintenance": round(annual_maintenance, 2),
        "annual_fuel": round(annual_fuel, 2),
        "annual_parking": round(annual_parking, 2),
        "annual_wash": round(annual_wash, 2),
        "annual_fine": round(annual_fine, 2),
        "annual_other": round(annual_other, 2),
        "annual_total": round(annual_total, 2),
        "total_for_years": round(annual_total * years, 2),
        "years": years,
    }


def calculate_depreciation(price: float, years: int = 5) -> dict:
    """
    计算车辆折旧
    
    Args:
        price: 车价(万元)
        years: 使用年限
    
    Returns:
        包含每年折旧后价值的字典
    """
    # 新车前3年折旧较快，之后趋于稳定
    # 第一年: 15-20%, 第二年: 10-15%, 第三年: 10%, 之后每年约5%
    
    values = []
    current_value = price
    
    for year in range(1, years + 1):
        if year == 1:
            depreciation_rate = 0.18
        elif year == 2:
            depreciation_rate = 0.12
        elif year == 3:
            depreciation_rate = 0.10
        else:
            depreciation_rate = 0.06
        
        current_value *= (1 - depreciation_rate)
        values.append({
            "year": year,
            "value": round(current_value, 2),
            "depreciation_rate": depreciation_rate,
            "depreciation_amount": round(price - current_value, 2),
        })
    
    return {
        "original_price": price,
        "final_value": round(current_value, 2),
        "total_depreciation": round(price - current_value, 2),
        "annual_values": values,
    }


def get_finance_summary(car_price: float, down_payment_ratio: float = 0.3, loan_term: int = 36) -> dict:
    """
    获取完整的购车财务分析
    
    Args:
        car_price: 车价(万元)
        down_payment_ratio: 首付比例
        loan_term: 贷款期限(月)
    
    Returns:
        包含贷款、保险、折旧等完整信息的字典
    """
    loan_info = calculate_loan(car_price, down_payment_ratio, loan_term)
    insurance_info = calculate_insurance(car_price)
    maintenance_info = calculate_maintenance_cost(5)
    depreciation_info = calculate_depreciation(car_price, 5)
    
    return {
        "car_price": car_price,
        "loan": loan_info,
        "insurance": insurance_info,
        "maintenance": maintenance_info,
        "depreciation": depreciation_info,
        "total_initial_payment": round(loan_info["down_payment"] * 10000 + insurance_info["total"], 2),
        "monthly_cost": round(loan_info["monthly_payment"] * 10000 / loan_term + maintenance_info["annual_total"] / 12, 2),
    }
