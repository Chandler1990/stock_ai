import akshare as ak
import pandas as pd
import os
import logging
from datetime import datetime, timedelta
from tqdm import tqdm

# 配置日志记录
log_dir = "logs"
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, f"data_loader_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

logging.basicConfig(
    level=logging.INFO,  # 调低日志级别到 INFO
    format='%(asctime)s - %(levelname)s - %(message)s',  # 修正拼写错误
    handlers=[
        logging.FileHandler(log_file, mode='w'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('data_loader')

class DataLoader:
    def __init__(self):
        pass
        
    def load_realtime(self):
        """获取实时行情数据"""
        try:
            print("开始获取实时行情数据...")
            logger.info("开始获取实时行情数据...")
            
            # 文件路径
            file_path = "data/processed/realtime_data.csv"
            
            # 如果文件存在，直接加载
            if os.path.exists(file_path):
                print(f"加载缓存的实时行情数据 from {file_path}")
                logger.info(f"加载缓存的实时行情数据 from {file_path}")
                return pd.read_csv(file_path)
            
            # 使用AKShare获取基础数据
            df = ak.stock_zh_a_spot_em().rename(columns={
                '代码': 'symbol',
                '名称': 'name',
                '最新价': 'close',
                '涨跌幅': 'pct_chg',
                '成交量': 'volume',
                '换手率': 'turnover',
                '市盈率-动态': 'pe',
                '最高': 'high',
                '最低': 'low',
                '今开': 'open',
                '昨收': 'prev_close'
            })
            print("基础数据获取完成")
            logger.info("基础数据获取完成")
            
            # 确保 'symbol' 列为字符串类型
            df['symbol'] = df['symbol'].astype(str).str.zfill(6)
            
            # 获取所有股票代码和名称
            symbols = df['symbol'].tolist()
            names = df['name'].tolist()
            
            # 初始化资金流数据框
            money_flow_list = []
            
            # 循环获取每个股票的资金流数据
            total_symbols = len(symbols)
            for idx, (symbol, name) in enumerate(zip(symbols, names), start=1):
                try:
                    # 根据股票代码前缀确定市场参数
                    if symbol.startswith('6'):
                        market = 'sh'
                    elif symbol.startswith('0') or symbol.startswith('3'):
                        market = 'sz'
                    elif symbol.startswith('4') or symbol.startswith('8'):
                        market = 'bj'
                    else:
                        market = 'sh'  # 默认市场
                    
                    print(f"获取资金流数据 for symbol: {symbol}, name: {name}, market: {market} ({idx}/{total_symbols})")
                    logger.info(f"获取资金流数据 for symbol: {symbol}, name: {name}, market: {market} ({idx}/{total_symbols})")
                    money_flow = ak.stock_individual_fund_flow(stock=symbol, market=market)
                    if money_flow is not None and not money_flow.empty:
                        if '大单净流入-净额' in money_flow.columns:
                            money_flow_cleaned = money_flow[['日期', '大单净流入-净额']].copy()  # 获取等效字段
                            money_flow_cleaned['symbol'] = symbol  # 添加symbol列
                            money_flow_cleaned.rename(columns={
                                '日期': 'trade_date',
                                '大单净流入-净额': 'buy_lg_vol'  # 对应原字段名
                            }, inplace=True)
                            money_flow_list.append(money_flow_cleaned)
                        else:
                            print(f"资金流数据中缺少 '大单净流入-净额' 列 for symbol: {symbol}, name: {name}")
                            logger.warning(f"资金流数据中缺少 '大单净流入-净额' 列 for symbol: {symbol}, name: {name}")
                    else:
                        print(f"资金流数据为空 for symbol: {symbol}, name: {name}")
                        logger.warning(f"资金流数据为空 for symbol: {symbol}, name: {name}")
                except Exception as e:
                    print(f"获取资金流数据失败: {str(e)} for symbol: {symbol}, name: {name}")
                    logger.error(f"获取资金流数据失败: {str(e)} for symbol: {symbol}, name: {name}")
            
            # 合并所有资金流数据
            if money_flow_list:
                money_flow_df = pd.concat(money_flow_list, ignore_index=True)
                # 确保 'symbol' 列为字符串类型
                money_flow_df['symbol'] = money_flow_df['symbol'].astype(str).str.zfill(6)
                # 合并到原始DataFrame
                df = df.merge(money_flow_df, on='symbol', how='left')
                # 保存到文件
                df.to_csv(file_path, index=False)
                print(f"合并后的实时行情数据保存到 {file_path}")
                logger.info(f"合并后的实时行情数据保存到 {file_path}")
            else:
                print("未能获取任何资金流数据")
                logger.warning("未能获取任何资金流数据")
            
            print("资金流数据合并完成")
            logger.info("资金流数据合并完成")
            
            return df
        except Exception as e:
            print(f"实时数据获取失败: {str(e)}")
            logger.error(f"实时数据获取失败: {str(e)}")
            return pd.DataFrame()

    def load_history(self, start_date, end_date):
        """获取历史数据"""
        try:
            print(f"开始获取历史数据 from {start_date} to {end_date}...")
            logger.info(f"开始获取历史数据 from {start_date} to {end_date}...")
            
            # 文件路径
            file_path = f"data/processed/history_data_{start_date}_{end_date}.csv"
            
            # 如果文件存在，加载历史数据
            if os.path.exists(file_path):
                print(f"加载缓存的历史数据 from {file_path}")
                logger.info(f"加载缓存的历史数据 from {file_path}")
                df = pd.read_csv(file_path)
            else:
                # 获取所有A股的历史数据
                stock_list = ak.stock_zh_a_spot_em()['代码'].tolist()
                all_data = []
                for stock in tqdm(stock_list, desc="下载历史数据"):
                    df = ak.stock_zh_a_hist(symbol=stock, period="daily", start_date=start_date, end_date=end_date, adjust="qfq")
                    df['symbol'] = stock
                    all_data.append(df)
                
                df = pd.concat(all_data, ignore_index=True)
                df.rename(columns={
                    '成交量': 'volume',
                    '日期': 'trade_date',
                    '开盘': 'open',
                    '最高': 'high',
                    '最低': 'low',
                    '收盘': 'close',
                    '涨跌幅': 'pct_chg',
                    '换手率': 'turnover'
                }, inplace=True)
                
                # 保存历史数据到文件
                df.to_csv(file_path, index=False)
                print(f"历史数据保存到 {file_path}")
                logger.info(f"历史数据保存到 {file_path}")
            
            # 获取大单净流入-净额数据
            moneyflow_df = self.get_moneyflow_data(df['symbol'].unique(), start_date, end_date)
            
            if moneyflow_df is None or moneyflow_df.empty:
                print("未能获取任何资金流数据")
                logger.warning("未能获取任何资金流数据")
                return df
            
            # 确保 'symbol' 列为字符串类型
            moneyflow_df['symbol'] = moneyflow_df['symbol'].astype(str).str.zfill(6)
            df['symbol'] = df['symbol'].astype(str).str.zfill(6)
            
            # 合并数据时处理重复列
            df = df.merge(moneyflow_df, on=['symbol', 'trade_date'], how='left', suffixes=('', '_duplicate'))
            df.drop([col for col in df.columns if 'duplicate' in col], axis=1, inplace=True)
            
            # 确保包含所有必要的列
            required_columns = ['volume', 'buy_lg_vol']
            for col in required_columns:
                if col not in df.columns:
                    df[col] = 0
            
            # 保存合并后的完整数据到文件
            df.to_csv(file_path, index=False)
            print(f"合并后的历史数据保存到 {file_path}")
            logger.info(f"合并后的历史数据保存到 {file_path}")
            
            print("历史数据获取完成")
            logger.info("历史数据获取完成")
            return df.sort_values('trade_date')
        except Exception as e:
            print(f"历史数据获取失败: {str(e)}")
            logger.error(f"历史数据获取失败: {str(e)}")
            return pd.DataFrame()
    
    def get_moneyflow_data(self, symbols, start_date, end_date):
        """获取大单净流入-净额数据"""
        moneyflow_df = pd.DataFrame()
        file_path = f"data/processed/moneyflow_data_{start_date}_{end_date}.csv"
        
        # 如果文件存在，直接加载
        if os.path.exists(file_path):
            print(f"加载缓存的资金流数据 from {file_path}")
            logger.info(f"加载缓存的资金流数据 from {file_path}")
            return pd.read_csv(file_path)
        
        for symbol in tqdm(symbols, desc="下载资金流数据"):
            try:
                symbol = str(symbol).zfill(6)  # 确保 symbol 是字符串类型并补全前面的零
                # 根据股票代码前缀确定市场参数
                if symbol.startswith('6'):
                    market = 'sh'
                elif symbol.startswith('0') or symbol.startswith('3'):
                    market = 'sz'
                elif symbol.startswith('4') or symbol.startswith('8'):
                    market = 'bj'
                else:
                    market = 'sh'  # 默认市场
                
                moneyflow = ak.stock_individual_fund_flow(stock=symbol, market=market)
                if moneyflow is not None and not moneyflow.empty:
                    if '日期' in moneyflow.columns and '大单净流入-净额' in moneyflow.columns:
                        moneyflow = moneyflow[['日期', '大单净流入-净额']].rename(columns={'日期': 'trade_date', '大单净流入-净额': 'buy_lg_vol'})
                        moneyflow['symbol'] = symbol
                        moneyflow_df = pd.concat([moneyflow_df, moneyflow], ignore_index=True)
                    else:
                        print(f"资金流数据中缺少 '日期' 或 '大单净流入-净额' 列 for symbol: {symbol}")
                        logger.warning(f"资金流数据中缺少 '日期' 或 '大单净流入-净额' 列 for symbol: {symbol}")
                else:
                    print(f"资金流数据为空 for symbol: {symbol}")
                    logger.warning(f"资金流数据为空 for symbol: {symbol}")
            except Exception as e:
                print(f"获取资金流数据失败: {str(e)} for symbol: {symbol}")
                logger.error(f"获取资金流数据失败: {str(e)} for symbol: {symbol}")
        
        # 保存资金流数据到文件
        moneyflow_df.to_csv(file_path, index=False)
        print(f"资金流数据保存到 {file_path}")
        logger.info(f"资金流数据保存到 {file_path}")
        
        return moneyflow_df