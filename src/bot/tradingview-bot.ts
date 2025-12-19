/**
 * TradingView Analysis Bot
 * 
 * This bot analyzes TradingView charts and executes trades automatically
 * using multiple detection methods including webhooks, browser automation,
 * and an EO (Event-Observer) clicker system.
 */

import puppeteer, { Browser, Page } from 'puppeteer';
import express from 'express';
import { EventEmitter } from 'events';
import { loadConfig, BotConfig } from './config';

interface TradingSignal {
  symbol: string;
  timeframe: string;
  signalType: 'BUY' | 'SELL' | 'ALERT';
  strength: number; // 1-100
  timestamp: Date;
  indicator?: string;
  price?: number;
  message?: string;
}

interface SignalDetector {
  name: string;
  isActive: boolean;
  detect(): Promise<TradingSignal | null>;
}

/**
 * EO (Event-Observer) Clicker System
 * Monitors TradingView interface and automatically clicks when signals are detected
 */
class EOClickerSystem extends EventEmitter {
  private page: Page | null = null;
  private isMonitoring = false;
  private clickHandlers: Map<string, () => Promise<void>> = new Map();

  constructor() {
    super();
  }

  /**
   * Initialize the clicker system with a browser page
   */
  async initialize(page: Page) {
    this.page = page;
    await this.setupClickHandlers();
  }

  /**
   * Setup handlers for different signal types
   */
  private async setupClickHandlers() {
    if (!this.page) return;

    // Handler for BUY signals
    this.clickHandlers.set('BUY', async () => {
      try {
        // Look for buy button or order entry
        const buyButton = await this.page!.$('[data-name="order-entry-buy"]') ||
                          await this.page!.$('.buy-button') ||
                          await this.page!.$('button:has-text("Buy")');
        
        if (buyButton) {
          await buyButton.click();
          console.log('✅ Auto-clicked BUY button');
          this.emit('clicked', { type: 'BUY', timestamp: new Date() });
        }
      } catch (error) {
        console.error('Error clicking BUY:', error);
      }
    });

    // Handler for SELL signals
    this.clickHandlers.set('SELL', async () => {
      try {
        const sellButton = await this.page!.$('[data-name="order-entry-sell"]') ||
                          await this.page!.$('.sell-button') ||
                          await this.page!.$('button:has-text("Sell")');
        
        if (sellButton) {
          await sellButton.click();
          console.log('✅ Auto-clicked SELL button');
          this.emit('clicked', { type: 'SELL', timestamp: new Date() });
        }
      } catch (error) {
        console.error('Error clicking SELL:', error);
      }
    });
  }

  /**
   * Start monitoring for signals and auto-click
   */
  async startMonitoring() {
    if (!this.page || this.isMonitoring) return;
    
    this.isMonitoring = true;
    console.log('🔍 EO Clicker System: Monitoring started');

    // Monitor DOM changes for signal indicators
    await this.page.evaluate(() => {
      const observer = new MutationObserver((mutations) => {
        mutations.forEach((mutation) => {
          if (mutation.addedNodes.length) {
            mutation.addedNodes.forEach((node: any) => {
              // Detect alert popups
              if (node.classList?.contains('alert-popup') || 
                  node.classList?.contains('signal-indicator')) {
                window.dispatchEvent(new CustomEvent('tradingview-signal', {
                  detail: { type: 'ALERT', element: node }
                }));
              }
            });
          }
        });
      });

      observer.observe(document.body, {
        childList: true,
        subtree: true
      });
    });

    // Listen for custom events from the page
    this.page.on('console', (msg) => {
      const text = msg.text();
      if (text.includes('signal') || text.includes('alert')) {
        this.handleSignalDetection(text);
      }
    });
  }

  /**
   * Handle signal detection and trigger auto-click
   */
  private async handleSignalDetection(signalText: string) {
    const signalType = signalText.toUpperCase().includes('BUY') ? 'BUY' :
                      signalText.toUpperCase().includes('SELL') ? 'SELL' : null;
    
    if (signalType && this.clickHandlers.has(signalType)) {
      const handler = this.clickHandlers.get(signalType);
      if (handler) {
        await handler();
      }
    }
  }

