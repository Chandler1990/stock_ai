import pandas as pd
import pandas_ta as ta
from config.settings import Config

class FeatureEngineer:
    @staticmethod
    def calculate_technical_features(df):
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
        
        return df.dropna().reset_index(drop=True)