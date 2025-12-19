/**
 * Bot Runner - Main entry point for the TradingView Bot
 */

import TradingViewBot from './tradingview-bot';

async function main() {
  const bot = new TradingViewBot();

  try {
    // Initialize bot
    await bot.initialize();

    // Navigate to a chart (example: BTC/USDT)
    await bot.navigateToChart('BTCUSDT', 'BINANCE');

    // Start the bot
    await bot.start();

    // Keep running
    console.log('\n🤖 Bot is running. Press Ctrl+C to stop.\n');
    console.log('📋 Bot Status:', bot.getStatus());
    console.log('\n💡 To test webhook:');
    console.log('   curl -X POST http://localhost:3000/webhook \\');
    console.log('     -H "Content-Type: application/json" \\');
    console.log('     -d \'{"symbol":"BTCUSDT","message":"BUY signal detected","price":50000}\'');

    // Handle graceful shutdown
    process.on('SIGINT', async () => {
      console.log('\n\n🛑 Shutting down bot...');
      await bot.stop();
      process.exit(0);
    });

  } catch (error) {
    console.error('❌ Error:', error);
    await bot.stop();
    process.exit(1);
  }
}

// Run if executed directly
if (import.meta.url === `file://${process.argv[1]}`) {
  main();
}

export { main };
