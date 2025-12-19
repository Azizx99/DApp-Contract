# 📖 Complete Setup Guide

This guide will walk you through setting up the TradingView Analysis Bot from scratch.

## 🎯 What You'll Learn

1. How the bot works technically
2. How to install and configure everything
3. How to find the right click coordinates
4. How to integrate with your trading platform
5. Safety tips and best practices

## 🧠 Understanding How It Works

### The Bot's Process

```
┌─────────────────────────────────────────────────────────────┐
│                     ANALYSIS CYCLE                          │
│                                                             │
│  1. Open TradingView page for symbol (e.g., BTCUSDT)      │
│  2. Wait for technical analysis widget to load            │
│  3. Extract data:                                          │
│     • Oscillator signals (RSI, MACD, Stochastic, etc.)   │
│     • Moving average signals (SMA, EMA, etc.)            │
│     • Overall rating (Buy/Sell/Neutral)                   │
│  4. Calculate agreement percentage                         │
│  5. If threshold exceeded → Generate signal               │
│  6. If auto-click enabled → Execute click                 │
│  7. Broadcast to dashboard                                 │
│  8. Wait for next interval                                 │
└─────────────────────────────────────────────────────────────┘
```

### Signal Logic Example

```
Symbol: BTCUSDT
Analysis Results:
  Oscillators: 8 Buy, 2 Sell, 1 Neutral
  Moving Avg:  10 Buy, 1 Sell, 0 Neutral
  
Total indicators: 22
Buy signals: 18
Buy percentage: 18/22 = 81.8%

If BUY_THRESHOLD = 70%:
  ✅ TRIGGER BUY SIGNAL
  🖱️  Click at (BUY_CLICK_X, BUY_CLICK_Y)
```

## 🔧 Step-by-Step Installation

### Step 1: System Requirements

**Linux (Recommended):**
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y nodejs npm git
sudo apt-get install -y libxtst-dev libpng++-dev  # For RobotJS
sudo apt-get install -y xvfb  # For headless operation

# Check versions
node --version  # Should be v18+
npm --version
```

**Mac:**
```bash
# Install Homebrew if not installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Node.js
brew install node

# Check version
node --version  # Should be v18+
```

**Windows:**
- Download Node.js from https://nodejs.org/ (v18+)
- Install Python 2.7 (required for RobotJS compilation)
- Install Windows Build Tools: `npm install --global windows-build-tools`
- Install Visual Studio Build Tools

### Step 2: Install the Bot

```bash
# Navigate to the bot directory
cd /workspace/trading-bot

# Install dependencies
npm install

# This will install:
# - puppeteer: Browser automation
# - robotjs: Auto-clicker functionality
# - express: Web server
# - ws: WebSocket for real-time updates
# - node-cron: Scheduling
# - chalk: Colorful console output
```

### Step 3: Configuration

```bash
# Copy example configuration
cp .env.example .env

# Edit configuration
nano .env  # or use your preferred editor
```

**Basic Configuration:**
```env
# Start with 1-2 symbols for testing
SYMBOLS=BTCUSDT,ETHUSDT

# Check every 5 minutes (good for testing)
ANALYSIS_INTERVAL=5

# Conservative thresholds (requires 80% agreement)
BUY_THRESHOLD=80
SELL_THRESHOLD=80

# Disable auto-click initially for safety
ENABLE_AUTO_CLICK=false

# Placeholder coordinates (we'll find real ones next)
BUY_CLICK_X=100
BUY_CLICK_Y=100
SELL_CLICK_X=100
SELL_CLICK_Y=200
```

### Step 4: Find Click Coordinates

This is the most important step for the auto-clicker!

**Method 1: Using the Coordinate Finder**

```bash
# Run for 10 seconds
node -e "import('./src/clicker.js').then(m => m.findClickCoordinates(10))"

# Output will show:
# Position: X=1245, Y=456
# Position: X=1247, Y=458
# ...
```

**What to do:**
1. Run the command
2. Open your trading platform (Binance, etc.)
3. Move your mouse over the "BUY" button
4. Wait a few seconds (coordinates will be printed)
5. Note the X and Y values
6. Repeat for "SELL" button

**Method 2: Using Your OS**

**Linux:**
```bash
# Install xdotool
sudo apt-get install xdotool

# Get coordinates
xdotool getmouselocation
```

**Mac:**
```bash
# Use built-in tools
# Or install cliclick
brew install cliclick

