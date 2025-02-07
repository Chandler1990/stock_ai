import requests

class WechatNotifier:
    def __init__(self, webhook_url):
        self.webhook = webhook_url
        
    def send_limit_up_alert(self, symbol, reason):
        msg = {
            "msgtype": "markdown",
            "markdown": {
                "content": f"**涨停预警**\n>股票代码: {symbol}\n>触发条件: {reason}"
            }
        }
        requests.post(self.webhook, json=msg)