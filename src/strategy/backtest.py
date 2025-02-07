import pandas as pd
from config.settings import Config

class BacktestEngine:
    def __init__(self):
        self.initial_capital = Config.BACKTEST['initial_capital']
        self.positions = {}
        self.cash = self.initial_capital
        self.portfolio = []
        
    def execute_order(self, symbol, price, signal):
        max_position = self.initial_capital * Config.BACKTEST['max_position_ratio']
        
        if signal == 'buy' and self.cash >= max_position:
            shares = max_position / price
            self.positions[symbol] = shares
            self.cash -= max_position
            self._record_transaction(symbol, 'buy', price, shares)
            
        elif signal == 'sell' and symbol in self.positions:
            sell_value = self.positions[symbol] * price
            self.cash += sell_value * (1 - Config.BACKTEST['commission_rate'])
            del self.positions[symbol]
            self._record_transaction(symbol, 'sell', price, sell_value)
    
    def _record_transaction(self, symbol, action, price, amount):
        self.portfolio.append({
            'date': pd.Timestamp.now(),
            'symbol': symbol,
            'action': action,
            'price': price,
            'amount': abs(amount),
            'cash': self.cash,
            'positions': self.positions.copy()
        })
    
    def generate_report(self):
        df = pd.DataFrame(self.portfolio)
        df['portfolio_value'] = df['cash'] + df['positions'].apply(
            lambda x: sum([v * df.loc[k, 'price'] for k, v in x.items()])
        )
        return df