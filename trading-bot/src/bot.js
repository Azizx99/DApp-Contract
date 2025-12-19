import puppeteer from 'puppeteer';
import cron from 'node-cron';
import chalk from 'chalk';
import { config } from './config.js';
import { TechnicalAnalyzer } from './analyzer.js';
import { AutoClicker } from './clicker.js';
import { broadcastSignal, updateStatus } from './server.js';

class TradingViewBot {
  constructor() {
    this.browser = null;
    this.page = null;
    this.analyzer = new TechnicalAnalyzer();
    this.clicker = new AutoClicker();
    this.signals = [];
    this.isRunning = false;
  }

  async initialize() {
    console.log(chalk.blue('🚀 Initializing TradingView Bot...'));
    
    // Launch browser in headless mode
    this.browser = await puppeteer.launch({
      headless: 'new',
      args: [
        '--no-sandbox',
        '--disable-setuid-sandbox',
        '--disable-dev-shm-usage',
        '--disable-accelerated-2d-canvas',
        '--disable-gpu'
      ]
    });

    this.page = await this.browser.newPage();
    await this.page.setViewport({ width: 1920, height: 1080 });
    
    console.log(chalk.green('✓ Browser initialized'));
    this.isRunning = true;
    updateStatus('running', 'Bot initialized and ready');
  }

  async analyzeSymbol(symbol) {
    try {
      console.log(chalk.cyan(`\n📈 Analyzing ${symbol}...`));
      
      // Method 1: Scrape TradingView's technical analysis widget
      const analysis = await this.scrapeTechnicalAnalysis(symbol);
      
      // Method 2: Calculate indicators programmatically
      const indicators = await this.analyzer.calculateIndicators(symbol);
      
      // Combine both methods for more accurate signals
      const signal = this.generateSignal(symbol, analysis, indicators);
      
      if (signal.action !== 'NEUTRAL') {
        console.log(chalk.bold.yellow(`\n🔔 SIGNAL DETECTED: ${signal.action} for ${symbol}`));
        console.log(chalk.yellow(`   Strength: ${signal.strength}%`));
        console.log(chalk.yellow(`   Indicators Agreement: ${signal.agreementCount}/${signal.totalIndicators}`));
        
        // Store signal
        this.signals.push({
          ...signal,
          timestamp: new Date().toISOString()
        });
        
        // Broadcast to web clients
        broadcastSignal(signal);
        
        // Execute auto-click if enabled
        if (config.enableAutoClick) {
          await this.clicker.executeClick(signal.action);
        }
      } else {
        console.log(chalk.gray(`   No strong signal for ${symbol}`));
      }
      
      return signal;
      
    } catch (error) {
      console.error(chalk.red(`❌ Error analyzing ${symbol}:`), error.message);
      return null;
    }
  }

  async scrapeTechnicalAnalysis(symbol) {
    try {
      // Navigate to TradingView technical analysis page
      const exchange = config.tradingviewExchange;
      const screener = config.tradingviewScreener;
      const url = `https://www.tradingview.com/symbols/${symbol}/technicals/`;
      
      await this.page.goto(url, { waitUntil: 'networkidle2', timeout: 30000 });
      
      // Wait for technical analysis widget to load
      await this.page.waitForSelector('.speedometerSignal-pyzN--tL', { timeout: 10000 }).catch(() => {});
      
      // Extract technical analysis data
      const analysis = await this.page.evaluate(() => {
        const result = {
          summary: { buy: 0, sell: 0, neutral: 0 },
          oscillators: { buy: 0, sell: 0, neutral: 0 },
          movingAverages: { buy: 0, sell: 0, neutral: 0 },
          indicators: []
        };
        
        // Try to extract summary values
        try {
          // Look for technical ratings
          const summaryElements = document.querySelectorAll('.speedometerSignal-pyzN--tL');
          if (summaryElements.length > 0) {
            summaryElements.forEach((el) => {
              const text = el.textContent.toLowerCase();
              if (text.includes('buy')) result.summary.buy++;
              else if (text.includes('sell')) result.summary.sell++;
              else result.summary.neutral++;
            });
          }
          
          // Extract individual indicator values
          const rows = document.querySelectorAll('tr[class*="row"]');
          rows.forEach((row) => {
            const cells = row.querySelectorAll('td');
            if (cells.length >= 3) {
              const name = cells[0]?.textContent?.trim();
              const value = cells[1]?.textContent?.trim();
              const signal = cells[2]?.textContent?.trim();
              
              if (name && signal) {
                result.indicators.push({ name, value, signal });
                
                const signalLower = signal.toLowerCase();
                if (signalLower.includes('buy')) {
                  result.oscillators.buy++;
                } else if (signalLower.includes('sell')) {
                  result.oscillators.sell++;
                } else {
                  result.oscillators.neutral++;
                }
              }
            }
          });
        } catch (e) {
          console.error('Error extracting data:', e);
        }
        
        return result;
      });
      
      return analysis;
      
    } catch (error) {
      console.error(chalk.red('Error scraping TradingView:'), error.message);
      // Return default analysis
      return {
        summary: { buy: 0, sell: 0, neutral: 0 },
        oscillators: { buy: 0, sell: 0, neutral: 0 },
        movingAverages: { buy: 0, sell: 0, neutral: 0 },
        indicators: []
      };
    }
  }

