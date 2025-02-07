import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

class Config:
    # 数据配置
    DATA_PATH = BASE_DIR / "data"
    RAW_DATA = DATA_PATH / "raw"
    PROCESSED_DATA = DATA_PATH / "processed"
    
    # Tushare配置
    TUSHARE_TOKEN = os.getenv("TUSHARE_TOKEN", "1c1333497eab866b5c1324a89c0bc091ab5b3768e9dab7569c61c385")
    
    # 模型配置
    MODEL_PARAMS = {
        'n_estimators': 200,
        'learning_rate': 0.05,
        'max_depth': 5,
        'random_state': 42
    }
    
    # 回测配置
    BACKTEST = {
        'initial_capital': 1000000,
        'commission_rate': 0.0003,
        'stamp_duty_rate': 0.001,
        'max_position_ratio': 0.2
    }