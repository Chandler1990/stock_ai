class AutoTradeStrategy:
    def __init__(self):
        self.positions = {}
        
    def execute(self, symbol, current_price):
        if symbol not in self.positions:
            return
            
        cost = self.positions[symbol]['cost']
        # 止损逻辑
        if current_price < cost * 0.97:
            self.sell(symbol, current_price, "触发止损")
        # 止盈逻辑
        elif current_price > cost * 1.05 and current_price < cost * 1.098:
            self.sell(symbol, current_price, "移动止盈")
        elif current_price >= cost * 1.098:
            self.hold(symbol, "涨停持有")

    def sell(self, symbol, price, reason):
        print(f"卖出 {symbol} @ {price}, 原因: {reason}")
        del self.positions[symbol]
    
    def hold(self, symbol, reason):
        print(f"持有 {symbol}, 状态: {reason}")