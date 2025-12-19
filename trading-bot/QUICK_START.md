# ⚡ Quick Start Guide

Get your TradingView Analysis Bot running in 5 minutes!

## 1️⃣ Install Dependencies

```bash
cd /workspace/trading-bot
npm install
```

## 2️⃣ Configure the Bot

```bash
# Copy example config
cp .env.example .env

# Edit configuration
nano .env
```

**Minimal configuration to get started:**

```env
# Start with just Bitcoin
SYMBOLS=BTCUSDT

# Check every 5 minutes
ANALYSIS_INTERVAL=5

# Conservative 80% threshold
BUY_THRESHOLD=80
SELL_THRESHOLD=80

# DISABLE auto-click initially (IMPORTANT!)
ENABLE_AUTO_CLICK=false

# Placeholder coordinates (we'll find real ones later)
BUY_CLICK_X=100
BUY_CLICK_Y=100
SELL_CLICK_X=100
SELL_CLICK_Y=200
```

## 3️⃣ Test Run (No Auto-Click)

```bash
npm start
```

You should see:
```
✓ Browser initialized
✓ Web server started
✓ Analysis bot started
🌐 Dashboard available at: http://localhost:3000
```

## 4️⃣ View Dashboard

Open your browser:
```
http://localhost:3000
```

Wait a few minutes for signals to appear!

## 5️⃣ (Optional) Setup Auto-Click

### Find Your Click Coordinates

```bash
# Run coordinate finder
npm run find-coords
```

Instructions:
1. Open your trading platform (Binance, etc.)
2. Move mouse to BUY button
3. Wait 2-3 seconds, note coordinates
4. Move to SELL button
5. Wait 2-3 seconds, note coordinates

### Update Configuration

Edit `.env`:
```env
# Use YOUR coordinates from step above
BUY_CLICK_X=1200
BUY_CLICK_Y=650
SELL_CLICK_X=1200
SELL_CLICK_Y=750
```

### Test Clicks

```bash
npm run test-click
```

Watch your screen - did it click the right spots?

### Enable Auto-Click

If tests passed, enable in `.env`:
```env
ENABLE_AUTO_CLICK=true
```

Restart bot:
```bash
npm start
```

## 🎉 You're Done!

The bot is now:
- ✅ Analyzing symbols every 5 minutes
- ✅ Generating buy/sell signals
- ✅ Showing signals on dashboard
- ✅ Auto-clicking when signals detected (if enabled)

## 🛠️ Customization

### Add More Symbols

```env
SYMBOLS=BTCUSDT,ETHUSDT,BNBUSDT,SOLUSDT,ADAUSDT
```

### Faster Analysis

```env
ANALYSIS_INTERVAL=1  # Every minute
```

### More Sensitive Signals

```env
BUY_THRESHOLD=60
SELL_THRESHOLD=60
```

### Less Sensitive Signals

```env
BUY_THRESHOLD=90
SELL_THRESHOLD=90
```

## 📊 Understanding Signals

Example signal on dashboard:

```
BTCUSDT               [BUY]
Strength: 85%
Agreement: 17/20
Buy %: 85%
Sell %: 15%
```

This means:
- **Symbol**: BTCUSDT (Bitcoin/USDT)
- **Action**: BUY signal detected
- **Strength**: 85% of indicators agree
- **Agreement**: 17 out of 20 indicators say BUY
- **Buy %**: 85% indicators bullish
- **Sell %**: 15% indicators bearish

The bot will auto-click if:
- `Strength >= BUY_THRESHOLD`
- `ENABLE_AUTO_CLICK = true`

## 🚨 Important Safety Tips

1. **Always test WITHOUT auto-click first**
2. **Use paper trading initially**
3. **Start with small amounts**
4. **Set stop losses manually**
5. **Monitor the bot actively**
6. **Never leave unattended initially**

## 🔧 Troubleshooting

### Bot crashes on startup

```bash
# Reinstall dependencies
rm -rf node_modules
npm install
```

### No signals appearing

- Lower thresholds (try 60-70%)
- Wait longer (signals only appear when strong agreement)
- Check console for errors

### Clicks not working

```bash
# Test coordinates
npm run test-click

# If wrong, find new coordinates
npm run find-coords
```

### Dashboard not loading

- Check if port 3000 is available
- Try different port in `.env`:
  ```env
  SERVER_PORT=3001
  ```

## 📚 Next Steps

- Read [README.md](README.md) for full documentation
- Read [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed setup
- Read [TECHNICAL_DETAILS.md](TECHNICAL_DETAILS.md) to understand internals

## 💡 Pro Tips

1. **Monitor for 24 hours** before enabling auto-click
2. **Start with 80-90% thresholds** for quality signals
3. **Use multiple symbols** for diversification
4. **Check dashboard frequently** during trading hours
5. **Keep logs** of all automated trades
6. **Review signals daily** to tune thresholds

---

**Happy Trading! 🚀**

Remember: This is a tool, not financial advice. Always do your own research!
