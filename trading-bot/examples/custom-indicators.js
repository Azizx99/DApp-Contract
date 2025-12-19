/**
 * Example: How to add custom indicators and signals
 * 
 * This file shows how to extend the bot with your own
 * technical indicators and signal generation logic.
 */

import { TechnicalAnalyzer } from '../src/analyzer.js';

/**
 * Custom Indicator: Volume Weighted Average Price (VWAP)
 */
export function calculateVWAP(prices, volumes) {
  let cumulativeTPV = 0;  // Typical Price * Volume
  let cumulativeVolume = 0;
  
  for (let i = 0; i < prices.length; i++) {
    const typicalPrice = (prices[i].high + prices[i].low + prices[i].close) / 3;
    cumulativeTPV += typicalPrice * volumes[i];
    cumulativeVolume += volumes[i];
  }
  
  return cumulativeTPV / cumulativeVolume;
}

/**
 * Custom Indicator: Fibonacci Retracement Levels
 */
export function calculateFibonacci(high, low) {
  const diff = high - low;
  
  return {
    level_0: high,
    level_236: high - diff * 0.236,
    level_382: high - diff * 0.382,
    level_500: high - diff * 0.500,
    level_618: high - diff * 0.618,
    level_786: high - diff * 0.786,
    level_100: low
  };
}

/**
 * Custom Indicator: Ichimoku Cloud
 */
export function calculateIchimoku(highs, lows, closes) {
  // Tenkan-sen (Conversion Line): (9-period high + 9-period low)/2
  const tenkan = (Math.max(...highs.slice(-9)) + Math.min(...lows.slice(-9))) / 2;
  
  // Kijun-sen (Base Line): (26-period high + 26-period low)/2
  const kijun = (Math.max(...highs.slice(-26)) + Math.min(...lows.slice(-26))) / 2;
  
  // Senkou Span A (Leading Span A): (Conversion Line + Base Line)/2
  const senkouA = (tenkan + kijun) / 2;
  
  // Senkou Span B (Leading Span B): (52-period high + 52-period low)/2
  const senkouB = (Math.max(...highs.slice(-52)) + Math.min(...lows.slice(-52))) / 2;
  
  // Chikou Span (Lagging Span): Current closing price plotted 26 periods back
  const chikou = closes[closes.length - 1];
  
  return {
    tenkan,
    kijun,
    senkouA,
    senkouB,
    chikou,
    signal: tenkan > kijun ? 'BUY' : 'SELL',
    cloudStrength: Math.abs(senkouA - senkouB)
  };
}

/**
 * Custom Signal: Combined Momentum Signal
 * Combines RSI, MACD, and Stochastic for stronger signals
 */
export function generateMomentumSignal(rsi, macd, stochastic) {
  let score = 0;
  
  // RSI component
  if (rsi > 70) score -= 2;  // Overbought
  else if (rsi > 50) score += 1;  // Bullish
  else if (rsi < 30) score += 2;  // Oversold (buy opportunity)
  else score -= 1;  // Bearish
  
  // MACD component
  if (macd.histogram > 0) score += 2;
  else score -= 2;
  
  // Stochastic component
  if (stochastic.k > 80) score -= 1;
  else if (stochastic.k < 20) score += 1;
  
  // Determine action
  if (score >= 3) return { action: 'STRONG_BUY', score };
  if (score >= 1) return { action: 'BUY', score };
  if (score <= -3) return { action: 'STRONG_SELL', score };
  if (score <= -1) return { action: 'SELL', score };
  return { action: 'NEUTRAL', score };
}

/**
 * Custom Signal: Trend Strength Signal
 * Uses ADX and moving averages to determine trend strength
 */
export function generateTrendStrengthSignal(adx, sma20, sma50, currentPrice) {
  const signal = {
    strength: 'WEAK',
    direction: 'SIDEWAYS',
    action: 'NEUTRAL'
  };
  
  // Determine trend strength using ADX
  if (adx > 50) signal.strength = 'VERY_STRONG';
  else if (adx > 25) signal.strength = 'STRONG';
  else if (adx > 20) signal.strength = 'MODERATE';
  
  // Determine trend direction using moving averages
  if (currentPrice > sma20 && sma20 > sma50) {
    signal.direction = 'UPTREND';
    signal.action = 'BUY';
  } else if (currentPrice < sma20 && sma20 < sma50) {
    signal.direction = 'DOWNTREND';
    signal.action = 'SELL';
  }
  
  // Combine strength and direction
  if (signal.strength === 'STRONG' || signal.strength === 'VERY_STRONG') {
    if (signal.action === 'BUY') signal.action = 'STRONG_BUY';
    if (signal.action === 'SELL') signal.action = 'STRONG_SELL';
  }
  
  return signal;
}

/**
 * Custom Signal: Multi-Timeframe Signal
 * Analyzes multiple timeframes for confluence
 */
