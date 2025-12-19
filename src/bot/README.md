# TradingView Analysis Bot

A sophisticated bot that analyzes TradingView charts and executes trades automatically using multiple detection methods and an EO (Event-Observer) clicker system.

## Features

- 🔍 **Multiple Signal Detection Methods**
  - Webhook-based alerts from TradingView
  - Browser automation monitoring
  - Real-time DOM/visual element detection

- ⚡ **EO Clicker System**
  - Instant response to signals
  - Automatic button clicking
  - Low-latency execution

- 📊 **TradingView Integration**
  - Direct chart monitoring
  - Indicator analysis (RSI, MACD, etc.)
  - Support for custom Pine Script strategies

## How It Works

### Architecture Flow

```
┌─────────────────┐
│ TradingView     │
│ Chart/Alert     │
└────────┬────────┘
         │
         ├─── Webhook ────┐
         │                │
         └─── Browser ────┤
                          │
         ┌────────────────▼──────────────┐
         │   Signal Detection Layer      │
         │  - Webhook Detector           │
         │  - Browser Detector           │
         └───────────────┬───────────────┘
                         │
         ┌───────────────▼───────────────┐
         │   EO Clicker System           │
         │  - Event Observer             │
         │  - Auto-Click Handler         │
         └───────────────┬───────────────┘
                         │
         ┌───────────────▼───────────────┐
         │   Trade Execution             │
         │  - Buy/Sell Actions           │
         └───────────────────────────────┘
```

## Setup

### 1. Install Dependencies

```bash
npm install
```

### 2. Configure TradingView Alerts

1. Open TradingView and create a chart
2. Add the Pine Script strategy (see `pine-script-example.pine`)
3. Set up alerts:
   - Right-click on chart → "Add Alert"
   - Configure conditions
   - In "Webhook URL", enter: `http://your-server:3000/webhook`
   - Enable "Webhook URL" option

### 3. Run the Bot

```bash
# Development mode (with auto-reload)
npm run bot:dev

# Production mode
npm run bot
```

## Usage

### Basic Usage

```typescript
import TradingViewBot from './src/bot/tradingview-bot';

const bot = new TradingViewBot();
await bot.initialize();
await bot.navigateToChart('BTCUSDT', 'BINANCE');
await bot.start();
```

### Testing Webhook

```bash
curl -X POST http://localhost:3000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "BTCUSDT",
    "message": "BUY signal detected",
    "price": 50000,
    "timeframe": "1m"
  }'
```

## Configuration

Edit `src/bot/config.ts` to customize:

- Trading symbols and exchanges
- Webhook port and path
- Browser settings (headless mode, viewport)
- Signal detection intervals
- Clicker behavior

## How the Bot Detects Signals

### Method 1: Webhook Alerts
- TradingView sends HTTP POST when alert triggers
- Bot receives webhook and processes signal
- EO Clicker immediately executes action

### Method 2: Browser Monitoring
- Bot opens TradingView in automated browser
- Monitors DOM elements for indicator values
- Detects RSI, MACD, price changes
- Triggers signals when conditions met

### Method 3: Visual Detection
- Uses MutationObserver to watch DOM changes
- Detects alert popups and signal indicators
- Responds to visual cues on screen

## EO Clicker System Details

The EO (Event-Observer) Clicker System:

1. **Observes** TradingView interface in real-time
2. **Detects** signals through multiple channels
3. **Responds** instantly with automated clicks
4. **Executes** trades within milliseconds

Key features:
- Low-latency signal detection
- Automatic retry on failures
- Multiple click handlers for different signal types
- Event-driven architecture

## Security Notes

⚠️ **Important**: This bot is for educational purposes. Always:

- Test thoroughly before live trading
- Use proper risk management
- Never share your webhook URLs publicly
- Use secure connections (HTTPS) in production
- Implement proper authentication for webhooks

## Troubleshooting

### Bot not detecting signals
- Check webhook URL is correct in TradingView
- Verify bot is running and webhook server is listening
- Check browser console for errors

### Clicks not executing
- Verify TradingView page is loaded
- Check if buttons exist in DOM
- Review click handler selectors

### Browser issues
- Ensure Puppeteer dependencies are installed
- Try running with `headless: false` for debugging
- Check system requirements for browser automation

## License

This project is for educational purposes only. Use at your own risk.
