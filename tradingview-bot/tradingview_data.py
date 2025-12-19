"""
TradingView Data Fetcher
========================
This module fetches real-time data from TradingView using their unofficial API endpoints.
It can also connect to their WebSocket for real-time updates.

HOW TRADINGVIEW BOTS GET DATA:
1. TradingView Scanner API - Returns technical analysis data for any symbol
2. TradingView WebSocket - Real-time price updates
3. Chart Data API - Historical OHLCV data
"""

import json
import random
import string
import time
from typing import Dict, List, Optional, Any
import requests
import websocket
import threading
from dataclasses import dataclass
from enum import Enum


class Interval(Enum):
    """TradingView timeframe intervals"""
    M1 = "1"
    M5 = "5"
    M15 = "15"
    M30 = "30"
    H1 = "60"
    H2 = "120"
    H4 = "240"
    D1 = "1D"
    W1 = "1W"
    MN = "1M"


@dataclass
class TechnicalAnalysis:
    """Technical analysis summary from TradingView"""
    symbol: str
    exchange: str
    interval: str
    recommendation: str  # BUY, SELL, NEUTRAL, STRONG_BUY, STRONG_SELL
    buy_signals: int
    sell_signals: int
    neutral_signals: int
    
    # Oscillators
    rsi: float
    stochastic_k: float
    stochastic_d: float
    cci: float
    adx: float
    awesome_oscillator: float
    momentum: float
    macd_level: float
    macd_signal: float
    
    # Moving Averages
    ema_10: float
    ema_20: float
    ema_50: float
    ema_100: float
    ema_200: float
    sma_10: float
    sma_20: float
    sma_50: float
    sma_100: float
    sma_200: float
    
    # Price data
    open: float
    high: float
    low: float
    close: float
    volume: float
    change: float
    change_percent: float