export async function generateMultiTimeframeSignal(symbol) {
  const analyzer = new TechnicalAnalyzer();
  
  // Analyze different timeframes
  const signals = {
    '5m': await analyzer.calculateIndicators(symbol, '5m'),
    '15m': await analyzer.calculateIndicators(symbol, '15m'),
    '1h': await analyzer.calculateIndicators(symbol, '1h'),
    '4h': await analyzer.calculateIndicators(symbol, '4h')
  };
  
  // Count bullish signals across timeframes
  let bullishCount = 0;
  let bearishCount = 0;
  
  Object.values(signals).forEach(tf => {
    if (tf.rsi.value > 50) bullishCount++;
    else bearishCount++;
    
    if (tf.macd.histogram > 0) bullishCount++;
    else bearishCount++;
  });
  
  const total = bullishCount + bearishCount;
  const bullishPercentage = (bullishCount / total) * 100;
  
  return {
    timeframes: signals,
    bullishPercentage,
    bearishPercentage: 100 - bullishPercentage,
    action: bullishPercentage > 70 ? 'BUY' : 
            bullishPercentage < 30 ? 'SELL' : 'NEUTRAL',
    confidence: Math.abs(bullishPercentage - 50) / 50  // 0-1 scale
  };
}

/**
 * Example: How to integrate custom indicators into the bot
 */
export async function customAnalysisExample(symbol, priceData) {
  // Calculate custom indicators
  const vwap = calculateVWAP(priceData.prices, priceData.volumes);
  const fib = calculateFibonacci(priceData.high, priceData.low);
  const ichimoku = calculateIchimoku(
    priceData.highs, 
    priceData.lows, 
    priceData.closes
  );
  
  // Generate custom signals
  const momentumSignal = generateMomentumSignal(
    priceData.rsi,
    priceData.macd,
    priceData.stochastic
  );
  
  const trendSignal = generateTrendStrengthSignal(
    priceData.adx,
    priceData.sma20,
    priceData.sma50,
    priceData.currentPrice
  );
  
  // Combine signals
  const combinedScore = momentumSignal.score + 
    (trendSignal.action === 'STRONG_BUY' ? 3 : 
     trendSignal.action === 'BUY' ? 1 :
     trendSignal.action === 'SELL' ? -1 :
     trendSignal.action === 'STRONG_SELL' ? -3 : 0);
  
  return {
    symbol,
    customIndicators: { vwap, fib, ichimoku },
    momentumSignal,
    trendSignal,
    combinedScore,
    finalAction: combinedScore >= 3 ? 'BUY' :
                 combinedScore <= -3 ? 'SELL' : 'NEUTRAL',
    confidence: Math.min(Math.abs(combinedScore) / 6, 1)  // 0-1 scale
  };
}

/**
 * Example: Custom filter to reduce false signals
 */
export function applySignalFilters(signal, marketConditions) {
  const filters = {
    passed: [],
    failed: [],
    shouldTrade: true
  };
  
  // Filter 1: Volume confirmation
  if (marketConditions.volume > marketConditions.avgVolume * 1.5) {
    filters.passed.push('High volume confirmation');
  } else {
    filters.failed.push('Low volume - weak signal');
    filters.shouldTrade = false;
  }
  
  // Filter 2: Volatility check
  if (marketConditions.atr < marketConditions.avgATR * 2) {
    filters.passed.push('Normal volatility');
  } else {
    filters.failed.push('High volatility - risky conditions');
    filters.shouldTrade = false;
  }
  
  // Filter 3: Time of day (avoid low liquidity periods)
  const hour = new Date().getHours();
  if (hour >= 8 && hour <= 20) {  // 8 AM to 8 PM
    filters.passed.push('Active trading hours');
  } else {
    filters.failed.push('Low liquidity hours');
    // Don't block, but reduce confidence
    signal.confidence *= 0.7;
  }
  
  // Filter 4: Signal strength
  if (signal.strength >= 75) {
    filters.passed.push('Strong signal');
  } else if (signal.strength >= 60) {
    filters.passed.push('Moderate signal');
  } else {
    filters.failed.push('Weak signal');
    filters.shouldTrade = false;
  }
  
  return {
    ...signal,
    filters,
    shouldTrade: filters.shouldTrade
  };
}

/**
 * Usage example in bot.js:
 * 
 * import { customAnalysisExample, applySignalFilters } from './examples/custom-indicators.js';
 * 
 * async analyzeSymbol(symbol) {
 *   // Get standard analysis
 *   const standardAnalysis = await this.analyzer.calculateIndicators(symbol);
 *   
 *   // Add custom analysis
 *   const customAnalysis = await customAnalysisExample(symbol, priceData);
 *   
 *   // Apply filters
 *   const filteredSignal = applySignalFilters(customAnalysis, marketConditions);
 *   
 *   // Only trigger if all filters pass
 *   if (filteredSignal.shouldTrade) {
 *     await this.clicker.executeClick(filteredSignal.finalAction);
 *   }
 * }
 */

console.log('Custom indicators module loaded ✓');
console.log('Available functions:');
console.log('  - calculateVWAP()');
console.log('  - calculateFibonacci()');
console.log('  - calculateIchimoku()');
console.log('  - generateMomentumSignal()');
console.log('  - generateTrendStrengthSignal()');
console.log('  - generateMultiTimeframeSignal()');
console.log('  - applySignalFilters()');
