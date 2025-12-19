# Quick Start: TradingView Bot

## What This Bot Does

This bot **analyzes TradingView charts automatically** and **executes trades instantly** when signals are detected. Here's how:

## The Magic Explained Simply

### Step 1: TradingView Generates Signals
- You create a strategy in TradingView (using Pine Script)
- When conditions are met (e.g., RSI oversold, MACD crossover), TradingView sends an alert

### Step 2: Bot Receives the Signal
- TradingView sends a webhook (HTTP POST) to your bot
- OR the bot monitors TradingView directly using browser automation

### Step 3: EO Clicker Executes Instantly
- The EO (Event-Observer) Clicker System detects the signal
- **Immediately clicks** the buy/sell button on your trading platform
- Trade is executed automatically in milliseconds

## Installation

```bash
# Install dependencies
npm install

# Run the bot
npm run bot
```

## Setup TradingView Alerts

1. Open TradingView.com
2. Create a chart for your symbol (e.g., BTC/USDT)
3. Add the Pine Script from `src/bot/pine-script-example.pine`
4. Right-click → "Add Alert"
5. Set webhook URL: `http://your-server:3000/webhook`
6. Enable "Webhook URL" option
7. Save alert

## Test It

```bash
# In one terminal, run the bot
npm run bot

# In another terminal, send a test signal
curl -X POST http://localhost:3000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "BTCUSDT",
    "message": "BUY signal detected",
    "price": 50000,
    "timeframe": "1m"
  }'
```

You should see:
```
📨 Webhook signal received: BUY for BTCUSDT
⚡ EO Clicker: Executing BUY click for BTCUSDT
✅ Auto-clicked BUY button
```

## How It Actually Works (Technical)

### Method 1: Webhook (Recommended)
```
TradingView Alert → HTTP POST → Your Bot → EO Clicker → Trade Executed
```

### Method 2: Browser Monitoring
```
Bot opens TradingView → Monitors indicators → Detects signal → EO Clicker → Trade Executed
```

### Method 3: Hybrid (Best)
```
Both methods running simultaneously for maximum reliability
```

## Configuration

Edit `src/bot/config.ts` to customize:
- Symbols to monitor
- Signal strength thresholds
- Click delays
- Browser settings

## Important Warnings

⚠️ **This is for educational purposes**
- Test thoroughly before live trading
- Use demo accounts first
- Implement proper risk management
- Check your broker's terms of service
- Never share webhook URLs publicly

## Troubleshooting

**Bot not receiving signals?**
- Check webhook URL is correct
- Verify bot is running (`npm run bot`)
- Test webhook manually with curl

**Clicks not working?**
- Make sure TradingView page is loaded
- Check browser console for errors
- Verify button selectors in code

**Need help?**
- Read [BOT_SETUP_GUIDE.md](./BOT_SETUP_GUIDE.md) for detailed explanation
- Check [src/bot/README.md](./src/bot/README.md) for technical docs

## Next Steps

1. ✅ Install and run the bot
2. ✅ Set up TradingView alerts
3. ✅ Test with demo account
4. ✅ Customize Pine Script strategy
5. ✅ Adjust bot configuration
6. ✅ Start monitoring!

Happy trading! 🚀
