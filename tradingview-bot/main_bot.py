"""
TradingView Analysis Bot - Main Controller
==========================================
This is the MAIN bot that coordinates everything:
1. Fetches data from TradingView
2. Analyzes it with multiple indicators
3. Generates trading signals
4. Executes trades via EO Clicker

HOW THIS BOT WORKS (like the YouTube bots):
1. Connects to TradingView's data feeds
2. Runs technical analysis on multiple timeframes
3. Waits for confluence (multiple indicators agreeing)
4. When signal strength is high enough, triggers EO Clicker
5. EO Clicker automatically clicks the BUY/SELL buttons

RUN: python main_bot.py
"""

import time
import yaml
import logging
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import threading
import json

# Import our modules
from tradingview_data import TradingViewAPI, TradingViewWebSocket, Interval, TechnicalAnalysis
from analysis_engine import AnalysisEngine, TradingSignal, SignalType, SignalStrength
from eo_clicker import EOClicker, ClickerMode

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class BotState(Enum):
    STOPPED = "stopped"
    RUNNING = "running"
    PAUSED = "paused"
    ERROR = "error"


@dataclass
class TradeRecord:
    """Record of executed trades"""
    timestamp: datetime
    symbol: str
    signal: SignalType
    confidence: float
    entry_price: float
    stop_loss: float
    take_profit: float
    executed: bool
    notes: str = ""


