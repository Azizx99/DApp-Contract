# 🤖 TradingView Analysis Bot with Auto-Clicker System

An advanced automated trading bot that analyzes cryptocurrency symbols using TradingView's technical indicators and executes automated clicks when trading signals are detected.

## 🌟 Features

### Core Capabilities
- **Real-time TradingView Analysis**: Scrapes and analyzes technical indicators from TradingView
- **Multi-Symbol Monitoring**: Track multiple cryptocurrency pairs simultaneously
- **Technical Indicator Calculations**: RSI, MACD, Stochastic, CCI, ADX, SMA, EMA, Bollinger Bands
- **Smart Signal Generation**: Combines multiple indicators for accurate buy/sell signals
- **Auto-Clicker System (EO Clicker)**: Automatically clicks at specified coordinates when signals are detected
- **Real-time Web Dashboard**: Beautiful web interface to monitor signals and bot status
- **WebSocket Updates**: Live signal notifications in the dashboard
- **Configurable Thresholds**: Customize when signals trigger
- **Click Coordinates Management**: Easy setup for automated clicking

### How It Works

The bot uses **multiple sophisticated techniques** to analyze trading signals:

#### 1. **Browser Automation (Puppeteer)**
```
┌─────────────────┐
│  Puppeteer      │
│  Headless       │──────► Opens TradingView pages
│  Browser        │        Extracts technical analysis
└─────────────────┘        Reads indicator values
```

- Launches a headless Chrome browser
- Navigates to TradingView technical analysis pages
- Scrapes oscillators (RSI, Stochastic, CCI, Momentum, etc.)
- Scrapes moving averages (SMA, EMA in various periods)
- Reads the overall technical rating (Buy/Sell/Neutral)

#### 2. **Technical Indicator Calculation**
```
Price Data ──► Analyzer ──► RSI, MACD, SMA, EMA
                          ──► Bollinger Bands
                          ──► Stochastic, CCI, ADX
```

- Calculates indicators programmatically
- Provides backup when scraping isn't available
- Can be extended with real exchange API data

#### 3. **Signal Generation Algorithm**
```
TradingView Data + Calculated Indicators
            │
            ▼
    ┌───────────────┐
    │ Signal Engine │
    └───────────────┘
            │
    ┌───────┴────────┐
    │                │
   BUY              SELL
 (>70% agree)    (>70% agree)
    │                │
    ▼                ▼
AUTO-CLICK       AUTO-CLICK
 at (x,y)        at (x,y)
```

The bot:
- Counts how many indicators agree on BUY vs SELL
- Calculates percentage agreement
- Triggers signals when threshold is exceeded (default: 70%)
- Executes automated click at configured coordinates

#### 4. **Auto-Clicker System (EO Clicker)**

When a signal is detected:
```javascript
Signal Detected → Validate → Move Mouse → Click → Log Action
```

The clicker:
- Moves mouse to specified coordinates
- Executes click automatically
- Prevents duplicate clicks (rate limiting)
- Logs all click actions
- Can be used to click trading platform buttons

## 📋 Prerequisites

- **Node.js**: v18 or higher
- **Linux/Mac**: For RobotJS auto-clicker support (Windows requires additional setup)
- **Display Server**: Required for GUI automation (X11 on Linux)

## 🚀 Installation

1. **Clone or navigate to the bot directory:**
```bash
cd trading-bot
```

2. **Install dependencies:**
```bash
npm install
```

3. **Configure the bot:**
```bash
cp .env.example .env
nano .env  # Edit with your settings
```

4. **Find your click coordinates** (important for auto-clicker):
```bash
node -e "import('./src/clicker.js').then(m => m.findClickCoordinates(10))"
```

Move your mouse to where you want the bot to click (e.g., Buy/Sell buttons on your trading platform) and note the coordinates.

5. **Update `.env` with your coordinates:**
```env
# Example coordinates for Binance
BUY_CLICK_X=1200
BUY_CLICK_Y=400
SELL_CLICK_X=1200
SELL_CLICK_Y=500
```

## ⚙️ Configuration

Edit `.env` file:

