#!/usr/bin/env python3
"""
TradingView Bot Demo
====================
This demo shows exactly how the bot works - step by step.
Run this to understand the entire flow.
"""

import time
from datetime import datetime

def print_header(text):
    print("\n" + "=" * 70)
    print(f" {text}")
    print("=" * 70)

def print_step(num, text):
    print(f"\n{'─' * 70}")
    print(f" STEP {num}: {text}")
    print(f"{'─' * 70}")

def demo():
    print("""
    ╔══════════════════════════════════════════════════════════════════════╗
    ║                                                                      ║
    ║         🤖 TRADINGVIEW ANALYSIS BOT - DEMO                           ║
    ║                                                                      ║
    ║    This demo explains exactly how YouTube trading bots work          ║
    ║                                                                      ║
    ╚══════════════════════════════════════════════════════════════════════╝
    """)
    
    input("Press Enter to start the demo...")
    
    # ========================================================================
    print_header("HOW TRADINGVIEW BOTS FETCH DATA")
    # ========================================================================
    
    print("""
    TradingView has an UNOFFICIAL API that the website uses internally.
    Bots send requests to this API to get the same data you see on charts.
    
    The API endpoint:
    ┌────────────────────────────────────────────────────────────────┐
    │  POST https://scanner.tradingview.com/{market}/scan            │
    │                                                                │
    │  Markets: crypto, america, forex, uk, japan, india, etc.       │
    └────────────────────────────────────────────────────────────────┘
    """)
    
    input("Press Enter to see live data fetch...")
    
    print_step(1, "FETCHING DATA FROM TRADINGVIEW")
    
    # Import and use the TradingView API
    from tradingview_data import TradingViewAPI, Interval
    
    api = TradingViewAPI()
    
    print("\n    📡 Connecting to TradingView Scanner API...")
    print("    📊 Requesting technical analysis for BTCUSDT...")
    
    analysis = api.get_analysis("BTCUSDT", "BINANCE", Interval.H1)
    
    if analysis:
        print(f"""
    ✅ Data received from TradingView:
    
    ┌─────────────────────────────────────────────────────────────────┐
    │ Symbol: {analysis.symbol:12} Exchange: {analysis.exchange:15}   │
    │ Interval: {analysis.interval}                                        │
    ├─────────────────────────────────────────────────────────────────┤
    │ PRICE DATA:                                                     │
    │   Close:  ${analysis.close:>12,.2f}                              │
    │   Change: {analysis.change_percent:>12.2f}%                              │
    │   Volume: {analysis.volume:>12,.0f}                              │
    ├─────────────────────────────────────────────────────────────────┤
    │ OSCILLATORS:                                                    │
    │   RSI:         {analysis.rsi:>8.2f}  {'🔴 Overbought' if analysis.rsi > 70 else '🟢 Oversold' if analysis.rsi < 30 else '⚪ Neutral':20}│
    │   Stoch K:     {analysis.stochastic_k:>8.2f}                                    │
    │   MACD:        {analysis.macd_level:>8.4f}                                    │
    │   Momentum:    {analysis.momentum:>8.4f}                                    │
    ├─────────────────────────────────────────────────────────────────┤
    │ MOVING AVERAGES:                                                │
    │   EMA 20:  ${analysis.ema_20:>12,.2f}                              │
    │   EMA 50:  ${analysis.ema_50:>12,.2f}                              │
    │   EMA 200: ${analysis.ema_200:>12,.2f}                              │
    ├─────────────────────────────────────────────────────────────────┤
    │ TRADINGVIEW RECOMMENDATION: {analysis.recommendation:15}              │
    │   Buy Signals:    {analysis.buy_signals:3}                                       │
    │   Sell Signals:   {analysis.sell_signals:3}                                       │
    │   Neutral:        {analysis.neutral_signals:3}                                       │
    └─────────────────────────────────────────────────────────────────┘
        """)
    else:
        print("    ⚠️ Could not fetch data (network issue)")
    
    input("\nPress Enter to see signal generation...")
    
    # ========================================================================
    print_step(2, "ANALYZING WITH MULTIPLE INDICATORS")
    # ========================================================================
    
    print("""
    The SECRET of these bots: They don't use just ONE indicator!
    
    They combine MULTIPLE indicators and only signal when MOST AGREE.
    This is called "CONFLUENCE" - the more indicators agreeing, 
    the higher the confidence.
    """)
    
    from analysis_engine import AnalysisEngine, SignalType
    
    engine = AnalysisEngine()
    
    if analysis:
        # Prepare data for analysis
        analysis_data = {
            "symbol": analysis.symbol,
            "exchange": analysis.exchange,
            "timeframe": "1H",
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
            "atr": analysis.close * 0.02,
        }
        
        print("\n    🔬 Running multi-indicator analysis...")
        
        signal = engine.generate_signal(analysis_data)
        
        # Show each indicator's verdict
        print("""
    ┌─────────────────────────────────────────────────────────────────┐
    │                    INDICATOR BREAKDOWN                          │
    ├─────────────────────────────────────────────────────────────────┤""")
        
        for ind in signal.indicator_signals:
            emoji = "🟢" if ind.signal in [SignalType.BUY, SignalType.STRONG_BUY] else \
                   "🔴" if ind.signal in [SignalType.SELL, SignalType.STRONG_SELL] else "⚪"
            print(f"    │ {emoji} {ind.name:15} → {ind.signal.value:15} ({ind.strength.name:10}) │")
            print(f"    │    └─ {ind.reason[:50]:50} │")
        
        print("""    └─────────────────────────────────────────────────────────────────┘""")
        
        # Show final verdict
        if signal.signal in [SignalType.BUY, SignalType.STRONG_BUY]:
            signal_emoji = "🟢"
            signal_color = "\033[92m"
        elif signal.signal in [SignalType.SELL, SignalType.STRONG_SELL]:
            signal_emoji = "🔴"
            signal_color = "\033[91m"
        else:
            signal_emoji = "⚪"
            signal_color = "\033[0m"
        
        print(f"""
    ┌─────────────────────────────────────────────────────────────────┐
    │                    FINAL SIGNAL                                 │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                 │
    │        {signal_emoji} {signal_color}{signal.signal.value:^15}\033[0m                          │
    │                                                                 │
    │        Confidence: {signal.confidence:5.1f}%                                  │
    │        Strength:   {signal.strength.name:15}                       │
    │                                                                 │
    └─────────────────────────────────────────────────────────────────┘
        """)
        
        if signal.signal != SignalType.NEUTRAL:
            print(f"""
    ┌─────────────────────────────────────────────────────────────────┐
    │                    TRADE SETUP                                  │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                 │
    │   💰 Entry Price:     ${signal.entry_price:>12,.2f}               │
    │   🛑 Stop Loss:       ${signal.stop_loss:>12,.2f}               │
    │   🎯 Take Profit 1:   ${signal.take_profit_1:>12,.2f}               │
    │   🎯 Take Profit 2:   ${signal.take_profit_2:>12,.2f}               │
    │   🎯 Take Profit 3:   ${signal.take_profit_3:>12,.2f}               │
    │                                                                 │
    │   📊 Risk/Reward:     {signal.risk_reward_ratio:>12.2f}               │
    │                                                                 │
    └─────────────────────────────────────────────────────────────────┘
            """)
    
    input("\nPress Enter to see the EO Clicker system...")
    
    # ========================================================================
    print_step(3, "EO CLICKER - AUTO EXECUTION")
    # ========================================================================
    
    print("""
    EO Clicker = "Execute Order" Clicker
    
    When a high-confidence signal is generated, the EO Clicker:
    
    1. Moves the mouse to pre-calibrated button positions
    2. Clicks the BUY or SELL button
    3. Selects position size
    4. Clicks confirm
    
    All in < 500ms!
    
    ┌─────────────────────────────────────────────────────────────────┐
    │                    CLICK SEQUENCE                               │
    ├─────────────────────────────────────────────────────────────────┤
    │                                                                 │
    │   1. Move to Amount Button   ──→  Click (100ms delay)           │
    │   2. Move to BUY/SELL Button ──→  Click (200ms delay)           │
    │   3. Move to Confirm Button  ──→  Click (300ms delay)           │
    │                                                                 │
    │   Total execution time: ~600ms                                  │
    │                                                                 │
    └─────────────────────────────────────────────────────────────────┘
    
    SAFETY FEATURES:
    ✓ F12 = Emergency stop
    ✓ F11 = Toggle simulation mode
    ✓ Rate limiting (max 10 clicks/minute)
    ✓ Cooldown between trades
    ✓ Mouse-to-corner abort (pyautogui failsafe)
    """)
    
    from eo_clicker import EOClicker, ClickerMode
    
    clicker = EOClicker()
    clicker.set_mode(ClickerMode.SIMULATION)
    
    input("\nPress Enter to see a SIMULATED trade execution...")
    
    print("\n    🎯 Signal received: STRONG_BUY")
    print("    💰 Executing via EO Clicker...")
    print()
    
    # Simulate the click sequence
    steps = [
        ("Moving to position size button...", 0.3),
        ("Clicking 25% amount...", 0.2),
        ("Moving to BUY button...", 0.3),
        ("Clicking BUY...", 0.2),
        ("Moving to confirm button...", 0.3),
        ("Clicking CONFIRM...", 0.2),
    ]
    
    for step, delay in steps:
        print(f"    🔵 [SIMULATION] {step}")
        time.sleep(delay)
    
    print("\n    ✅ Trade execution complete (SIMULATION MODE)")
    
    # ========================================================================
    print_header("COMPLETE BOT FLOW")
    # ========================================================================
    
    print("""
    Here's the complete flow of how these YouTube bots work:

    ┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
    │                  │    │                  │    │                  │
    │   TRADINGVIEW    │───▶│  ANALYSIS        │───▶│  EO CLICKER      │
    │   DATA FEED      │    │  ENGINE          │    │  EXECUTION       │
    │                  │    │                  │    │                  │
    └──────────────────┘    └──────────────────┘    └──────────────────┘
           │                        │                        │
           ▼                        ▼                        ▼
    ┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
    │ • RSI            │    │ • Check each     │    │ • Move mouse     │
    │ • MACD           │    │   indicator      │    │ • Click buttons  │
    │ • EMAs           │    │ • Calculate      │    │ • Execute trade  │
    │ • Stochastic     │    │   confluence     │    │ • Log results    │
    │ • Volume         │    │ • Generate       │    │                  │
    │ • ADX            │    │   signal if      │    │                  │
    │ • etc...         │    │   confident      │    │                  │
    └──────────────────┘    └──────────────────┘    └──────────────────┘

    The bot runs this cycle every few seconds, monitoring for opportunities.
    """)
    
    print_header("DEMO COMPLETE")
    
    print("""
    To run the full bot:
    
        python main_bot.py
    
    Commands while running:
    • 'status' - Show bot status
    • 'auto'   - Enable auto-trading (be careful!)
    • 'sim'    - Return to simulation mode
    • 'pause'  - Pause the bot
    • 'stop'   - Stop the bot
    
    Files:
    • config.yaml       - Edit settings here
    • trade_history.json - Your trade history
    • bot.log           - Bot logs
    
    ⚠️  REMEMBER: Start in SIMULATION mode and paper trade first!
    """)

if __name__ == "__main__":
    demo()
