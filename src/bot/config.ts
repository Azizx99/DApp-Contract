/**
 * Bot Configuration
 */

export interface BotConfig {
  // TradingView settings
  tradingView: {
    defaultExchange: string;
    defaultSymbol: string;
    defaultTimeframe: string;
  };

  // Webhook settings
  webhook: {
    port: number;
    path: string;
  };

  // Browser automation settings
  browser: {
    headless: boolean;
    viewport: {
      width: number;
      height: number;
    };
    userAgent: string;
  };

  // Signal detection settings
  detection: {
    checkInterval: number; // milliseconds
    minSignalStrength: number; // 1-100
    enableBrowserDetection: boolean;
    enableWebhookDetection: boolean;
  };

  // EO Clicker settings
  clicker: {
    clickDelay: number; // milliseconds between clicks
    enableAutoClick: boolean;
    retryAttempts: number;
  };
}

export const defaultConfig: BotConfig = {
  tradingView: {
    defaultExchange: 'BINANCE',
    defaultSymbol: 'BTCUSDT',
    defaultTimeframe: '1m'
  },
  webhook: {
    port: parseInt(process.env.WEBHOOK_PORT || '3000'),
    path: '/webhook'
  },
  browser: {
    headless: process.env.NODE_ENV === 'production',
    viewport: {
      width: 1920,
      height: 1080
    },
    userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
  },
  detection: {
    checkInterval: 1000, // Check every second
    minSignalStrength: 30, // Minimum strength to act on signal
    enableBrowserDetection: true,
    enableWebhookDetection: true
  },
  clicker: {
    clickDelay: 100, // 100ms delay between clicks
    enableAutoClick: true,
    retryAttempts: 3
  }
};

export function loadConfig(): BotConfig {
  // In the future, this could load from a config file or environment variables
  return defaultConfig;
}
