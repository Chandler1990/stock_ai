import websocket
import json

class RealTimePush:
    def __init__(self, symbols):
        self.ws_url = "wss://api.someprovider.com/realtime"
        self.symbols = symbols
        
    def on_message(self, ws, message):
        data = json.loads(message)
        if data['event'] == 'limit_up':
            print(f"涨停预警: {data['symbol']} 封单量 {data['vol']}手")
            
    def start(self):
        ws = websocket.WebSocketApp(self.ws_url,
                                  on_message=self.on_message)
        # 订阅股票列表
        ws.send(json.dumps({"action": "subscribe", "symbols": self.symbols}))
        ws.run_forever()