```env
# Symbols to monitor (comma-separated)
SYMBOLS=BTCUSDT,ETHUSDT,BNBUSDT,SOLUSDT

# Analysis interval in minutes
ANALYSIS_INTERVAL=5

# Signal thresholds (percentage of indicators that must agree)
BUY_THRESHOLD=70
SELL_THRESHOLD=70

# Auto-clicker settings
ENABLE_AUTO_CLICK=true
CLICK_DELAY_MS=1000

# Click coordinates (find using the coordinate finder)
BUY_CLICK_X=1200
BUY_CLICK_Y=400
SELL_CLICK_X=1200
SELL_CLICK_Y=500

# Web dashboard port
SERVER_PORT=3000

# TradingView settings
TRADINGVIEW_SCREENER=crypto
TRADINGVIEW_EXCHANGE=BINANCE
```

## 🎮 Usage

### Start the Bot

```bash
npm start
```

This will:
- Start the analysis bot
- Launch the web dashboard at `http://localhost:3000`
- Begin monitoring configured symbols
- Auto-click when signals are detected (if enabled)

### Monitor the Dashboard

Open your browser to `http://localhost:3000` to see:
- Real-time signal notifications
- Bot status and statistics
- Configuration details
- Signal history with timestamps

### Command Line Output

The bot provides colorful console output:
```
🚀 Initializing TradingView Bot...
✓ Browser initialized
✓ Web server started
✓ Analysis bot started

📊 Bot is now running and analyzing symbols...
🌐 Dashboard available at: http://localhost:3000

📈 Analyzing BTCUSDT...

🔔 SIGNAL DETECTED: BUY for BTCUSDT
   Strength: 85%
   Indicators Agreement: 17/20

🖱️  AUTO-CLICK: BUY signal at (1200, 400)
✓ Click executed successfully
```

## 🔧 Advanced Usage

### Find Click Coordinates

Run the coordinate finder utility:
```bash
node -e "import('./src/clicker.js').then(m => m.findClickCoordinates(10))"
```

Move your mouse to different positions on your screen and note the coordinates printed. Use these in your `.env` file.

### Test Clicking

Test if clicks work at your coordinates:
```bash
curl -X POST http://localhost:3000/api/test-click \
  -H "Content-Type: application/json" \
  -d '{"x": 1200, "y": 400}'
```

### Customize Analysis Intervals

Change `ANALYSIS_INTERVAL` in `.env` to adjust how often the bot analyzes:
- `1` = Every minute (frequent updates, more API calls)
- `5` = Every 5 minutes (balanced)
- `15` = Every 15 minutes (less frequent)

### Adjust Signal Sensitivity

- **Higher thresholds** (80-90%): Fewer but stronger signals
- **Lower thresholds** (60-70%): More signals but potentially weaker

## 📊 How the Bot Analyzes Symbols

### TradingView Technical Analysis

The bot extracts data from TradingView's technical analysis widget which includes:

**Oscillators:**
- Relative Strength Index (RSI)
- Stochastic
- Commodity Channel Index (CCI)
- Average Directional Index (ADX)
- Awesome Oscillator
- Momentum
- MACD Level
- Stochastic RSI
- Williams %R
- Bull Bear Power
- Ultimate Oscillator

**Moving Averages:**
- Simple Moving Average (SMA) - 10, 20, 30, 50, 100, 200 periods
- Exponential Moving Average (EMA) - 10, 20, 30, 50, 100, 200 periods
- Ichimoku Cloud
- VWMA (Volume Weighted MA)
- Hull Moving Average

### Signal Generation Logic

```javascript
// Pseudocode
for each symbol:
  1. Scrape TradingView technical analysis
  2. Count BUY signals from oscillators
  3. Count BUY signals from moving averages
  4. Calculate total BUY percentage
  5. If BUY% >= threshold:
     - Generate BUY signal
     - Execute auto-click at BUY coordinates
  6. If SELL% >= threshold:
     - Generate SELL signal
     - Execute auto-click at SELL coordinates
```

## 🛡️ Safety Features