class TradingViewBot:
    """
    Main TradingView Analysis Bot.
    
    This bot does what you saw on YouTube:
    1. Monitors symbols in real-time
    2. Analyzes with multiple indicators
    3. Auto-clicks to execute trades
    """
    
    def __init__(self, config_path: str = "config.yaml"):
        logger.info("Initializing TradingView Analysis Bot...")
        
        # Load configuration
        self.config = self._load_config(config_path)
        
        # Initialize components
        self.tv_api = TradingViewAPI()
        self.tv_ws = None  # Will be initialized if needed
        self.analysis_engine = AnalysisEngine(config_path)
        self.clicker = EOClicker(config_path)
        
        # Bot state
        self.state = BotState.STOPPED
        self.running = False
        
        # Trading state
        self.current_positions: Dict[str, str] = {}  # symbol -> position type
        self.trade_history: List[TradeRecord] = []
        self.daily_trades = 0
        self.daily_pnl = 0
        
        # Signal tracking
        self.last_signals: Dict[str, TradingSignal] = {}
        self.signal_cooldowns: Dict[str, float] = {}
        
        # Settings
        self.min_confidence = self.config.get("analysis", {}).get("signals", {}).get("strength_threshold", 60)
        self.signal_cooldown = 60  # seconds between signals for same symbol
        self.max_daily_trades = self.config.get("risk", {}).get("max_daily_trades", 20)
        
        logger.info("Bot initialized successfully!")
    
    def _load_config(self, path: str) -> dict:
        """Load bot configuration"""
        try:
            with open(path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.warning(f"Could not load config: {e}, using defaults")
            return {
                "symbols": [
                    {"symbol": "BTCUSDT", "exchange": "BINANCE", "timeframes": ["1h"]},
                ],
                "analysis": {"signals": {"strength_threshold": 60, "min_confirmations": 3}},
                "eo_clicker": {"enabled": True},
                "risk": {"max_daily_trades": 20},
                "refresh_rate": 10,
            }
    
    def _can_trade(self, symbol: str) -> tuple[bool, str]:
        """Check if we can trade this symbol"""
        # Daily trade limit
        if self.daily_trades >= self.max_daily_trades:
            return False, "Daily trade limit reached"
        
        # Signal cooldown
        if symbol in self.signal_cooldowns:
            time_since = time.time() - self.signal_cooldowns[symbol]
            if time_since < self.signal_cooldown:
                return False, f"Cooldown active ({self.signal_cooldown - time_since:.0f}s remaining)"
        
        # Already in position
        if symbol in self.current_positions:
            return False, f"Already in {self.current_positions[symbol]} position"
        
        return True, "OK"
    
    def fetch_and_analyze(self, symbol: str, exchange: str, timeframe: str) -> Optional[TradingSignal]:
        """
        Fetch data from TradingView and generate a signal.
        
        This is the CORE loop that runs continuously.
        """
        # Convert timeframe string to Interval enum
        interval_map = {
            "1m": Interval.M1, "5m": Interval.M5, "15m": Interval.M15,
            "30m": Interval.M30, "1h": Interval.H1, "2h": Interval.H2,
            "4h": Interval.H4, "1d": Interval.D1, "1w": Interval.W1,
        }
        interval = interval_map.get(timeframe.lower(), Interval.H1)
        
        # Fetch TradingView analysis
        analysis = self.tv_api.get_analysis(symbol, exchange, interval)
        
        if not analysis:
            logger.warning(f"Could not fetch analysis for {symbol}")
            return None
        
        # Convert to analysis engine format
        analysis_data = {
            "symbol": symbol,
            "exchange": exchange,
            "timeframe": timeframe,
            "price": analysis.close,
            "rsi": analysis.rsi,
            "macd": analysis.macd_level,
            "macd_signal": analysis.macd_signal,
            "ema_20": analysis.ema_20,
            "ema_50": analysis.ema_50,
            "ema_200": analysis.ema_200,
            "stoch_k": analysis.stochastic_k,
            "stoch_d": analysis.stochastic_d,
            "adx": analysis.adx,
            "atr": analysis.close * 0.02,  # Estimate ATR as 2% of price
            "volume": analysis.volume,
            "tv_recommendation": analysis.recommendation,
        }
        
        # Generate signal
        signal = self.analysis_engine.generate_signal(analysis_data)
        
        # Add TradingView's own recommendation as a note
        signal.notes.append(f"TradingView says: {analysis.recommendation}")
        signal.notes.append(f"TV Buy signals: {analysis.buy_signals}, Sell: {analysis.sell_signals}")
        
        return signal
    
    def on_signal(self, signal: TradingSignal):
        """
        Handle a new trading signal.
        
        This is called whenever a signal is generated.
        If the signal is strong enough, it triggers the EO Clicker.
        """
        symbol = signal.symbol
        
        # Check if signal is actionable
        if signal.signal == SignalType.NEUTRAL:
            return
        
        if signal.confidence < self.min_confidence:
            logger.info(f"[{symbol}] Signal too weak: {signal.signal.value} ({signal.confidence:.1f}%)")
            return
        
        can_trade, reason = self._can_trade(symbol)
        if not can_trade:
            logger.info(f"[{symbol}] Cannot trade: {reason}")
            return
        
        # We have an actionable signal!
        self._display_signal(signal)
        
        # Check if clicker is enabled
        if not self.config.get("eo_clicker", {}).get("enabled", False):
            logger.info(f"[{symbol}] EO Clicker disabled - signal not executed")
            self._record_trade(signal, executed=False, notes="Clicker disabled")
            return
        
        # Execute via EO Clicker
        success = self._execute_signal(signal)
        
        if success:
            self.signal_cooldowns[symbol] = time.time()
            self.daily_trades += 1
            self.current_positions[symbol] = signal.signal.value
            self._record_trade(signal, executed=True)
        else:
            self._record_trade(signal, executed=False, notes="Execution failed")
    
    def _execute_signal(self, signal: TradingSignal) -> bool:
        """Execute a signal via EO Clicker"""
        logger.info(f"🎯 Executing {signal.signal.value} for {signal.symbol}")
        
        # Determine position size based on confidence
        if signal.confidence >= 80:
            amount_percent = 50
        elif signal.confidence >= 70:
            amount_percent = 35
        else:
            amount_percent = 25
        
        # Execute based on signal type
        if signal.signal in [SignalType.BUY, SignalType.STRONG_BUY]:
            return self.clicker.execute_buy(amount_percent)
        elif signal.signal in [SignalType.SELL, SignalType.STRONG_SELL]:
            return self.clicker.execute_sell(amount_percent)
        
        return False
    
    def _display_signal(self, signal: TradingSignal):
        """Display a trading signal in the console"""
        # Color codes
        if signal.signal in [SignalType.BUY, SignalType.STRONG_BUY]:
            emoji = "🟢"
            color = "\033[92m"  # Green
        elif signal.signal in [SignalType.SELL, SignalType.STRONG_SELL]:
            emoji = "🔴"
            color = "\033[91m"  # Red
        else:
            emoji = "⚪"
            color = "\033[0m"
        
        reset = "\033[0m"
        
        print("\n" + "=" * 60)
        print(f"{emoji} {color}TRADING SIGNAL: {signal.signal.value}{reset}")
        print("=" * 60)
        print(f"Symbol: {signal.symbol} ({signal.exchange})")
        print(f"Timeframe: {signal.timeframe}")
        print(f"Confidence: {signal.confidence:.1f}%")
        print(f"Strength: {signal.strength.name}")
        print(f"\n💰 TRADE SETUP:")
        print(f"  Entry: ${signal.entry_price:,.2f}")
        print(f"  Stop Loss: ${signal.stop_loss:,.2f}")
        print(f"  TP1: ${signal.take_profit_1:,.2f}")
        print(f"  TP2: ${signal.take_profit_2:,.2f}")
        print(f"  TP3: ${signal.take_profit_3:,.2f}")
        print(f"  R:R Ratio: {signal.risk_reward_ratio:.2f}")
        print(f"\n📊 INDICATORS:")
        for ind in signal.indicator_signals:
            ind_emoji = "🟢" if ind.signal in [SignalType.BUY, SignalType.STRONG_BUY] else \
                       "🔴" if ind.signal in [SignalType.SELL, SignalType.STRONG_SELL] else "⚪"
            print(f"  {ind_emoji} {ind.name}: {ind.signal.value}")
        if signal.notes:
            print(f"\n📝 NOTES:")
            for note in signal.notes:
                print(f"  • {note}")
        print("=" * 60 + "\n")
    
    def _record_trade(self, signal: TradingSignal, executed: bool, notes: str = ""):
        """Record a trade in history"""
        record = TradeRecord(
            timestamp=signal.timestamp,
            symbol=signal.symbol,
            signal=signal.signal,
            confidence=signal.confidence,
            entry_price=signal.entry_price,
            stop_loss=signal.stop_loss,
            take_profit=signal.take_profit_2,
            executed=executed,
            notes=notes
        )
        self.trade_history.append(record)
        
        # Save to file
        self._save_trade_history()
    
    def _save_trade_history(self):
        """Save trade history to JSON file"""
        history = [{
            "timestamp": t.timestamp.isoformat(),
            "symbol": t.symbol,
            "signal": t.signal.value,
            "confidence": t.confidence,
            "entry_price": t.entry_price,
            "stop_loss": t.stop_loss,
            "take_profit": t.take_profit,
            "executed": t.executed,
            "notes": t.notes
        } for t in self.trade_history[-100:]]  # Keep last 100
        
        with open("trade_history.json", "w") as f:
            json.dump(history, f, indent=2)
    
    def run(self):
        """
        Main bot loop.
        
        This is where the magic happens - continuous monitoring and analysis.
        """
        logger.info("=" * 60)
        logger.info("STARTING TRADINGVIEW ANALYSIS BOT")
        logger.info("=" * 60)
        
        self.running = True
        self.state = BotState.RUNNING
        
        symbols = self.config.get("symbols", [])
        refresh_rate = self.config.get("refresh_rate", 10)
        
        logger.info(f"Monitoring {len(symbols)} symbols")
        logger.info(f"Refresh rate: {refresh_rate} seconds")
        logger.info(f"Min confidence: {self.min_confidence}%")
        logger.info(f"EO Clicker: {'Enabled' if self.config.get('eo_clicker', {}).get('enabled') else 'Disabled'}")
        logger.info("-" * 60)
        
        # Setup EO Clicker
        platform = self.config.get("eo_clicker", {}).get("platform", "binance")
        self.clicker.load_positions(platform)
        
        # Default to simulation mode for safety
        self.clicker.set_mode(ClickerMode.SIMULATION)
        
        iteration = 0
        
        try:
            while self.running:
                iteration += 1
                
                if self.state == BotState.PAUSED:
                    time.sleep(1)
                    continue
                
                logger.info(f"\n[Scan #{iteration}] {datetime.now().strftime('%H:%M:%S')}")
                
                # Analyze each symbol
                for symbol_config in symbols:
                    symbol = symbol_config["symbol"]
                    exchange = symbol_config.get("exchange", "BINANCE")
                    timeframes = symbol_config.get("timeframes", ["1h"])
                    
                    # Analyze each timeframe
                    for tf in timeframes:
                        try:
                            signal = self.fetch_and_analyze(symbol, exchange, tf)
                            
                            if signal:
                                self.last_signals[f"{symbol}_{tf}"] = signal
                                self.on_signal(signal)
                            
                        except Exception as e:
                            logger.error(f"Error analyzing {symbol} {tf}: {e}")
                        
                        time.sleep(0.5)  # Small delay between requests
                
                # Status update
                active_signals = sum(1 for s in self.last_signals.values() 
                                    if s.signal != SignalType.NEUTRAL)
                logger.info(f"Active signals: {active_signals}, Trades today: {self.daily_trades}")
                
                # Wait before next scan
                time.sleep(refresh_rate)
                
        except KeyboardInterrupt:
            logger.info("\nBot stopped by user")
        except Exception as e:
            logger.error(f"Bot error: {e}")
            self.state = BotState.ERROR
        finally:
            self.running = False
            self.state = BotState.STOPPED
            logger.info("Bot stopped")
    
    def stop(self):
        """Stop the bot"""
        logger.info("Stopping bot...")
        self.running = False
    
    def pause(self):
        """Pause the bot"""
        self.state = BotState.PAUSED
        logger.info("Bot paused")
    
    def resume(self):
        """Resume the bot"""
        self.state = BotState.RUNNING
        logger.info("Bot resumed")
    
    def get_status(self) -> dict:
        """Get current bot status"""
        return {
            "state": self.state.value,
            "running": self.running,
            "daily_trades": self.daily_trades,
            "current_positions": self.current_positions,
            "active_signals": len([s for s in self.last_signals.values() 
                                  if s.signal != SignalType.NEUTRAL]),
            "clicker_mode": self.clicker.mode.value,
        }


def main():
    """Main entry point"""
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║       TRADINGVIEW ANALYSIS BOT WITH EO CLICKER           ║
    ║                                                          ║
    ║  This bot:                                               ║
    ║  • Fetches real-time data from TradingView               ║
    ║  • Analyzes with multiple technical indicators           ║
    ║  • Generates high-confidence trading signals             ║
    ║  • Auto-executes trades via EO Clicker                   ║
    ║                                                          ║
    ║  SAFETY: Running in SIMULATION mode by default           ║
    ║  Press F11 to toggle full-auto mode                      ║
    ║  Press F12 for emergency stop                            ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # Create and run bot
    bot = TradingViewBot("config.yaml")
    
    # Run in a thread so we can handle commands
    bot_thread = threading.Thread(target=bot.run)
    bot_thread.daemon = True
    bot_thread.start()
    
    # Simple command interface
    print("\nCommands: status, pause, resume, auto, sim, stop")
    
    while bot.running or bot_thread.is_alive():
        try:
            cmd = input().strip().lower()
            
            if cmd == "status":
                status = bot.get_status()
                print(f"\n📊 Status: {json.dumps(status, indent=2)}\n")
            
            elif cmd == "pause":
                bot.pause()
            
            elif cmd == "resume":
                bot.resume()
            
            elif cmd == "auto":
                bot.clicker.set_mode(ClickerMode.FULL_AUTO)
                print("⚠️ Full auto mode enabled - bot will execute trades!")
            
            elif cmd == "sim":
                bot.clicker.set_mode(ClickerMode.SIMULATION)
                print("✅ Simulation mode - trades will be logged but not executed")
            
            elif cmd == "stop":
                bot.stop()
                break
            
        except KeyboardInterrupt:
            bot.stop()
            break
        except EOFError:
            # No input available (non-interactive mode)
            time.sleep(1)
    
    print("\nBot shutdown complete.")


if __name__ == "__main__":
    main()