  /**
   * Execute immediate click action for a signal
   */
  async executeClick(signal: TradingSignal) {
    if (!this.page) {
      console.error('Page not initialized');
      return;
    }

    const handler = this.clickHandlers.get(signal.signalType);
    if (handler) {
      console.log(`⚡ EO Clicker: Executing ${signal.signalType} click for ${signal.symbol}`);
      await handler();
    }
  }

  stopMonitoring() {
    this.isMonitoring = false;
    console.log('🛑 EO Clicker System: Monitoring stopped');
  }
}

/**
 * Webhook-based signal detector
 * Receives signals from TradingView alerts
 */
class WebhookSignalDetector implements SignalDetector {
  name = 'Webhook Detector';
  isActive = true;
  private signals: TradingSignal[] = [];

  async detect(): Promise<TradingSignal | null> {
    return this.signals.shift() || null;
  }

  addSignal(signal: TradingSignal) {
    this.signals.push(signal);
    console.log(`📨 Webhook signal received: ${signal.signalType} for ${signal.symbol}`);
  }
}

/**
 * Browser-based signal detector
 * Monitors TradingView charts directly
 */
class BrowserSignalDetector extends EventEmitter implements SignalDetector {
  name = 'Browser Detector';
  isActive = true;
  private page: Page | null = null;
  private monitoringInterval: NodeJS.Timeout | null = null;

  constructor(page: Page) {
    super();
    this.page = page;
  }

  async detect(): Promise<TradingSignal | null> {
    if (!this.page) return null;

    try {
      // Monitor indicator values
      const indicators = await this.page.evaluate(() => {
        const rsi = document.querySelector('[data-field="rsi"]')?.textContent;
        const macd = document.querySelector('[data-field="macd"]')?.textContent;
        const price = document.querySelector('[data-field="last-price"]')?.textContent;
        
        return { rsi, macd, price };
      });

      // Simple signal detection logic
      if (indicators.rsi) {
        const rsiValue = parseFloat(indicators.rsi);
        if (rsiValue < 30) {
          return {
            symbol: 'DETECTED',
            timeframe: '1m',
            signalType: 'BUY',
            strength: Math.round((30 - rsiValue) * 3.33),
            timestamp: new Date(),
            indicator: 'RSI',
            price: indicators.price ? parseFloat(indicators.price) : undefined
          };
        } else if (rsiValue > 70) {
          return {
            symbol: 'DETECTED',
            timeframe: '1m',
            signalType: 'SELL',
            strength: Math.round((rsiValue - 70) * 3.33),
            timestamp: new Date(),
            indicator: 'RSI',
            price: indicators.price ? parseFloat(indicators.price) : undefined
          };
        }
      }

      return null;
    } catch (error) {
      console.error('Error detecting signals:', error);
      return null;
    }
  }

  startMonitoring(intervalMs: number = 1000) {
    this.monitoringInterval = setInterval(async () => {
      const signal = await this.detect();
      if (signal) {
        // Emit signal event
        this.emit('signal', signal);
      }
    }, intervalMs);
  }

  stopMonitoring() {
    if (this.monitoringInterval) {
      clearInterval(this.monitoringInterval);
      this.monitoringInterval = null;
    }
  }
}

/**
 * Main TradingView Bot
 */
export class TradingViewBot {
  private browser: Browser | null = null;
  private page: Page | null = null;
  private eoClicker: EOClickerSystem;
  private detectors: SignalDetector[] = [];
  private webhookServer: express.Application | null = null;
  private isRunning = false;
  private config: BotConfig;

  constructor(config?: BotConfig) {
    this.config = config || loadConfig();
    this.eoClicker = new EOClickerSystem();
  }

  /**
   * Initialize the bot
   */
  async initialize() {
    console.log('🚀 Initializing TradingView Bot...');

    // Launch browser
    this.browser = await puppeteer.launch({
      headless: this.config.browser.headless,
      args: ['--no-sandbox', '--disable-setuid-sandbox'],
      defaultViewport: this.config.browser.viewport
    });

    this.page = await this.browser.newPage();
    
    // Set user agent to avoid detection
    await this.page.setUserAgent(this.config.browser.userAgent);

    // Initialize EO Clicker
    await this.eoClicker.initialize(this.page);

    // Initialize detectors
    const webhookDetector = new WebhookSignalDetector();
    const browserDetector = new BrowserSignalDetector(this.page);
    
    // Listen for browser detector signals
    if (this.config.detection.enableBrowserDetection) {
      browserDetector.on('signal', async (signal: TradingSignal) => {
        if (signal.strength >= this.config.detection.minSignalStrength) {
          console.log(`📊 Browser signal detected: ${signal.signalType} for ${signal.symbol}`);
          if (this.config.clicker.enableAutoClick) {
            await this.eoClicker.executeClick(signal);
          }
        }
      });
    }
    
    this.detectors.push(webhookDetector, browserDetector);

    // Setup webhook server
    await this.setupWebhookServer(webhookDetector);

    console.log('✅ Bot initialized successfully');
  }