# Get position
cliclick p
```

**Windows:**
- Use AutoHotkey or similar tools
- Or use Python script with `pyautogui`

**Example: Finding Binance Buy Button**

```
1. Open Binance trading page
2. Locate the BUY button
3. Run coordinate finder
4. Move mouse to center of BUY button
5. Wait 2 seconds for stable readings
6. Note coordinates (e.g., X=1200, Y=650)

Repeat for SELL button (e.g., X=1200, Y=750)
```

### Step 5: Update .env with Real Coordinates

```env
# Real coordinates from Step 4
BUY_CLICK_X=1200
BUY_CLICK_Y=650
SELL_CLICK_X=1200
SELL_CLICK_Y=750

# Keep auto-click disabled for now
ENABLE_AUTO_CLICK=false
```

### Step 6: Test Run (Without Auto-Click)

```bash
# Start the bot
npm start

# You should see:
# ✓ Browser initialized
# ✓ Web server started
# ✓ Analysis bot started
# 🌐 Dashboard available at: http://localhost:3000
```

**Open Dashboard:**
```bash
# Open in browser
http://localhost:3000

# You should see:
# - Bot status
# - Configuration
# - Signals (will appear after first analysis)
```

**Wait for First Analysis:**
- The bot will analyze symbols after startup
- Watch console for signal detection
- Check dashboard for signal cards

### Step 7: Test Auto-Click (Important!)

Before enabling auto-click, test if coordinates are correct:

```bash
# Test BUY click
curl -X POST http://localhost:3000/api/test-click \
  -H "Content-Type: application/json" \
  -d '{"x": 1200, "y": 650}'

# Watch your screen - did it click the right spot?

# Test SELL click
curl -X POST http://localhost:3000/api/test-click \
  -H "Content-Type: application/json" \
  -d '{"x": 1200, "y": 750}'
```

**Adjusting Coordinates:**
- If clicks are off, adjust X and Y values
- Typical adjustment: ±10 to ±50 pixels
- Test again until clicks are accurate

### Step 8: Enable Auto-Click (Carefully!)

```bash
# Edit .env
nano .env

# Change to:
ENABLE_AUTO_CLICK=true

# Restart bot
npm start
```

**Important Safety Steps:**
1. Start with paper trading or testnet
2. Use small amounts initially
3. Set stop losses on all positions
4. Monitor the bot actively
5. Be ready to stop it (`Ctrl+C`)

## 🎯 Integration Examples

### Example 1: Binance Trading Integration

**Setup:**
1. Open Binance trading page
2. Navigate to spot trading
3. Select your trading pair (e.g., BTC/USDT)
4. Identify BUY and SELL buttons
5. Find coordinates as described above

**Configuration:**
```env
SYMBOLS=BTCUSDT,ETHUSDT,BNBUSDT
ANALYSIS_INTERVAL=5
BUY_THRESHOLD=75
SELL_THRESHOLD=75
ENABLE_AUTO_CLICK=true

# Binance-specific coordinates (example)
BUY_CLICK_X=1250
BUY_CLICK_Y=680
SELL_CLICK_X=1250
SELL_CLICK_Y=780
```

### Example 2: TradingView Charts Integration

**Setup:**
1. Open TradingView with your broker connection
2. Set up chart with order panel
3. Find coordinates for order buttons
4. Configure bot to monitor same symbols

### Example 3: Custom Trading Platform

**For any platform:**
1. Open the platform
2. Locate order entry buttons/fields
3. Use coordinate finder
4. Test clicks thoroughly
5. Enable auto-click

## 🔍 Monitoring and Maintenance

### Dashboard Features

**Bot Status Card:**
- Shows current bot state
- Total signals detected
- Buy/sell signal counts

**Configuration Card:**
- Active symbols
- Analysis interval
- Threshold settings
- Auto-click status

**Signals Card:**
- Recent signals with details
- Timestamp of each signal
- Indicator agreement percentages
- Auto-scrolling list

### Console Monitoring

Watch for these messages:

**Good:**
```
✓ Browser initialized
📈 Analyzing BTCUSDT...
🔔 SIGNAL DETECTED: BUY for BTCUSDT
🖱️  AUTO-CLICK: BUY signal at (1200, 650)
✓ Click executed successfully
```

**Warnings:**
```
⏳ Click throttled - too soon since last click
   No strong signal for ETHUSDT
