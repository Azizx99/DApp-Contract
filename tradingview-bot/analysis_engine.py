"""
Technical Analysis Engine
=========================
This module analyzes price data and generates trading signals.
It combines multiple indicators to produce high-confidence signals.

THE SECRET SAUCE:
- Most YouTube trading bots use MULTIPLE indicator confirmation
- They don't just look at RSI or MACD alone
- They combine 5-10 indicators and only signal when MOST agree
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
from datetime import datetime
import yaml


class SignalType(Enum):
    STRONG_BUY = "STRONG_BUY"
    BUY = "BUY"
    NEUTRAL = "NEUTRAL"
    SELL = "SELL"
    STRONG_SELL = "STRONG_SELL"


class SignalStrength(Enum):
    WEAK = 1
    MODERATE = 2
    STRONG = 3
    VERY_STRONG = 4


@dataclass
class IndicatorSignal:
    """Individual indicator signal"""
    name: str
    value: float
    signal: SignalType
    strength: SignalStrength
    reason: str


@dataclass
class TradingSignal:
    """Complete trading signal with all analysis"""
    symbol: str
    exchange: str
    timeframe: str
    timestamp: datetime
    
    # Overall signal
    signal: SignalType
    confidence: float  # 0-100
    strength: SignalStrength
    
    # Component signals
    indicator_signals: List[IndicatorSignal] = field(default_factory=list)
    
    # Price levels
    entry_price: float = 0
    stop_loss: float = 0
    take_profit_1: float = 0
    take_profit_2: float = 0
    take_profit_3: float = 0
    
    # Risk metrics
    risk_reward_ratio: float = 0
    position_size_percent: float = 0
    
    # Additional info
    notes: List[str] = field(default_factory=list)


class AnalysisEngine:
    """
    Multi-indicator analysis engine.
    
    This is how trading bots generate signals - they look at multiple
    indicators across multiple timeframes and only signal when there's
    strong confluence (agreement between indicators).
    """
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config = self._load_config(config_path)
        self.indicator_weights = {
            "rsi": 1.5,
            "macd": 1.5,
            "ema_cross": 2.0,
            "bollinger": 1.0,
            "stochastic": 1.0,
            "volume": 1.0,
            "supertrend": 1.5,
            "momentum": 1.0,
            "adx": 1.0,
            "support_resistance": 2.0,
        }
    
    def _load_config(self, path: str) -> dict:
        """Load configuration from YAML file"""
        try:
            with open(path, 'r') as f:
                return yaml.safe_load(f)
        except:
            return self._default_config()
    
    def _default_config(self) -> dict:
        """Default configuration if file not found"""
        return {
            "analysis": {
                "indicators": {
                    "rsi": {"enabled": True, "period": 14, "overbought": 70, "oversold": 30},
                    "macd": {"enabled": True, "fast": 12, "slow": 26, "signal": 9},
                    "ema": {"enabled": True, "periods": [9, 21, 50, 200]},
                    "bollinger": {"enabled": True, "period": 20, "std_dev": 2},
                    "stochastic": {"enabled": True, "k_period": 14, "d_period": 3},
                    "supertrend": {"enabled": True, "period": 10, "multiplier": 3},
                },
                "signals": {"min_confirmations": 3, "strength_threshold": 60}
            }
        }
    
    def analyze_rsi(self, rsi: float) -> IndicatorSignal:
        """
        Analyze RSI indicator.
        
        RSI Logic:
        - < 30: Oversold (potential buy)
        - > 70: Overbought (potential sell)
        - 30-70: Neutral zone
        """
        config = self.config["analysis"]["indicators"]["rsi"]
        
        if rsi <= 20:
            return IndicatorSignal(
                name="RSI",
                value=rsi,
                signal=SignalType.STRONG_BUY,
                strength=SignalStrength.VERY_STRONG,
                reason=f"RSI at {rsi:.1f} - Extremely oversold"
            )
        elif rsi <= config["oversold"]:
            return IndicatorSignal(
                name="RSI",
                value=rsi,
                signal=SignalType.BUY,
                strength=SignalStrength.STRONG,
                reason=f"RSI at {rsi:.1f} - Oversold territory"
            )
        elif rsi >= 80:
            return IndicatorSignal(
                name="RSI",
                value=rsi,
                signal=SignalType.STRONG_SELL,
                strength=SignalStrength.VERY_STRONG,
                reason=f"RSI at {rsi:.1f} - Extremely overbought"
            )
        elif rsi >= config["overbought"]:
            return IndicatorSignal(
                name="RSI",
                value=rsi,
                signal=SignalType.SELL,
                strength=SignalStrength.STRONG,
                reason=f"RSI at {rsi:.1f} - Overbought territory"
            )
        else:
            # Check for divergence zone
            if rsi < 40:
                return IndicatorSignal(
                    name="RSI",
                    value=rsi,
                    signal=SignalType.BUY,
                    strength=SignalStrength.WEAK,
                    reason=f"RSI at {rsi:.1f} - Approaching oversold"
                )
            elif rsi > 60:
                return IndicatorSignal(
                    name="RSI",
                    value=rsi,
                    signal=SignalType.SELL,
                    strength=SignalStrength.WEAK,
                    reason=f"RSI at {rsi:.1f} - Approaching overbought"
                )
            
            return IndicatorSignal(
                name="RSI",
                value=rsi,
                signal=SignalType.NEUTRAL,
                strength=SignalStrength.WEAK,
                reason=f"RSI at {rsi:.1f} - Neutral zone"
            )
    
    def analyze_macd(self, macd: float, signal: float, histogram: float = None) -> IndicatorSignal:
        """
        Analyze MACD indicator.
        
        MACD Logic:
        - MACD crosses above signal line = Bullish
        - MACD crosses below signal line = Bearish
        - Histogram growing = Trend strengthening
        """
        if histogram is None:
            histogram = macd - signal
        
        # Strong bullish: MACD above signal and both positive
        if macd > signal and macd > 0 and histogram > 0:
            return IndicatorSignal(
                name="MACD",
                value=macd,
                signal=SignalType.STRONG_BUY,
                strength=SignalStrength.STRONG,
                reason=f"MACD bullish crossover with positive momentum"
            )
        # Bullish: MACD crossing above signal
        elif macd > signal:
            return IndicatorSignal(
                name="MACD",
                value=macd,
                signal=SignalType.BUY,
                strength=SignalStrength.MODERATE,
                reason=f"MACD above signal line"
            )
        # Strong bearish: MACD below signal and both negative
        elif macd < signal and macd < 0 and histogram < 0:
            return IndicatorSignal(
                name="MACD",
                value=macd,
                signal=SignalType.STRONG_SELL,
                strength=SignalStrength.STRONG,
                reason=f"MACD bearish crossover with negative momentum"
            )
        # Bearish: MACD crossing below signal
        elif macd < signal:
            return IndicatorSignal(
                name="MACD",
                value=macd,
                signal=SignalType.SELL,
                strength=SignalStrength.MODERATE,
                reason=f"MACD below signal line"
            )
        else:
            return IndicatorSignal(
                name="MACD",
                value=macd,
                signal=SignalType.NEUTRAL,
                strength=SignalStrength.WEAK,
                reason=f"MACD neutral"
            )
    
    def analyze_ema_cross(
        self, 
        price: float,
        ema_fast: float, 
        ema_slow: float,
        ema_trend: float
    ) -> IndicatorSignal:
        """
        Analyze EMA crossovers.
        
        EMA Logic:
        - Price above EMA = Bullish
        - Fast EMA > Slow EMA = Bullish trend
        - All EMAs aligned = Strong trend
        """
        bullish_points = 0
        bearish_points = 0
        
        # Price vs fast EMA
        if price > ema_fast:
            bullish_points += 1
        else:
            bearish_points += 1
        
        # Fast vs slow EMA
        if ema_fast > ema_slow:
            bullish_points += 1
        else:
            bearish_points += 1
        
        # Price vs trend EMA (long term)
        if price > ema_trend:
            bullish_points += 1
        else:
            bearish_points += 1
        
        # EMAs alignment
        if ema_fast > ema_slow > ema_trend:
            bullish_points += 2
        elif ema_fast < ema_slow < ema_trend:
            bearish_points += 2
        
        if bullish_points >= 4:
            return IndicatorSignal(
                name="EMA Cross",
                value=ema_fast,
                signal=SignalType.STRONG_BUY,
                strength=SignalStrength.VERY_STRONG,
                reason="Perfect EMA alignment - Strong uptrend"
            )
        elif bullish_points >= 3:
            return IndicatorSignal(
                name="EMA Cross",
                value=ema_fast,
                signal=SignalType.BUY,
                strength=SignalStrength.STRONG,
                reason="EMAs bullish - Uptrend confirmed"
            )
        elif bearish_points >= 4:
            return IndicatorSignal(
                name="EMA Cross",
                value=ema_fast,
                signal=SignalType.STRONG_SELL,
                strength=SignalStrength.VERY_STRONG,
                reason="Perfect bearish EMA alignment - Strong downtrend"
            )
        elif bearish_points >= 3:
            return IndicatorSignal(
                name="EMA Cross",
                value=ema_fast,
                signal=SignalType.SELL,
                strength=SignalStrength.STRONG,
                reason="EMAs bearish - Downtrend confirmed"
            )
        else:
            return IndicatorSignal(
                name="EMA Cross",
                value=ema_fast,
                signal=SignalType.NEUTRAL,
                strength=SignalStrength.WEAK,
                reason="EMAs mixed - No clear trend"
            )
    
    def analyze_stochastic(self, k: float, d: float) -> IndicatorSignal:
        """
        Analyze Stochastic oscillator.
        
        Stochastic Logic:
        - K < 20 and K crosses above D = Buy
        - K > 80 and K crosses below D = Sell
        """
        if k <= 20 and d <= 20:
            if k > d:
                return IndicatorSignal(
                    name="Stochastic",
                    value=k,
                    signal=SignalType.STRONG_BUY,
                    strength=SignalStrength.STRONG,
                    reason=f"Stochastic oversold with bullish crossover"
                )
            return IndicatorSignal(
                name="Stochastic",
                value=k,
                signal=SignalType.BUY,
                strength=SignalStrength.MODERATE,
                reason=f"Stochastic in oversold zone"
            )
        elif k >= 80 and d >= 80:
            if k < d:
                return IndicatorSignal(
                    name="Stochastic",
                    value=k,
                    signal=SignalType.STRONG_SELL,
                    strength=SignalStrength.STRONG,
                    reason=f"Stochastic overbought with bearish crossover"
                )
            return IndicatorSignal(
                name="Stochastic",
                value=k,
                signal=SignalType.SELL,
                strength=SignalStrength.MODERATE,
                reason=f"Stochastic in overbought zone"
            )
        else:
            return IndicatorSignal(
                name="Stochastic",
                value=k,
                signal=SignalType.NEUTRAL,
                strength=SignalStrength.WEAK,
                reason=f"Stochastic neutral at {k:.1f}"
            )
    
    def analyze_volume(self, current_volume: float, avg_volume: float) -> IndicatorSignal:
        """
        Analyze volume.
        
        Volume Logic:
        - Volume > 2x average = Strong move confirmation
        - Volume < 0.5x average = Weak move, potential reversal
        """
        ratio = current_volume / avg_volume if avg_volume > 0 else 1
        
        if ratio >= 2.0:
            return IndicatorSignal(
                name="Volume",
                value=ratio,
                signal=SignalType.NEUTRAL,  # Volume alone doesn't give direction
                strength=SignalStrength.VERY_STRONG,
                reason=f"Very high volume ({ratio:.1f}x avg) - Strong conviction"
            )
        elif ratio >= 1.5:
            return IndicatorSignal(
                name="Volume",
                value=ratio,
                signal=SignalType.NEUTRAL,
                strength=SignalStrength.STRONG,
                reason=f"Above average volume ({ratio:.1f}x avg)"
            )
        elif ratio <= 0.5:
            return IndicatorSignal(
                name="Volume",
                value=ratio,
                signal=SignalType.NEUTRAL,
                strength=SignalStrength.WEAK,
                reason=f"Very low volume ({ratio:.1f}x avg) - Low conviction"
            )
        else:
            return IndicatorSignal(
                name="Volume",
                value=ratio,
                signal=SignalType.NEUTRAL,
                strength=SignalStrength.MODERATE,
                reason=f"Normal volume ({ratio:.1f}x avg)"
            )
    
    def analyze_adx(self, adx: float, plus_di: float = None, minus_di: float = None) -> IndicatorSignal:
        """
        Analyze ADX (trend strength).
        
        ADX Logic:
        - ADX > 25 = Trending market
        - ADX < 20 = Ranging/consolidating market
        - +DI > -DI = Bullish trend
        """
        trend_type = SignalType.NEUTRAL
        if plus_di and minus_di:
            if plus_di > minus_di:
                trend_type = SignalType.BUY
            else:
                trend_type = SignalType.SELL
        
        if adx >= 40:
            return IndicatorSignal(
                name="ADX",
                value=adx,
                signal=trend_type if trend_type != SignalType.NEUTRAL else SignalType.NEUTRAL,
                strength=SignalStrength.VERY_STRONG,
                reason=f"ADX at {adx:.1f} - Very strong trend"
            )
        elif adx >= 25:
            return IndicatorSignal(
                name="ADX",
                value=adx,
                signal=trend_type if trend_type != SignalType.NEUTRAL else SignalType.NEUTRAL,
                strength=SignalStrength.STRONG,
                reason=f"ADX at {adx:.1f} - Trending market"
            )
        elif adx >= 20:
            return IndicatorSignal(
                name="ADX",
                value=adx,
                signal=SignalType.NEUTRAL,
                strength=SignalStrength.MODERATE,
                reason=f"ADX at {adx:.1f} - Weak trend"
            )
        else:
            return IndicatorSignal(
                name="ADX",
                value=adx,
                signal=SignalType.NEUTRAL,
                strength=SignalStrength.WEAK,
                reason=f"ADX at {adx:.1f} - No trend (ranging)"
            )
    
    def generate_signal(self, analysis_data: dict) -> TradingSignal:
        """
        Generate a complete trading signal from TradingView analysis data.
        
        This is the MAIN function that combines all indicators to produce
        a final BUY/SELL signal with confidence level.
        """
        signals = []
        
        # Analyze each indicator
        if "rsi" in analysis_data:
            signals.append(self.analyze_rsi(analysis_data["rsi"]))
        
        if "macd" in analysis_data and "macd_signal" in analysis_data:
            signals.append(self.analyze_macd(
                analysis_data["macd"],
                analysis_data["macd_signal"]
            ))
        
        if all(k in analysis_data for k in ["price", "ema_20", "ema_50", "ema_200"]):
            signals.append(self.analyze_ema_cross(
                analysis_data["price"],
                analysis_data["ema_20"],
                analysis_data["ema_50"],
                analysis_data["ema_200"]
            ))
        
        if "stoch_k" in analysis_data and "stoch_d" in analysis_data:
            signals.append(self.analyze_stochastic(
                analysis_data["stoch_k"],
                analysis_data["stoch_d"]
            ))
        
        if "adx" in analysis_data:
            signals.append(self.analyze_adx(analysis_data["adx"]))
        
        # Calculate overall signal
        buy_score = 0
        sell_score = 0
        total_weight = 0
        
        for sig in signals:
            weight = self.indicator_weights.get(sig.name.lower().replace(" ", "_"), 1.0)
            weight *= sig.strength.value
            total_weight += weight
            
            if sig.signal in [SignalType.BUY, SignalType.STRONG_BUY]:
                buy_score += weight * (2 if sig.signal == SignalType.STRONG_BUY else 1)
            elif sig.signal in [SignalType.SELL, SignalType.STRONG_SELL]:
                sell_score += weight * (2 if sig.signal == SignalType.STRONG_SELL else 1)
        
        # Determine final signal
        if total_weight == 0:
            confidence = 0
            final_signal = SignalType.NEUTRAL
        else:
            buy_ratio = buy_score / total_weight
            sell_ratio = sell_score / total_weight
            
            if buy_ratio > sell_ratio:
                confidence = min(100, (buy_ratio - sell_ratio) * 100)
                if buy_ratio > 1.5:
                    final_signal = SignalType.STRONG_BUY
                elif buy_ratio > 0.8:
                    final_signal = SignalType.BUY
                else:
                    final_signal = SignalType.NEUTRAL
            elif sell_ratio > buy_ratio:
                confidence = min(100, (sell_ratio - buy_ratio) * 100)
                if sell_ratio > 1.5:
                    final_signal = SignalType.STRONG_SELL
                elif sell_ratio > 0.8:
                    final_signal = SignalType.SELL
                else:
                    final_signal = SignalType.NEUTRAL
            else:
                confidence = 0
                final_signal = SignalType.NEUTRAL
        
        # Determine strength
        if confidence >= 80:
            strength = SignalStrength.VERY_STRONG
        elif confidence >= 60:
            strength = SignalStrength.STRONG
        elif confidence >= 40:
            strength = SignalStrength.MODERATE
        else:
            strength = SignalStrength.WEAK
        
        # Calculate price levels
        price = analysis_data.get("price", 0)
        atr = analysis_data.get("atr", price * 0.02)  # Default 2% if no ATR
        
        if final_signal in [SignalType.BUY, SignalType.STRONG_BUY]:
            stop_loss = price - (atr * 1.5)
            take_profit_1 = price + (atr * 1)
            take_profit_2 = price + (atr * 2)
            take_profit_3 = price + (atr * 3)
        elif final_signal in [SignalType.SELL, SignalType.STRONG_SELL]:
            stop_loss = price + (atr * 1.5)
            take_profit_1 = price - (atr * 1)
            take_profit_2 = price - (atr * 2)
            take_profit_3 = price - (atr * 3)
        else:
            stop_loss = take_profit_1 = take_profit_2 = take_profit_3 = 0
        
        # Risk/reward calculation
        if stop_loss and take_profit_2:
            risk = abs(price - stop_loss)
            reward = abs(take_profit_2 - price)
            risk_reward = reward / risk if risk > 0 else 0
        else:
            risk_reward = 0
        
        return TradingSignal(
            symbol=analysis_data.get("symbol", "UNKNOWN"),
            exchange=analysis_data.get("exchange", "UNKNOWN"),
            timeframe=analysis_data.get("timeframe", "1H"),
            timestamp=datetime.now(),
            signal=final_signal,
            confidence=confidence,
            strength=strength,
            indicator_signals=signals,
            entry_price=price,
            stop_loss=stop_loss,
            take_profit_1=take_profit_1,
            take_profit_2=take_profit_2,
            take_profit_3=take_profit_3,
            risk_reward_ratio=risk_reward,
        )


# Test the analysis engine
if __name__ == "__main__":
    engine = AnalysisEngine()
    
    # Example analysis data (would come from TradingView)
    test_data = {
        "symbol": "BTCUSDT",
        "exchange": "BINANCE",
        "timeframe": "1H",
        "price": 42000,
        "rsi": 28,  # Oversold
        "macd": 150,
        "macd_signal": 100,
        "ema_20": 41500,
        "ema_50": 41000,
        "ema_200": 39000,
        "stoch_k": 15,
        "stoch_d": 12,
        "adx": 35,
        "atr": 800,
    }
    
    signal = engine.generate_signal(test_data)
    
    print("=" * 60)
    print("TRADING SIGNAL ANALYSIS")
    print("=" * 60)
    print(f"\nSymbol: {signal.symbol}")
    print(f"Signal: {signal.signal.value}")
    print(f"Confidence: {signal.confidence:.1f}%")
    print(f"Strength: {signal.strength.name}")
    print(f"\n💰 TRADE SETUP:")
    print(f"  Entry: ${signal.entry_price:,.2f}")
    print(f"  Stop Loss: ${signal.stop_loss:,.2f}")
    print(f"  Take Profit 1: ${signal.take_profit_1:,.2f}")
    print(f"  Take Profit 2: ${signal.take_profit_2:,.2f}")
    print(f"  Take Profit 3: ${signal.take_profit_3:,.2f}")
    print(f"  Risk/Reward: {signal.risk_reward_ratio:.2f}")
    print(f"\n📊 INDICATOR BREAKDOWN:")
    for ind in signal.indicator_signals:
        emoji = "🟢" if ind.signal in [SignalType.BUY, SignalType.STRONG_BUY] else \
                "🔴" if ind.signal in [SignalType.SELL, SignalType.STRONG_SELL] else "⚪"
        print(f"  {emoji} {ind.name}: {ind.signal.value} ({ind.strength.name})")
        print(f"     {ind.reason}")
