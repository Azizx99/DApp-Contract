import dotenv from 'dotenv';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

// Load environment variables
dotenv.config({ path: join(__dirname, '../.env') });

export const config = {
  // Symbols to monitor
  symbols: (process.env.SYMBOLS || 'BTCUSDT,ETHUSDT').split(',').map(s => s.trim()),
  
  // Analysis settings
  analysisInterval: parseInt(process.env.ANALYSIS_INTERVAL || '5', 10),
  
  // Signal thresholds
  buyThreshold: parseInt(process.env.BUY_THRESHOLD || '70', 10),
  sellThreshold: parseInt(process.env.SELL_THRESHOLD || '70', 10),
  
  // Auto-clicker settings
  enableAutoClick: process.env.ENABLE_AUTO_CLICK === 'true',
  clickDelay: parseInt(process.env.CLICK_DELAY_MS || '1000', 10),
  
  // Click coordinates
  buyClickX: parseInt(process.env.BUY_CLICK_X || '1200', 10),
  buyClickY: parseInt(process.env.BUY_CLICK_Y || '400', 10),
  sellClickX: parseInt(process.env.SELL_CLICK_X || '1200', 10),
  sellClickY: parseInt(process.env.SELL_CLICK_Y || '500', 10),
  
  // Server settings
  serverPort: parseInt(process.env.SERVER_PORT || '3000', 10),
  
  // TradingView settings
  tradingviewScreener: process.env.TRADINGVIEW_SCREENER || 'crypto',
  tradingviewExchange: process.env.TRADINGVIEW_EXCHANGE || 'BINANCE'
};
