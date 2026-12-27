import pandas as pd
import pandas_ta as ta
from config.settings import Config

class FeatureEngineer:
    @staticmethod
    def calculate_technical_features(df):
        # 确保 df 是副本而不是视图
        df = df.copy()
        
        # 量价特征
        df['volume_ma5'] = df['volume'].rolling(5).mean()
        df['volume_ratio'] = df['volume'] / df['volume_ma5']
        
        # MACD特征
        macd = ta.macd(df['close'], fast=12, slow=26, signal=9)
        df = pd.concat([df, macd], axis=1)
        
        # 压力支撑特征
        df['high_20'] = df['high'].rolling(20).max()
        df['low_20'] = df['low'].rolling(20).min()
        df['pressure_break'] = (df['close'] > df['high_20']).astype(int)
        
        # 资金流特征
        df['funds_ratio'] = df['buy_lg_vol'] / (df['volume'] + 1e-5)
        
        # 目标变量（次日是否涨停）
        df['target'] = (df['close'].shift(-1) >= df['high'].shift(-1) * 0.99).astype(int)
           
        # 确保包含所有必要的列
        required_columns = ['pct_chg', 'turnover']
        for col in required_columns:
            if col not in df.columns:
                df[col] = 0
        
        # 去重
        df = df.drop_duplicates(subset=['symbol', 'trade_date'])
        
        # 检查特征工程结果
        if df.empty:
            raise ValueError("特征工程结果为空，请检查数据处理流程。")
        
        # 打印调试信息
        print("特征工程结果：")
        print(df.head())
        
        return df.dropna().reset_index(drop=True)