  generateSignal(symbol, analysis, indicators) {
    // Calculate total indicators
    const totalOscillators = analysis.oscillators.buy + analysis.oscillators.sell + analysis.oscillators.neutral;
    const totalMA = analysis.movingAverages.buy + analysis.movingAverages.sell + analysis.movingAverages.neutral;
    const total = totalOscillators + totalMA;
    
    // Calculate buy/sell percentages
    const buyCount = analysis.oscillators.buy + analysis.movingAverages.buy;
    const sellCount = analysis.oscillators.sell + analysis.movingAverages.sell;
    
    const buyPercentage = total > 0 ? (buyCount / total) * 100 : 0;
    const sellPercentage = total > 0 ? (sellCount / total) * 100 : 0;
    
    // Determine action based on thresholds
    let action = 'NEUTRAL';
    let strength = 0;
    
    if (buyPercentage >= config.buyThreshold) {
      action = 'BUY';
      strength = Math.round(buyPercentage);
    } else if (sellPercentage >= config.sellThreshold) {
      action = 'SELL';
      strength = Math.round(sellPercentage);
    }
    
    return {
      symbol,
      action,
      strength,
      buyPercentage: Math.round(buyPercentage),
      sellPercentage: Math.round(sellPercentage),
      agreementCount: action === 'BUY' ? buyCount : sellCount,
      totalIndicators: total,
      oscillators: analysis.oscillators,
      movingAverages: analysis.movingAverages,
      indicators: analysis.indicators,
      calculatedIndicators: indicators
    };
  }

  async analyzeAllSymbols() {
    console.log(chalk.bold.blue('\n' + '='.repeat(60)));
    console.log(chalk.bold.blue('Starting analysis cycle...'));
    console.log(chalk.bold.blue('='.repeat(60)));
    
    updateStatus('analyzing', `Analyzing ${config.symbols.length} symbols`);
    
    for (const symbol of config.symbols) {
      await this.analyzeSymbol(symbol);
      // Small delay between symbols to avoid rate limiting
      await new Promise(resolve => setTimeout(resolve, 2000));
    }
    
    updateStatus('running', 'Analysis complete, waiting for next cycle');
    console.log(chalk.bold.green('\n✓ Analysis cycle complete\n'));
  }

  scheduleAnalysis() {
    // Run analysis every N minutes
    const interval = config.analysisInterval;
    console.log(chalk.blue(`📅 Scheduling analysis every ${interval} minutes`));
    
    // Run immediately on start
    this.analyzeAllSymbols();
    
    // Then schedule recurring analysis
    cron.schedule(`*/${interval} * * * *`, () => {
      if (this.isRunning) {
        this.analyzeAllSymbols();
      }
    });
  }

  async stop() {
    console.log(chalk.yellow('⏹️  Stopping bot...'));
    this.isRunning = false;
    if (this.browser) {
      await this.browser.close();
    }
    updateStatus('stopped', 'Bot stopped');
  }

  getRecentSignals(limit = 10) {
    return this.signals.slice(-limit).reverse();
  }
}

// Singleton instance
let botInstance = null;

export async function startBot() {
  if (!botInstance) {
    botInstance = new TradingViewBot();
    await botInstance.initialize();
    botInstance.scheduleAnalysis();
  }
  return botInstance;
}

export function getBot() {
  return botInstance;
}
