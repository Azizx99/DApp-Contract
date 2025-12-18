import { SignalMatcher } from './src/utils/SignalMatcher';

async function runDemo() {
  console.log("--- Starting Signal Matcher Demo ---");

  // Mock Binance API (EUR/USDT) returning 1.0500
  const getBinancePrice = async () => {
    console.log("Fetching Binance Price...");
    return 1.0500;
  };

  // Mock EO Broker API (EUR/USD) returning 1.0515 (15 pips higher)
  const getEOPrice = async () => {
    console.log("Fetching EO Broker Price...");
    return 1.0515;
  };

  const matcher = new SignalMatcher(getBinancePrice, getEOPrice);

  // 1. Sync prices
  await matcher.sync();

  // 2. We receive a signal from Binance
  const binanceSignal = {
    type: 'BUY',
    entry: 1.0505,
    stopLoss: 1.0450,
    takeProfit: 1.0600
  };

  console.log("\nReceived Binance Signal:", binanceSignal);

  // 3. Adjust for EO Broker
  const eoSignal = {
    ...binanceSignal,
    entry: matcher.getAdjustedPrice(binanceSignal.entry),
    stopLoss: matcher.getAdjustedPrice(binanceSignal.stopLoss),
    takeProfit: matcher.getAdjustedPrice(binanceSignal.takeProfit)
  };

  console.log("Adjusted EO Broker Signal:", eoSignal);
  console.log("-------------------------------------");
}

runDemo().catch(console.error);
