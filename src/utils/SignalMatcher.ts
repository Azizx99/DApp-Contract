export class SignalMatcher {
  private offset: number = 0;
  private lastSyncTime: number = 0;
  // Sync valid for 1 minute
  private readonly SYNC_VALIDITY_MS = 60 * 1000; 

  constructor(
    private binanceFetcher: () => Promise<number>,
    private eoBrokerFetcher: () => Promise<number>
  ) {}

  /**
   * Synchronizes the price difference between Binance and EO Broker.
   * Should be called periodically or before processing a signal.
   */
  async sync(): Promise<void> {
    try {
      const [binancePrice, eoPrice] = await Promise.all([
        this.binanceFetcher(),
        this.eoBrokerFetcher()
      ]);

      // Calculate the difference: EO - Binance
      // Example: EO (1.1050) - Binance (1.1040) = +0.0010
      this.offset = eoPrice - binancePrice;
      this.lastSyncTime = Date.now();
      
      console.log(`[SignalMatcher] Synced. Binance: ${binancePrice}, EO: ${eoPrice}, Offset: ${this.offset.toFixed(5)}`);
    } catch (error) {
      console.error("[SignalMatcher] Failed to sync prices:", error);
      throw error;
    }
  }

  /**
   * Adjusts a signal price from Binance to match the EO Broker context.
   * @param binanceSignalPrice The price level from the Binance signal (e.g. entry, TP, SL)
   * @returns The adjusted price for EO Broker
   */
  getAdjustedPrice(binanceSignalPrice: number): number {
    if (Date.now() - this.lastSyncTime > this.SYNC_VALIDITY_MS) {
      console.warn("[SignalMatcher] Warning: Price offset might be stale. Call sync() first.");
    }
    return binanceSignalPrice + this.offset;
  }

  /**
   * Checks if the current spread/difference is within a safe trading threshold.
   * @param maxAllowedDiff Maximum allowed absolute difference to consider safe
   */
  isSafeToTrade(maxAllowedDiff: number = 0.0020): boolean {
    return Math.abs(this.offset) <= maxAllowedDiff;
  }
}

// Example usage / Mock implementation
export async function createDemoMatcher() {
  // Mock Binance API (EUR/USDT)
  const mockBinance = async () => 1.0500 + (Math.random() * 0.0010);
  
  // Mock EO Broker API (EUR/USD) - slightly different due to USDT/USD peg or spread
  const mockEO = async () => 1.0515 + (Math.random() * 0.0010);

  const matcher = new SignalMatcher(mockBinance, mockEO);
  
  // Initial sync
  await matcher.sync();
  
  return matcher;
}
