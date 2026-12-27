import argparse
import pandas as pd
import logging
import os
import pdb  # 导入pdb模块
from datetime import datetime
from data.loader import DataLoader
from features.engineering import FeatureEngineer
from ml.model import StockModel
from strategy.backtest import BacktestEngine
from config.settings import Config

# 配置日志记录
log_dir = "logs"
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, f"main_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

logging.basicConfig(
    level=logging.INFO,  # 调低日志级别到 DEBUG
    format='%(asctime)s - %(levellevel)s - %(message)s',  # 修正拼写错误
    handlers=[
        logging.FileHandler(log_file, mode='w'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('main')

def main():
    parser = argparse.ArgumentParser(description="A股涨停预测系统")
    parser.add_argument('--mode', choices=['train', 'predict', 'backtest'], required=True)
    parser.add_argument('--start', help="开始日期 (YYYYMMDD)")
    parser.add_argument('--end', help="结束日期 (YYYYMMDD)")
    args = parser.parse_args()

    # 数据准备
    loader = DataLoader()
    engineer = FeatureEngineer()
    
    if args.mode == 'train':
        logger.info("开始训练模式...")
        print("开始训练模式...")
        df = loader.load_history(args.start, args.end)
        
        # 打印调试信息
        print("加载的历史数据：")
        print(df.head())
        
        #pdb.set_trace()  # 在此处设置断点
        featured_data = engineer.calculate_technical_features(df)
        model = StockModel()
        X = featured_data[model.features]
        y = featured_data['target']
        model.train(X, y)
        logger.info("训练完成")
        print("训练完成")
        
    elif args.mode == 'predict':
        logger.info("开始预测模式...")
        print("开始预测模式...")
        realtime_data = loader.load_realtime()       
        
        # 打印列名以检查是否包含 'volume' 列
        print(realtime_data.columns)
        logger.info(realtime_data.columns)
        
        #pdb.set_trace()  # 在此处设置断点
        featured_data = engineer.calculate_technical_features(realtime_data)
        
        # 去重
        featured_data = featured_data.drop_duplicates(subset=['symbol', 'trade_date'])
        
        model = StockModel()
        X = featured_data[model.features]
        featured_data['predict_prob'] = model.predict(X)
        
        logger.info("涨停概率预测结果：")
        print("涨停概率预测结果：")
        logger.info(featured_data[['symbol', 'name', 'predict_prob']]
                     .sort_values('predict_prob', ascending=False)
                     .head(10))
        print(featured_data[['symbol', 'name', 'predict_prob']]
              .sort_values('predict_prob', ascending=False)
              .head(10))
        logger.info("预测完成")
        print("预测完成")
        
    elif args.mode == 'backtest':
        logger.info("开始回测模式...")
        print("开始回测模式...")
        df = loader.load_history(args.start, args.end)
        
        # 打印调试信息
        print("加载的历史数据：")
        print(df.head())
        
        #pdb.set_trace()  # 在此处设置断点
        featured_data = engineer.calculate_technical_features(df)
        
        # 去重
        featured_data = featured_data.drop_duplicates(subset=['symbol', 'trade_date'])
        
        model = StockModel()
        X = featured_data[model.features]
        featured_data['predict_prob'] = model.predict(X)
        
        engine = BacktestEngine()
        # 示例策略：预测概率大于0.7时买入
        for _, row in featured_data.iterrows():
            if row['predict_prob'] > 0.7:
                engine.execute_order(row['symbol'], row['close'], 'buy')
        
        report = engine.generate_report()
        logger.info(report.tail())
        print(report.tail())
        logger.info("回测完成")
        print("回测完成")

if __name__ == "__main__":
    main()