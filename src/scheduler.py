import schedule
import time
from src.main import main

def daily_job():
    print("启动每日涨停预测任务...")
    main(mode='predict')
    
# 每个交易日15:05运行
schedule.every().monday.tofriday().at("15:05").do(daily_job)

while True:
    schedule.run_pending()
    time.sleep(60)