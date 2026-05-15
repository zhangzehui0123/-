import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
import joblib
import json
import os
import re

class UsedCarPricePredictor:
    def __init__(self):
        self.model = None
        self.preprocessor = None
        self.feature_names = []
        self.model_path = os.path.join(os.path.dirname(__file__), '..', '..', 'models', 'used_car_price_model.pkl')
        
    def load_data(self, file_path):
        """加载二手车数据"""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return pd.DataFrame(data)
    
    def preprocess_data(self, df):
        """数据预处理"""
        # 提取价格数字
        df['price_num'] = df['price'].apply(self._extract_price)
        
        # 提取年份数字
        df['year_num'] = df['year'].apply(self._extract_year)
        
        # 提取里程数字
        df['mileage_num'] = df['mileage'].apply(self._extract_mileage)
        
        # 从标题中提取品牌和车型
        df[['brand', 'model']] = df['title'].apply(lambda x: pd.Series(self._parse_title(x)))
        
        # 计算车龄
        current_year = pd.Timestamp.now().year
        df['car_age'] = current_year - df['year_num']
        
        # 计算年均里程
        df['annual_mileage'] = df['mileage_num'] / df['car_age']
        df['annual_mileage'] = df['annual_mileage'].fillna(df['annual_mileage'].mean())
        
        return df.dropna(subset=['price_num', 'year_num', 'mileage_num'])
    
    def _extract_price(self, price_str):
        """从价格字符串中提取数字"""
        if not price_str:
            return np.nan
        match = re.search(r'(\d+(?:\.\d+)?)', str(price_str))
        return float(match.group(1)) if match else np.nan
    
    def _extract_year(self, year_str):
        """从年份字符串中提取数字"""
        if not year_str:
            return np.nan
        match = re.search(r'(\d{4})', str(year_str))
        return int(match.group(1)) if match else np.nan
    
    def _extract_mileage(self, mileage_str):
        """从里程字符串中提取数字（万公里）"""
        if not mileage_str:
            return np.nan
        match = re.search(r'(\d+(?:\.\d+)?)', str(mileage_str))
        if match:
            val = float(match.group(1))
            # 判断单位，如果是公里则转换为万公里
            if '公里' in str(mileage_str) and val > 10000:
                val = val / 10000
            return val
        return np.nan
    
    def _parse_title(self, title):
        """从标题中解析品牌和车型"""
        if not title:
            return '', ''
        
        # 常见品牌列表
        brands = ['奔驰', '宝马', '奥迪', '大众', '丰田', '本田', '日产', '别克', 
                  '雪佛兰', '福特', '现代', '起亚', '马自达', '斯巴鲁', '雷克萨斯',
                  '凯迪拉克', '沃尔沃', '路虎', '保时捷', '比亚迪', '特斯拉',
                  '蔚来', '小鹏', '理想', '问界', '小米', '长安', '吉利', '哈弗',
                  '奇瑞', '荣威', '名爵', '传祺', '领克', '魏牌', '腾势', '极氪']
        
        brand = ''
        model = title
        
        for b in brands:
            if b in title:
                brand = b
                model = title.replace(b, '').strip()
                break
        
        return brand, model
    
    def train_model(self, df):
        """训练价格预测模型"""
        # 特征选择
        numeric_features = ['year_num', 'mileage_num', 'car_age', 'annual_mileage']
        categorical_features = ['brand', 'city']
        
        # 预处理管道
        self.preprocessor = ColumnTransformer(
            transformers=[
                ('num', StandardScaler(), numeric_features),
                ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
            ])
        
        # 模型管道
        self.model = Pipeline(steps=[
            ('preprocessor', self.preprocessor),
            ('regressor', GradientBoostingRegressor(
                n_estimators=200,
                max_depth=8,
                learning_rate=0.1,
                random_state=42
            ))
        ])
        
        # 划分训练集和测试集
        X = df[numeric_features + categorical_features]
        y = df['price_num']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # 训练模型
        self.model.fit(X_train, y_train)
        
        # 评估
        y_pred = self.model.predict(X_test)
        print(f"MAE: {mean_absolute_error(y_test, y_pred):.2f}")
        print(f"MSE: {mean_squared_error(y_test, y_pred):.2f}")
        print(f"R2: {r2_score(y_test, y_pred):.2f}")
        
        # 获取特征名称
        self.feature_names = numeric_features + \
            list(self.preprocessor.named_transformers_['cat'].get_feature_names_out(categorical_features))
        
        return X_train, X_test, y_train, y_test
    
    def predict_price(self, features):
        """预测二手车价格"""
        if not self.model:
            raise ValueError("模型尚未训练或加载")
        
        df = pd.DataFrame([features])
        return self.model.predict(df)[0]
    
    def predict_price_detailed(self, brand, model, year, mileage, city='beijing'):
        """详细预测接口"""
        current_year = pd.Timestamp.now().year
        car_age = current_year - int(year)
        mileage_num = float(mileage)
        annual_mileage = mileage_num / car_age if car_age > 0 else 1.5
        
        features = {
            'year_num': int(year),
            'mileage_num': mileage_num,
            'car_age': car_age,
            'annual_mileage': annual_mileage,
            'brand': brand,
            'city': city
        }
        
        predicted_price = self.predict_price(features)
        
        return {
            'predicted_price': round(predicted_price, 2),
            'features': features,
            'confidence': self._estimate_confidence(features)
        }
    
    def _estimate_confidence(self, features):
        """估算预测置信度"""
        # 根据数据覆盖率估算置信度
        confidence = 0.7
        
        # 如果品牌常见，置信度更高
        common_brands = ['奔驰', '宝马', '奥迪', '大众', '丰田', '本田', '日产']
        if features.get('brand') in common_brands:
            confidence += 0.15
        
        # 如果车龄适中，置信度更高
        if 3 <= features.get('car_age', 0) <= 8:
            confidence += 0.1
        
        # 如果里程适中，置信度更高
        if 3 <= features.get('mileage_num', 0) <= 10:
            confidence += 0.05
        
        return min(confidence, 0.95)
    
    def save_model(self):
        """保存模型"""
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump({
            'model': self.model,
            'preprocessor': self.preprocessor,
            'feature_names': self.feature_names
        }, self.model_path)
        print(f"模型已保存到 {self.model_path}")
    
    def load_model(self):
        """加载模型"""
        if os.path.exists(self.model_path):
            data = joblib.load(self.model_path)
            self.model = data['model']
            self.preprocessor = data['preprocessor']
            self.feature_names = data['feature_names']
            return True
        return False
    
    def train_and_save(self, data_path):
        """训练并保存模型"""
        df = self.load_data(data_path)
        df = self.preprocess_data(df)
        self.train_model(df)
        self.save_model()
        return df
    
    def analyze_price_trend(self, brand, model):
        """分析车型价格趋势"""
        # 模拟价格趋势数据
        years = [2018, 2019, 2020, 2021, 2022, 2023, 2024]
        depreciation_rates = [0.15, 0.13, 0.11, 0.10, 0.09, 0.08, 0.07]
        
        trend_data = []
        current_price = 20.0  # 假设新车价格
        for year, rate in zip(years, depreciation_rates):
            current_price *= (1 - rate)
            trend_data.append({
                'year': year,
                'price': round(current_price, 2),
                'depreciation_rate': rate
            })
        
        return {
            'brand': brand,
            'model': model,
            'trend': trend_data,
            'analysis': f"{brand}{model}的年均折旧率约为{sum(depreciation_rates)/len(depreciation_rates)*100:.1f}%，随着车龄增长折旧率逐渐降低"
        }

if __name__ == '__main__':
    predictor = UsedCarPricePredictor()
    
    # 训练模型
    data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'processed', 'used_car_data.json')
    if os.path.exists(data_path):
        df = predictor.train_and_save(data_path)
        print(f"训练完成，使用了 {len(df)} 条数据")
        
        # 测试预测
        result = predictor.predict_price_detailed('丰田', '凯美瑞', '2020', '5.5', 'beijing')
        print(f"预测结果: {result}")
    else:
        print("数据文件不存在，请先爬取数据")