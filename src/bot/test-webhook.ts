/**
 * Test script to simulate TradingView webhook alerts
 * Useful for testing the bot without setting up TradingView alerts
 */

/**
 * Test script to simulate TradingView webhook alerts
 * Useful for testing the bot without setting up TradingView alerts
 */

// Note: Uses native fetch (Node.js 18+) or install node-fetch for older versions

const WEBHOOK_URL = process.env.WEBHOOK_URL || 'http://localhost:3000/webhook';

interface TestSignal {
  symbol: string;
  message: string;
  price: number;
  timeframe?: string;
  close?: number;
}

const testSignals: TestSignal[] = [
  {
    symbol: 'BTCUSDT',
    message: 'BUY signal detected - RSI oversold',
    price: 50000,
    timeframe: '1m',
    close: 50000
  },
  {
    symbol: 'ETHUSDT',
    message: 'SELL signal detected - MACD crossunder',
    price: 3000,
    timeframe: '5m',
    close: 3000
  },
  {
    symbol: 'BTCUSDT',
    message: 'BUY signal - Support level bounce',
    price: 49500,
    timeframe: '15m',
    close: 49500
  }
];

async function sendTestSignal(signal: TestSignal) {
  try {
    console.log(`📤 Sending test signal: ${signal.symbol} - ${signal.message}`);
    
    // Use native fetch (Node.js 18+) or node-fetch
    let fetchFn: typeof fetch;
    if (typeof globalThis.fetch !== 'undefined') {
      fetchFn = globalThis.fetch;
    } else {
      const nodeFetch = await import('node-fetch');
      fetchFn = nodeFetch.default as any;
    }
    
    const response = await fetchFn(WEBHOOK_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(signal)
    });

    const result = await response.json();
    console.log(`✅ Response:`, result);
    return result;
  } catch (error) {
    console.error(`❌ Error sending signal:`, error);
    throw error;
  }
}

async function runTests() {
  console.log('🧪 TradingView Bot Webhook Tester\n');
  console.log(`Webhook URL: ${WEBHOOK_URL}\n`);

  for (const signal of testSignals) {
    await sendTestSignal(signal);
    await new Promise(resolve => setTimeout(resolve, 2000)); // Wait 2 seconds between signals
  }

  console.log('\n✅ All test signals sent!');
}

// Run if executed directly
if (import.meta.url === `file://${process.argv[1]}`) {
  runTests().catch(console.error);
}

export { sendTestSignal, testSignals };
