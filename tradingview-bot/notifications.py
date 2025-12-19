"""
Notifications Module
====================
Sends alerts via Discord, Telegram, and desktop notifications.
"""

import requests
import json
from typing import Optional
from datetime import datetime
from dataclasses import dataclass
import yaml

try:
    from plyer import notification as desktop_notification
    PLYER_AVAILABLE = True
except ImportError:
    PLYER_AVAILABLE = False


@dataclass
class TradeAlert:
    """Trade alert data structure"""
    symbol: str
    signal: str
    confidence: float
    entry_price: float
    stop_loss: float
    take_profit: float
    timeframe: str
    notes: list = None


class NotificationManager:
    """Manages all notification channels"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config = self._load_config(config_path)
        self.discord_webhook = self.config.get("discord", {}).get("webhook_url", "")
        self.telegram_token = self.config.get("telegram", {}).get("bot_token", "")
        self.telegram_chat_id = self.config.get("telegram", {}).get("chat_id", "")
    
    def _load_config(self, path: str) -> dict:
        try:
            with open(path, 'r') as f:
                config = yaml.safe_load(f)
                return config.get("notifications", {})
        except:
            return {}
    
    def send_trade_alert(self, alert: TradeAlert):
        """Send trade alert to all enabled channels"""
        if self.config.get("discord", {}).get("enabled"):
            self.send_discord(alert)
        
        if self.config.get("telegram", {}).get("enabled"):
            self.send_telegram(alert)
        
        if self.config.get("desktop", {}).get("enabled"):
            self.send_desktop(alert)
    
    def send_discord(self, alert: TradeAlert):
        """Send Discord webhook notification"""
        if not self.discord_webhook:
            return
        
        # Color based on signal
        if "BUY" in alert.signal:
            color = 0x00FF00  # Green
            emoji = "🟢"
        elif "SELL" in alert.signal:
            color = 0xFF0000  # Red
            emoji = "🔴"
        else:
            color = 0x808080  # Gray
            emoji = "⚪"
        
        embed = {
            "title": f"{emoji} {alert.signal} Signal - {alert.symbol}",
            "color": color,
            "fields": [
                {"name": "💰 Entry Price", "value": f"${alert.entry_price:,.2f}", "inline": True},
                {"name": "🛑 Stop Loss", "value": f"${alert.stop_loss:,.2f}", "inline": True},
                {"name": "🎯 Take Profit", "value": f"${alert.take_profit:,.2f}", "inline": True},
                {"name": "📊 Confidence", "value": f"{alert.confidence:.1f}%", "inline": True},
                {"name": "⏱️ Timeframe", "value": alert.timeframe, "inline": True},
            ],
            "footer": {"text": f"TradingView Bot • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"}
        }
        
        if alert.notes:
            embed["fields"].append({
                "name": "📝 Notes",
                "value": "\n".join(f"• {n}" for n in alert.notes[:3]),
                "inline": False
            })
        
        payload = {
            "embeds": [embed]
        }
        
        try:
            response = requests.post(self.discord_webhook, json=payload, timeout=10)
            response.raise_for_status()
            print(f"✅ Discord notification sent")
        except Exception as e:
            print(f"❌ Discord notification failed: {e}")
    
    def send_telegram(self, alert: TradeAlert):
        """Send Telegram notification"""
        if not self.telegram_token or not self.telegram_chat_id:
            return
        
        emoji = "🟢" if "BUY" in alert.signal else "🔴" if "SELL" in alert.signal else "⚪"
        
        message = f"""
{emoji} *{alert.signal} Signal*

*Symbol:* `{alert.symbol}`
*Timeframe:* {alert.timeframe}
*Confidence:* {alert.confidence:.1f}%

💰 *Entry:* ${alert.entry_price:,.2f}
🛑 *Stop Loss:* ${alert.stop_loss:,.2f}
🎯 *Take Profit:* ${alert.take_profit:,.2f}
"""
        
        if alert.notes:
            message += "\n📝 *Notes:*\n"
            for note in alert.notes[:3]:
                message += f"• {note}\n"
        
        url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
        payload = {
            "chat_id": self.telegram_chat_id,
            "text": message,
            "parse_mode": "Markdown"
        }
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            print(f"✅ Telegram notification sent")
        except Exception as e:
            print(f"❌ Telegram notification failed: {e}")
    
    def send_desktop(self, alert: TradeAlert):
        """Send desktop notification"""
        if not PLYER_AVAILABLE:
            return
        
        emoji = "🟢" if "BUY" in alert.signal else "🔴" if "SELL" in alert.signal else "⚪"
        
        try:
            desktop_notification.notify(
                title=f"{emoji} {alert.signal} - {alert.symbol}",
                message=f"Entry: ${alert.entry_price:,.2f}\nConfidence: {alert.confidence:.1f}%",
                timeout=10
            )
            print(f"✅ Desktop notification sent")
        except Exception as e:
            print(f"❌ Desktop notification failed: {e}")


# Quick test
if __name__ == "__main__":
    nm = NotificationManager()
    
    test_alert = TradeAlert(
        symbol="BTCUSDT",
        signal="STRONG_BUY",
        confidence=85.5,
        entry_price=42000,
        stop_loss=41200,
        take_profit=43600,
        timeframe="1H",
        notes=["RSI oversold at 28", "MACD bullish crossover", "Volume spike detected"]
    )
    
    print("Testing notifications...")
    nm.send_desktop(test_alert)
    print("Done!")
