# TradingView Analysis Bot with EO Clicker

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/Status-Educational-orange.svg" alt="Status">
</p>

A comprehensive trading bot that analyzes symbols using TradingView data and automatically executes trades using the EO Clicker system.

## 🎯 How YouTube Trading Bots Work

Those bots you see on YouTube analyzing TradingView charts typically work like this:

### 1. **Data Acquisition**
```
TradingView Scanner API → Bot fetches technical analysis data
                       → RSI, MACD, EMAs, Volume, etc.
                       → Same data you see on TradingView widgets
```

### 2. **Multi-Indicator Analysis**
```
The bot doesn't rely on single indicators!

RSI < 30        ─┐
MACD Bullish    ─┼─→ Confluence Check → HIGH CONFIDENCE SIGNAL
EMA Crossover   ─┤
Volume Spike    ─┘

Only when 3+ indicators agree does the bot signal.
```

### 3. **Auto-Execution (EO Clicker)**
```
Signal Generated → EO Clicker Activates
                → Moves mouse to BUY button coordinates
                → Clicks automatically
                → Trade executed in < 100ms
```

## 🚀 Quick Start

### Installation

```bash
# Clone or navigate to the bot directory
cd tradingview-bot

# Install dependencies
pip install -r requirements.txt

# Run the bot
python main_bot.py
```

### Basic Usage

```bash
# Run in simulation mode (default - safe)
python main_bot.py

# Interactive clicker calibration
python eo_clicker.py

# Test data fetching
python tradingview_data.py

# Test analysis engine
python analysis_engine.py
```

## 📁 Project Structure

```
tradingview-bot/
├── main_bot.py          # Main bot controller
├── tradingview_data.py  # TradingView API & WebSocket
├── analysis_engine.py   # Multi-indicator analysis
├── eo_clicker.py        # Auto-clicker system
├── config.yaml          # Bot configuration
├── requirements.txt     # Dependencies
└── README.md           # This file
```

## 🔧 Configuration

Edit `config.yaml` to customize:

```yaml
# Symbols to monitor
symbols:
  - symbol: "BTCUSDT"
    exchange: "BINANCE"
    timeframes: ["1m", "5m", "15m", "1h"]

# Analysis settings
analysis:
  indicators:
    rsi:
      enabled: true
      overbought: 70
      oversold: 30
    macd:
      enabled: true
    # ... more indicators

# EO Clicker settings
eo_clicker:
  enabled: true
  click_delay_ms: 100
  buy_button:
    x: 1200
    y: 650
```

## 🖱️ EO Clicker System

### What is EO Clicker?
**EO = "Execute Order"** - An auto-clicker that executes trades when signals fire.

### How to Calibrate

1. Run `python eo_clicker.py`
2. Select "1 - Calibrate positions"
3. Move your mouse to each button when prompted
4. Positions are saved to `positions_[platform].json`

### Calibration Example
```
Move mouse to: BUY/LONG button
→ Current position: (1200, 650)
✓ Recorded buy_button: (1200, 650)

Move mouse to: SELL/SHORT button
→ Current position: (1350, 650)
✓ Recorded sell_button: (1350, 650)
```

### Safety Features
- **F12** = Emergency stop
- **F11** = Toggle simulation/auto mode
- Rate limiting (max 10 clicks/minute)
- Cooldown between trades
- Mouse-to-corner failsafe (pyautogui)

## 📊 How the Analysis Works

### Signal Generation Flow

```
1. FETCH DATA
   └─→ TradingView Scanner API returns:
       • RSI: 28 (oversold)
       • MACD: Bullish crossover
       • Stochastic: 15 (oversold)
       • EMAs: Price above all EMAs
       • ADX: 35 (strong trend)

2. ANALYZE EACH INDICATOR
   └─→ RSI Signal: BUY (Strong) ─────────────┐
       MACD Signal: BUY (Moderate) ──────────┤
       Stochastic Signal: STRONG_BUY ────────┼─→ CONFLUENCE
       EMA Signal: BUY (Strong) ─────────────┤
       ADX Signal: Trending (confirms) ──────┘

3. CALCULATE CONFIDENCE
   └─→ Buy Score: 8.5
       Sell Score: 0
       Confidence: 85%
       
4. GENERATE SIGNAL
   └─→ STRONG_BUY @ $42,000
       Stop Loss: $41,200
       Take Profit 1: $42,800
       Take Profit 2: $43,600
       Risk:Reward = 1:2

5. EXECUTE (if confidence > threshold)
   └─→ EO Clicker clicks BUY button
```

### Indicator Weights
```python
indicator_weights = {
    "rsi": 1.5,           # High weight - reliable
    "macd": 1.5,          # High weight - trend indicator
    "ema_cross": 2.0,     # Very high - trend confirmation
    "bollinger": 1.0,     # Normal weight
    "stochastic": 1.0,    # Normal weight
    "volume": 1.0,        # Confirms moves
    "supertrend": 1.5,    # Trend indicator
    "support_resistance": 2.0,  # Key levels
}
```

## 🛡️ Safety & Risk Management

### Built-in Protections
- **Simulation Mode** - Default mode, logs but doesn't click
- **Semi-Auto Mode** - Asks for confirmation before each trade
- **Daily Trade Limit** - Configurable max trades per day
- **Signal Cooldown** - Prevents overtrading same symbol
- **Position Tracking** - Won't open duplicate positions

### Risk Settings
```yaml
risk:
  max_position_size: 1000
  stop_loss_percent: 2.0
  take_profit_percent: 4.0
  max_daily_trades: 20
  max_daily_loss: 500
```

## 🔌 TradingView API Details

### Scanner API Endpoint
```
POST https://scanner.tradingview.com/{market}/scan

Markets: crypto, america, forex, uk, japan, etc.
```

### Available Data
- All technical indicators (RSI, MACD, Stochastic, etc.)
- Moving averages (SMA, EMA, all periods)
- Pivot points
- Volume data
- Price data (OHLCV)
- TradingView's recommendations

### Example Request
```python
payload = {
    "symbols": {"tickers": ["BINANCE:BTCUSDT"]},
    "columns": ["RSI", "MACD.macd", "EMA20", "close", "volume"]
}
response = requests.post(url, json=payload)
```

## 📱 Notifications (Optional)

Configure Discord or Telegram alerts:

```yaml
notifications:
  discord:
    enabled: true
    webhook_url: "https://discord.com/api/webhooks/..."
  telegram:
    enabled: true
    bot_token: "123456:ABC..."
    chat_id: "123456789"
```

## ⚠️ Disclaimer

**This bot is for EDUCATIONAL purposes only.**

- Trading involves significant risk of loss
- Past performance doesn't guarantee future results
- Always test with paper trading first
- Never trade with money you can't afford to lose
- The auto-clicker can make mistakes - use at your own risk
- TradingView may change their API at any time

## 🤔 FAQ

### Q: Is this legal?
A: Using TradingView's unofficial API may violate their ToS. Use responsibly.

### Q: Will this make me money?
A: No guarantees. This is a tool, not a money printer.

### Q: Can I use this with any broker?
A: Yes, the EO Clicker works with any platform that has clickable buttons.

### Q: Why simulation mode by default?
A: Safety. Real money trading should be enabled consciously.

## 🔄 Updates & Support

This is an educational project demonstrating how trading bots work. Feel free to modify and extend it for your needs.

---

**Remember: The best trading strategy is one you understand completely. Don't blindly trust any bot!**