- **Rate Limiting**: Prevents clicking too frequently
- **Threshold Validation**: Requires strong indicator agreement
- **Click History**: Logs all automated actions
- **Manual Override**: Can disable auto-click anytime
- **Screen Bounds Checking**: Validates coordinates

## 🔍 Troubleshooting

### "Failed to initialize X11" Error

On Linux, you need a display server running:
```bash
# Install X11
sudo apt-get install xvfb

# Run bot with virtual display
xvfb-run -a npm start
```

### RobotJS Installation Issues

On some systems, RobotJS requires additional dependencies:
```bash
# Ubuntu/Debian
sudo apt-get install libxtst-dev libpng++-dev

# Rebuild RobotJS
npm rebuild robotjs
```

### Puppeteer Crashes

If Puppeteer crashes, install required dependencies:
```bash
# Ubuntu/Debian
sudo apt-get install -y gconf-service libasound2 libatk1.0-0 libc6 \
  libcairo2 libcups2 libdbus-1-3 libexpat1 libfontconfig1 libgcc1 \
  libgconf-2-4 libgdk-pixbuf2.0-0 libglib2.0-0 libgtk-3-0 libnspr4 \
  libpango-1.0-0 libpangocairo-1.0-0 libstdc++6 libx11-6 libx11-xcb1 \
  libxcb1 libxcomposite1 libxcursor1 libxdamage1 libxext6 libxfixes3 \
  libxi6 libxrandr2 libxrender1 libxss1 libxtst6 ca-certificates \
  fonts-liberation libappindicator1 libnss3 lsb-release xdg-utils wget
```

### Signals Not Triggering

1. Check threshold settings (may be too high)
2. Verify symbols are correct
3. Check TradingView is accessible
4. Review console logs for errors

## 📚 API Reference

### REST Endpoints

**GET /api/status**
```json
{
  "status": "running",
  "message": "Analysis complete",
  "timestamp": "2025-12-19T10:30:00.000Z"
}
```

**GET /api/signals**
```json
{
  "signals": [
    {
      "symbol": "BTCUSDT",
      "action": "BUY",
      "strength": 85,
      "timestamp": "2025-12-19T10:30:00.000Z"
    }
  ]
}
```

**GET /api/config**
```json
{
  "symbols": ["BTCUSDT", "ETHUSDT"],
  "analysisInterval": 5,
  "buyThreshold": 70,
  "sellThreshold": 70,
  "enableAutoClick": true
}
```

**POST /api/test-click**
```json
{
  "x": 1200,
  "y": 400
}
```

### WebSocket Messages

**Status Update:**
```json
{
  "type": "status",
  "data": {
    "status": "running",
    "message": "Bot initialized"
  }
}
```

**Signal Alert:**
```json
{
  "type": "signal",
  "data": {
    "symbol": "BTCUSDT",
    "action": "BUY",
    "strength": 85,
    "buyPercentage": 85,
    "sellPercentage": 15
  }
}
```

## ⚠️ Disclaimers

- **Not Financial Advice**: This bot is for educational purposes only
- **Use at Own Risk**: Automated trading carries significant risks
- **Test Thoroughly**: Always test with small amounts first
- **Monitor Actively**: Don't leave the bot unattended
- **TradingView ToS**: Ensure your usage complies with TradingView's terms of service

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

## 📄 License

MIT License - See LICENSE file for details

## 🎯 Future Enhancements

- [ ] Integration with exchange APIs (Binance, Coinbase, etc.)
- [ ] Machine learning signal prediction
- [ ] Backtesting capabilities
- [ ] Risk management features
- [ ] Multi-timeframe analysis
- [ ] Telegram/Discord notifications
- [ ] Portfolio management
- [ ] Paper trading mode

## 💡 Tips for Best Results

1. **Start Conservative**: Use high thresholds (80%+) initially
2. **Monitor First Day**: Watch signals before enabling auto-click
3. **Use Stop Losses**: Always set stop losses on your trades
4. **Multiple Timeframes**: Monitor different intervals
5. **Risk Management**: Never risk more than you can afford to lose
6. **Test Mode**: Test extensively before live trading

---

**Built with ❤️ for traders who want automation**

Questions? Issues? Let me know!