```

**Errors:**
```
❌ Error analyzing BTCUSDT: [error details]
❌ Error executing click: [error details]
```

## 🛡️ Safety Best Practices

### Before Going Live

- [ ] Test for at least 24 hours with auto-click disabled
- [ ] Verify all signals are reasonable
- [ ] Test click coordinates extensively
- [ ] Set up stop losses
- [ ] Use small position sizes initially
- [ ] Have emergency stop plan

### During Operation

- [ ] Monitor dashboard regularly
- [ ] Check console logs
- [ ] Verify trades are executing correctly
- [ ] Watch for unusual patterns
- [ ] Keep stop losses active

### Risk Management

1. **Position Sizing**: Never risk more than 1-2% per trade
2. **Stop Losses**: Always use stop losses
3. **Diversification**: Trade multiple symbols
4. **Time Limits**: Don't run 24/7 initially
5. **Review Trades**: Analyze results daily

## 🚨 Troubleshooting

### Common Issues

**1. Bot crashes on start**
```bash
# Check Node.js version
node --version  # Must be v18+

# Reinstall dependencies
rm -rf node_modules package-lock.json
npm install
```

**2. Puppeteer fails to launch**
```bash
# Install missing dependencies
sudo apt-get install -y chromium-browser

# Or use system Chrome
export PUPPETEER_SKIP_CHROMIUM_DOWNLOAD=true
export PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium-browser
```

**3. RobotJS doesn't work**
```bash
# Rebuild robotjs
npm rebuild robotjs

# If fails, install dependencies
sudo apt-get install libxtst-dev libpng++-dev
npm rebuild robotjs
```

**4. Clicks are not accurate**
- Adjust coordinates by ±10 pixels
- Ensure window is not moved
- Check screen resolution hasn't changed
- Test clicks during different market conditions

**5. No signals generated**
- Lower thresholds (try 60-70%)
- Check if symbols are correct
- Verify TradingView is accessible
- Increase analysis interval

**6. Too many signals**
- Raise thresholds (try 80-90%)
- Be more selective with symbols
- Add additional filters

## 📊 Performance Tuning

### Optimize Analysis Speed

```env
# Faster analysis (1 minute intervals)
ANALYSIS_INTERVAL=1

# More symbols monitored
SYMBOLS=BTCUSDT,ETHUSDT,BNBUSDT,SOLUSDT,ADAUSDT,DOGEUSDT
```

### Optimize Signal Quality

```env
# Stricter thresholds (fewer but stronger signals)
BUY_THRESHOLD=85
SELL_THRESHOLD=85

# More conservative approach
BUY_THRESHOLD=90
SELL_THRESHOLD=90
```

### Optimize Resource Usage

```env
# Slower analysis (less CPU/network usage)
ANALYSIS_INTERVAL=15

# Fewer symbols
SYMBOLS=BTCUSDT,ETHUSDT
```

## 🎓 Advanced Tips

### Custom Indicator Weights

Edit `src/bot.js` to weight indicators differently:

```javascript
// Give more weight to RSI and MACD
const weightedScore = 
  (rsiSignal * 2) + 
  (macdSignal * 2) + 
  (stochasticSignal * 1);
```

### Multi-Timeframe Analysis

Modify to analyze multiple timeframes:

```javascript
// Analyze 1h, 4h, and 1d timeframes
const signals = {
  '1h': await analyzeTimeframe(symbol, '1h'),
  '4h': await analyzeTimeframe(symbol, '4h'),
  '1d': await analyzeTimeframe(symbol, '1d')
};
```

### Notification Integration

Add Telegram or Discord notifications:

```javascript
// When signal detected
if (signal.action !== 'NEUTRAL') {
  await sendTelegramNotification(signal);
  await sendDiscordWebhook(signal);
}
```

## 📚 Resources

### Learning More

- **Technical Analysis**: [TradingView Wiki](https://www.tradingview.com/wiki/)
- **Indicators**: [Investopedia](https://www.investopedia.com/terms/t/technicalindicator.asp)
- **Risk Management**: [Babypips](https://www.babypips.com/)
- **Puppeteer Docs**: [puppeteer.dev](https://pptr.dev/)
- **RobotJS Docs**: [robotjs.io](http://robotjs.io/)

### Community

- Share your configurations
- Report bugs and issues
- Request features
- Contribute improvements

---

**Remember: This is a powerful tool. Use responsibly and never invest more than you can afford to lose!** 🚀

Good luck with your automated trading journey! 🎯