  /**
   * Setup webhook server to receive TradingView alerts
   */
  private async setupWebhookServer(webhookDetector: WebhookSignalDetector) {
    this.webhookServer = express();
    this.webhookServer.use(express.json());

    this.webhookServer.post('/webhook', async (req, res) => {
      try {
        const alert = req.body;
        
        // Parse TradingView webhook format
        const signal: TradingSignal = {
          symbol: alert.symbol || alert.ticker || 'UNKNOWN',
          timeframe: alert.timeframe || '1m',
          signalType: this.parseSignalType(alert.message || alert.condition || ''),
          strength: this.calculateStrength(alert),
          timestamp: new Date(),
          message: alert.message,
          price: alert.price || parseFloat(alert.close) || undefined
        };

        webhookDetector.addSignal(signal);
        
        // Immediately execute click via EO Clicker
        await this.eoClicker.executeClick(signal);

        res.status(200).json({ success: true, signal });
      } catch (error) {
        console.error('Webhook error:', error);
        res.status(500).json({ error: 'Failed to process webhook' });
      }
    });

    const port = this.config.webhook.port;
    this.webhookServer.listen(port, () => {
      console.log(`📡 Webhook server listening on port ${port}`);
      console.log(`   Webhook URL: http://localhost:${port}${this.config.webhook.path}`);
    });
  }

  /**
   * Parse signal type from alert message
   */
  private parseSignalType(message: string): 'BUY' | 'SELL' | 'ALERT' {
    const upperMessage = message.toUpperCase();
    if (upperMessage.includes('BUY') || upperMessage.includes('LONG')) {
      return 'BUY';
    }
    if (upperMessage.includes('SELL') || upperMessage.includes('SHORT')) {
      return 'SELL';
    }
    return 'ALERT';
  }

  /**
   * Calculate signal strength
   */
  private calculateStrength(alert: any): number {
    // Simple strength calculation based on alert data
    return 50; // Default strength
  }

  /**
   * Navigate to a TradingView chart
   */
  async navigateToChart(symbol: string, exchange: string = 'BINANCE') {
    if (!this.page) {
      throw new Error('Bot not initialized');
    }

    const url = `https://www.tradingview.com/chart/?symbol=${exchange}:${symbol}`;
    console.log(`📊 Navigating to: ${url}`);
    
    await this.page.goto(url, { waitUntil: 'networkidle2' });
    
    // Wait for chart to load
    await this.page.waitForTimeout(3000);
    
    // Start monitoring
    await this.eoClicker.startMonitoring();
    
    console.log(`✅ Chart loaded for ${symbol}`);
  }

  /**
   * Start the bot
   */
  async start() {
    if (this.isRunning) {
      console.log('⚠️ Bot is already running');
      return;
    }

    this.isRunning = true;
    console.log('🎯 TradingView Bot started');

    // Start monitoring all detectors
    for (const detector of this.detectors) {
      if (detector instanceof BrowserSignalDetector && this.config.detection.enableBrowserDetection) {
        detector.startMonitoring(this.config.detection.checkInterval);
      }
    }

    // Listen for signals and execute clicks
    this.eoClicker.on('clicked', (data) => {
      console.log(`⚡ Click executed: ${JSON.stringify(data)}`);
    });
  }

  /**
   * Stop the bot
   */
  async stop() {
    this.isRunning = false;
    
    if (this.browser) {
      await this.browser.close();
    }
    
    this.eoClicker.stopMonitoring();
    
    console.log('🛑 Bot stopped');
  }

  /**
   * Get bot status
   */
  getStatus() {
    return {
      isRunning: this.isRunning,
      detectors: this.detectors.map(d => ({
        name: d.name,
        isActive: d.isActive
      })),
      eoClickerActive: this.eoClicker ? true : false
    };
  }
}

// Export for use
export default TradingViewBot;