class TradingViewAPI:
    """
    TradingView unofficial API client.
    
    This is how those YouTube bots fetch TradingView data - they use the same
    endpoints that the TradingView website uses internally.
    """
    
    # TradingView Scanner API endpoint
    SCAN_URL = "https://scanner.tradingview.com/{market}/scan"
    
    # Technical analysis indicators to fetch
    INDICATORS = [
        # Oscillators
        "Recommend.Other", "Recommend.All", "Recommend.MA",
        "RSI", "RSI[1]",
        "Stoch.K", "Stoch.D", "Stoch.K[1]", "Stoch.D[1]",
        "CCI20", "CCI20[1]",
        "ADX", "ADX+DI", "ADX-DI", "ADX+DI[1]", "ADX-DI[1]",
        "AO", "AO[1]", "AO[2]",
        "Mom", "Mom[1]",
        "MACD.macd", "MACD.signal",
        "Rec.Stoch.RSI", "Stoch.RSI.K",
        "Rec.WR", "W.R",
        "Rec.BBPower", "BBPower",
        "Rec.UO", "UO",
        
        # Moving Averages
        "EMA10", "EMA20", "EMA30", "EMA50", "EMA100", "EMA200",
        "SMA10", "SMA20", "SMA30", "SMA50", "SMA100", "SMA200",
        "Rec.Ichimoku", "Ichimoku.BLine",
        "Rec.VWMA", "VWMA",
        "Rec.HullMA9", "HullMA9",
        
        # Pivots
        "Pivot.M.Classic.S3", "Pivot.M.Classic.S2", "Pivot.M.Classic.S1",
        "Pivot.M.Classic.Middle",
        "Pivot.M.Classic.R1", "Pivot.M.Classic.R2", "Pivot.M.Classic.R3",
        
        # Price Data
        "open", "high", "low", "close", "volume",
        "change", "change_abs",
        "Volatility.D",
        
        # Additional
        "ATR", "High.All", "Low.All",
        "price_52_week_high", "price_52_week_low"
    ]
    
    # Market type mapping
    MARKETS = {
        "BINANCE": "crypto",
        "COINBASE": "crypto",
        "KRAKEN": "crypto",
        "FTX": "crypto",
        "NASDAQ": "america",
        "NYSE": "america",
        "AMEX": "america",
        "LSE": "uk",
        "TSE": "japan",
        "HKEX": "hongkong",
        "SSE": "china",
        "NSE": "india",
        "FOREX": "forex",
        "OANDA": "forex",
    }
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json",
            "Content-Type": "application/json",
        })
    
    def get_market(self, exchange: str) -> str:
        """Get the market type for an exchange"""
        return self.MARKETS.get(exchange.upper(), "america")
    
    def get_analysis(
        self, 
        symbol: str, 
        exchange: str = "BINANCE",
        interval: Interval = Interval.H1
    ) -> Optional[TechnicalAnalysis]:
        """
        Fetch technical analysis for a symbol.
        
        This is the MAIN method that TradingView bots use to get analysis data.
        It returns the same data you see on TradingView's technical analysis widget.
        """
        market = self.get_market(exchange)
        screener_symbol = f"{exchange}:{symbol}"
        
        # Build the request payload
        payload = {
            "symbols": {"tickers": [screener_symbol], "query": {"types": []}},
            "columns": self.INDICATORS
        }
        
        # Add interval to columns
        if interval != Interval.D1:
            payload["columns"] = [f"{col}|{interval.value}" if not col.startswith("Pivot") 
                                  else col for col in self.INDICATORS]
        
        url = self.SCAN_URL.format(market=market)
        
        try:
            response = self.session.post(url, json=payload, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if not data.get("data"):
                return None
            
            values = data["data"][0]["d"]
            
            # Parse the recommendation
            rec_value = values[1] if values[1] else 0  # Recommend.All
            if rec_value >= 0.5:
                recommendation = "STRONG_BUY"
            elif rec_value >= 0.1:
                recommendation = "BUY"
            elif rec_value <= -0.5:
                recommendation = "STRONG_SELL"
            elif rec_value <= -0.1:
                recommendation = "SELL"
            else:
                recommendation = "NEUTRAL"
            
            return TechnicalAnalysis(
                symbol=symbol,
                exchange=exchange,
                interval=interval.value,
                recommendation=recommendation,
                buy_signals=self._count_buy_signals(values),
                sell_signals=self._count_sell_signals(values),
                neutral_signals=self._count_neutral_signals(values),
                rsi=values[3] if values[3] else 50,
                stochastic_k=values[5] if values[5] else 50,
                stochastic_d=values[6] if values[6] else 50,
                cci=values[9] if values[9] else 0,
                adx=values[11] if values[11] else 0,
                awesome_oscillator=values[15] if values[15] else 0,
                momentum=values[18] if values[18] else 0,
                macd_level=values[20] if values[20] else 0,
                macd_signal=values[21] if values[21] else 0,
                ema_10=values[30] if len(values) > 30 and values[30] else 0,
                ema_20=values[31] if len(values) > 31 and values[31] else 0,
                ema_50=values[33] if len(values) > 33 and values[33] else 0,
                ema_100=values[34] if len(values) > 34 and values[34] else 0,
                ema_200=values[35] if len(values) > 35 and values[35] else 0,
                sma_10=values[36] if len(values) > 36 and values[36] else 0,
                sma_20=values[37] if len(values) > 37 and values[37] else 0,
                sma_50=values[39] if len(values) > 39 and values[39] else 0,
                sma_100=values[40] if len(values) > 40 and values[40] else 0,
                sma_200=values[41] if len(values) > 41 and values[41] else 0,
                open=values[52] if len(values) > 52 and values[52] else 0,
                high=values[53] if len(values) > 53 and values[53] else 0,
                low=values[54] if len(values) > 54 and values[54] else 0,
                close=values[55] if len(values) > 55 and values[55] else 0,
                volume=values[56] if len(values) > 56 and values[56] else 0,
                change=values[58] if len(values) > 58 and values[58] else 0,
                change_percent=values[57] if len(values) > 57 and values[57] else 0,
            )
            
        except Exception as e:
            print(f"Error fetching analysis for {symbol}: {e}")
            return None
    
    def _count_buy_signals(self, values: list) -> int:
        """Count the number of buy signals"""
        count = 0
        rec_indices = [0, 2, 22, 25, 28, 42, 44, 46]  # Recommendation indicators
        for idx in rec_indices:
            if len(values) > idx and values[idx] and values[idx] > 0:
                count += 1
        return count
    
    def _count_sell_signals(self, values: list) -> int:
        """Count the number of sell signals"""
        count = 0
        rec_indices = [0, 2, 22, 25, 28, 42, 44, 46]
        for idx in rec_indices:
            if len(values) > idx and values[idx] and values[idx] < 0:
                count += 1
        return count
    
    def _count_neutral_signals(self, values: list) -> int:
        """Count neutral signals"""
        rec_indices = [0, 2, 22, 25, 28, 42, 44, 46]
        total = len(rec_indices)
        buy = self._count_buy_signals(values)
        sell = self._count_sell_signals(values)
        return total - buy - sell
    
    def get_screener(
        self, 
        market: str = "crypto",
        filters: Optional[Dict] = None,
        sort_by: str = "volume",
        limit: int = 50
    ) -> List[Dict]:
        """
        Get screener results (like TradingView's stock screener).
        Useful for finding symbols with specific criteria.
        """
        url = self.SCAN_URL.format(market=market)
        
        payload = {
            "filter": filters or [],
            "options": {"lang": "en"},
            "symbols": {"query": {"types": []}, "tickers": []},
            "columns": ["name", "close", "change", "change_abs", "volume", 
                       "Recommend.All", "RSI", "MACD.macd"],
            "sort": {"sortBy": sort_by, "sortOrder": "desc"},
            "range": [0, limit]
        }
        
        try:
            response = self.session.post(url, json=payload, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            results = []
            for item in data.get("data", []):
                results.append({
                    "symbol": item["s"],
                    "close": item["d"][1],
                    "change": item["d"][2],
                    "change_abs": item["d"][3],
                    "volume": item["d"][4],
                    "recommendation": item["d"][5],
                    "rsi": item["d"][6],
                    "macd": item["d"][7],
                })
            return results
            
        except Exception as e:
            print(f"Error fetching screener: {e}")
            return []


class TradingViewWebSocket:
    """
    Real-time WebSocket connection to TradingView.
    
    This is how bots get LIVE price updates - they connect to the same
    WebSocket that the TradingView charts use.
    """
    
    WS_URL = "wss://data.tradingview.com/socket.io/websocket"
    
    def __init__(self, on_price_update=None):
        self.ws = None
        self.session_id = self._generate_session()
        self.chart_session = self._generate_session("cs_")
        self.on_price_update = on_price_update
        self.running = False
        self.subscribed_symbols = set()
    
    def _generate_session(self, prefix: str = "qs_") -> str:
        """Generate a random session ID like TradingView does"""
        chars = string.ascii_lowercase + string.digits
        return prefix + ''.join(random.choice(chars) for _ in range(12))
    
    def _create_message(self, func: str, params: list) -> str:
        """Create a TradingView WebSocket message"""
        msg = json.dumps({"m": func, "p": params})
        return f"~m~{len(msg)}~m~{msg}"
    
    def _parse_message(self, msg: str) -> Optional[Dict]:
        """Parse incoming WebSocket message"""
        try:
            # TradingView messages are prefixed with ~m~{length}~m~
            if "~m~" in msg:
                parts = msg.split("~m~")
                for part in parts:
                    if part.startswith("{"):
                        return json.loads(part)
        except:
            pass
        return None
    
    def _on_message(self, ws, message):
        """Handle incoming WebSocket messages"""
        data = self._parse_message(message)
        if data:
            if data.get("m") == "qsd":
                # Quote data update
                params = data.get("p", [])
                if len(params) >= 2:
                    quote_data = params[1]
                    if "v" in quote_data:
                        symbol = quote_data.get("n", "")
                        price_data = quote_data["v"]
                        if self.on_price_update:
                            self.on_price_update({
                                "symbol": symbol,
                                "price": price_data.get("lp"),
                                "change": price_data.get("ch"),
                                "change_percent": price_data.get("chp"),
                                "volume": price_data.get("volume"),
                                "bid": price_data.get("bid"),
                                "ask": price_data.get("ask"),
                            })
    
    def _on_open(self, ws):
        """Handle WebSocket connection open"""
        # Initialize session
        ws.send(self._create_message("set_auth_token", ["unauthorized_user_token"]))
        ws.send(self._create_message("quote_create_session", [self.session_id]))
        
        # Subscribe to symbols
        for symbol in self.subscribed_symbols:
            ws.send(self._create_message(
                "quote_add_symbols",
                [self.session_id, symbol, {"flags": ["force_permission"]}]
            ))
    
    def _on_error(self, ws, error):
        """Handle WebSocket errors"""
        print(f"WebSocket error: {error}")
    
    def _on_close(self, ws, close_status_code, close_msg):
        """Handle WebSocket close"""
        print("WebSocket connection closed")
        self.running = False
    
    def subscribe(self, symbol: str, exchange: str = "BINANCE"):
        """Subscribe to real-time updates for a symbol"""
        full_symbol = f"{exchange}:{symbol}"
        self.subscribed_symbols.add(full_symbol)
        
        if self.ws and self.running:
            self.ws.send(self._create_message(
                "quote_add_symbols",
                [self.session_id, full_symbol, {"flags": ["force_permission"]}]
            ))
    
    def connect(self):
        """Start the WebSocket connection"""
        self.running = True
        self.ws = websocket.WebSocketApp(
            self.WS_URL,
            on_message=self._on_message,
            on_open=self._on_open,
            on_error=self._on_error,
            on_close=self._on_close
        )
        
        # Run in a separate thread
        thread = threading.Thread(target=self.ws.run_forever)
        thread.daemon = True
        thread.start()
    
    def disconnect(self):
        """Stop the WebSocket connection"""
        self.running = False
        if self.ws:
            self.ws.close()


# Example usage and testing
if __name__ == "__main__":
    # Create API client
    api = TradingViewAPI()
    
    # Get technical analysis for Bitcoin
    print("=" * 60)
    print("FETCHING TRADINGVIEW ANALYSIS FOR BTCUSDT")
    print("=" * 60)
    
    analysis = api.get_analysis("BTCUSDT", "BINANCE", Interval.H1)
    
    if analysis:
        print(f"\nSymbol: {analysis.symbol}")
        print(f"Exchange: {analysis.exchange}")
        print(f"Interval: {analysis.interval}")
        print(f"\n📊 RECOMMENDATION: {analysis.recommendation}")
        print(f"Buy Signals: {analysis.buy_signals}")
        print(f"Sell Signals: {analysis.sell_signals}")
        print(f"Neutral: {analysis.neutral_signals}")
        print(f"\n📈 OSCILLATORS:")
        print(f"  RSI: {analysis.rsi:.2f}")
        print(f"  Stochastic K: {analysis.stochastic_k:.2f}")
        print(f"  MACD: {analysis.macd_level:.4f}")
        print(f"  Momentum: {analysis.momentum:.4f}")
        print(f"\n📉 MOVING AVERAGES:")
        print(f"  EMA 20: {analysis.ema_20:.2f}")
        print(f"  EMA 50: {analysis.ema_50:.2f}")
        print(f"  EMA 200: {analysis.ema_200:.2f}")
        print(f"\n💰 PRICE DATA:")
        print(f"  Close: {analysis.close:.2f}")
        print(f"  Change: {analysis.change_percent:.2f}%")
        print(f"  Volume: {analysis.volume:,.0f}")
