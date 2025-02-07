def get_dragon_tiger_data(self, days=3):
    """获取最近N日龙虎榜数据"""
    trade_dates = self.pro.trade_cal(exchange='SSE', is_open=1, 
                                   end_date=datetime.now().strftime("%Y%m%d"))['cal_date'][-days:]
    lhb_data = []
    for date in trade_dates:
        lhb = self.pro.top_list(trade_date=date)
        lhb_data.append(lhb)
    return pd.concat(lhb_data)

def get_realtime_data(self):
    # 原有代码...
    
    # 添加龙虎榜标记
    lhb = self.get_dragon_tiger_data()
    df['is_lhb'] = df['symbol'].isin(lhb['ts_code'])
    return df