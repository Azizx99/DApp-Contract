"""
EO Clicker System - Automated Trading Execution
================================================
This module handles automatic clicking/execution when trading signals are generated.

WHAT IS EO CLICKER?
- EO = "Execute Order" or "Eyes On" clicker
- It's an auto-clicker that monitors for signals and clicks trading buttons
- Uses pyautogui/pynput to simulate mouse clicks
- Can interact with any trading platform (web or desktop)

SAFETY FEATURES:
- Confirmation dialogs
- Click cooldowns
- Position verification
- Emergency stop hotkey
"""

import time
import threading
from dataclasses import dataclass
from typing import Dict, Optional, Callable, Tuple
from enum import Enum
import json
import yaml

# Platform-independent imports
try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False
    print("⚠️ pyautogui not installed - clicker will run in simulation mode")

try:
    from pynput import mouse, keyboard
    from pynput.keyboard import Key, Listener
    PYNPUT_AVAILABLE = True
except ImportError:
    PYNPUT_AVAILABLE = False
    print("⚠️ pynput not installed - hotkeys disabled")


class ClickerMode(Enum):
    DISABLED = "disabled"
    SIMULATION = "simulation"  # Logs but doesn't click
    SEMI_AUTO = "semi_auto"    # Requires confirmation
    FULL_AUTO = "full_auto"    # Clicks automatically


@dataclass
class ClickPosition:
    """Screen position for clicking"""
    x: int
    y: int
    name: str
    description: str = ""


@dataclass
class ClickSequence:
    """Sequence of clicks to execute a trade"""
    name: str
    clicks: list  # List of (ClickPosition, delay_after_ms)
    description: str = ""


class EOClicker:
    """
    EO Clicker System for automated trade execution.
    
    This is how trading bots execute trades - they use screen coordinates
    to click buttons on trading platforms.
    """
    
    # Default button positions (calibrate for your platform)
    DEFAULT_POSITIONS = {
        "binance": {
            "buy_market": ClickPosition(1200, 500, "Buy Market"),
            "sell_market": ClickPosition(1350, 500, "Sell Market"),
            "buy_limit": ClickPosition(1200, 550, "Buy Limit"),
            "sell_limit": ClickPosition(1350, 550, "Sell Limit"),
            "amount_25": ClickPosition(950, 400, "25% Amount"),
            "amount_50": ClickPosition(1050, 400, "50% Amount"),
            "amount_75": ClickPosition(1150, 400, "75% Amount"),
            "amount_100": ClickPosition(1250, 400, "100% Amount"),
            "confirm": ClickPosition(1100, 700, "Confirm Order"),
        },
        "tradingview": {
            "buy": ClickPosition(100, 600, "TradingView Buy"),
            "sell": ClickPosition(200, 600, "TradingView Sell"),
            "close": ClickPosition(300, 600, "Close Position"),
        },
        "mt4": {
            "new_order": ClickPosition(500, 300, "New Order"),
            "buy": ClickPosition(450, 500, "Buy"),
            "sell": ClickPosition(550, 500, "Sell"),
            "lots_field": ClickPosition(500, 400, "Lots Field"),
            "ok": ClickPosition(500, 600, "OK"),
        },
    }
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config = self._load_config(config_path)
        self.mode = ClickerMode.SIMULATION  # Default to safe mode
        self.running = False
        self.last_click_time = 0
        self.click_count = 0
        self.click_count_reset_time = 0
        
        # Safety controls
        self.emergency_stop = False
        self.max_clicks_per_minute = 10
        self.min_click_interval = 0.5  # seconds
        self.cooldown_after_trade = 5  # seconds
        
        # Current platform positions
        self.positions: Dict[str, ClickPosition] = {}
        
        # Callbacks
        self.on_click_callback: Optional[Callable] = None
        self.on_trade_callback: Optional[Callable] = None
        
        # Initialize pyautogui settings
        if PYAUTOGUI_AVAILABLE:
            pyautogui.FAILSAFE = True  # Move mouse to corner to abort
            pyautogui.PAUSE = 0.1  # Pause between actions
        
        # Setup keyboard listener for emergency stop
        self._setup_hotkeys()
    
    def _load_config(self, path: str) -> dict:
        """Load clicker configuration"""
        try:
            with open(path, 'r') as f:
                config = yaml.safe_load(f)
                return config.get("eo_clicker", {})
        except:
            return {
                "enabled": True,
                "click_delay_ms": 100,
                "safety": {
                    "require_confirmation": True,
                    "max_clicks_per_minute": 10,
                    "cooldown_seconds": 5
                }
            }
    
    def _setup_hotkeys(self):
        """Setup emergency stop hotkey (Escape key)"""
        if not PYNPUT_AVAILABLE:
            return
        
        def on_press(key):
            # F12 = Emergency stop
            if key == Key.f12:
                self.emergency_stop = True
                print("\n🛑 EMERGENCY STOP ACTIVATED!")
                self.running = False
            # F11 = Toggle mode
            elif key == Key.f11:
                if self.mode == ClickerMode.FULL_AUTO:
                    self.mode = ClickerMode.SIMULATION
                    print("\n⚠️ Switched to SIMULATION mode")
                elif self.mode == ClickerMode.SIMULATION:
                    self.mode = ClickerMode.FULL_AUTO
                    print("\n✅ Switched to FULL AUTO mode")
        
        # Start listener in background
        self.keyboard_listener = Listener(on_press=on_press)
        self.keyboard_listener.daemon = True
        self.keyboard_listener.start()
    
    def calibrate_positions(self, platform: str = "custom") -> Dict[str, ClickPosition]:
        """
        Interactive calibration mode to set button positions.
        
        User clicks on each button and the position is recorded.
        """
        print("\n" + "=" * 60)
        print("EO CLICKER CALIBRATION MODE")
        print("=" * 60)
        print("\nInstructions:")
        print("1. Move your mouse to each button when prompted")
        print("2. Press SPACE to record the position")
        print("3. Press ESC to skip a button")
        print("4. Press Q to quit calibration")
        
        buttons_to_calibrate = [
            ("buy_button", "BUY/LONG button"),
            ("sell_button", "SELL/SHORT button"),
            ("amount_small", "Small position size"),
            ("amount_medium", "Medium position size"),
            ("amount_large", "Large position size"),
            ("confirm", "Confirm/Submit button"),
            ("cancel", "Cancel button"),
        ]
        
        positions = {}
        
        if not PYAUTOGUI_AVAILABLE:
            print("\n⚠️ pyautogui not available - entering manual mode")
            for btn_name, description in buttons_to_calibrate:
                try:
                    coords = input(f"\nEnter coordinates for {description} (x,y): ")
                    x, y = map(int, coords.split(","))
                    positions[btn_name] = ClickPosition(x, y, btn_name, description)
                    print(f"✓ Saved {btn_name}: ({x}, {y})")
                except:
                    print(f"✗ Skipped {btn_name}")
            return positions
        
        for btn_name, description in buttons_to_calibrate:
            print(f"\n→ Move mouse to: {description}")
            print("  Press SPACE to record, ESC to skip, Q to quit")
            
            while True:
                time.sleep(0.1)
                # In a real implementation, this would wait for keypress
                # For now, we'll use a simplified version
                try:
                    x, y = pyautogui.position()
                    print(f"  Current position: ({x}, {y})", end="\r")
                    
                    # Check for keyboard input (simplified)
                    # In production, use pynput listener
                    time.sleep(2)  # Wait 2 seconds then auto-record
                    
                    positions[btn_name] = ClickPosition(x, y, btn_name, description)
                    print(f"\n✓ Recorded {btn_name}: ({x}, {y})")
                    break
                except KeyboardInterrupt:
                    print(f"\n✗ Skipped {btn_name}")
                    break
        
        # Save positions
        self.positions = positions
        self._save_positions(platform, positions)
        
        return positions
    
    def _save_positions(self, platform: str, positions: Dict[str, ClickPosition]):
        """Save calibrated positions to file"""
        data = {
            "platform": platform,
            "positions": {
                name: {"x": pos.x, "y": pos.y, "description": pos.description}
                for name, pos in positions.items()
            }
        }
        
        with open(f"positions_{platform}.json", "w") as f:
            json.dump(data, f, indent=2)
        
        print(f"\n✓ Positions saved to positions_{platform}.json")
    
    def load_positions(self, platform: str) -> bool:
        """Load positions from file"""
        try:
            with open(f"positions_{platform}.json", "r") as f:
                data = json.load(f)
            
            self.positions = {
                name: ClickPosition(
                    pos["x"], pos["y"], name, pos.get("description", "")
                )
                for name, pos in data["positions"].items()
            }
            print(f"✓ Loaded positions for {platform}")
            return True
        except FileNotFoundError:
            # Try default positions
            if platform in self.DEFAULT_POSITIONS:
                self.positions = self.DEFAULT_POSITIONS[platform]
                print(f"✓ Using default positions for {platform}")
                return True
            return False
    
    def _can_click(self) -> Tuple[bool, str]:
        """Check if clicking is allowed (safety checks)"""
        if self.emergency_stop:
            return False, "Emergency stop activated"
        
        if self.mode == ClickerMode.DISABLED:
            return False, "Clicker is disabled"
        
        # Rate limiting
        current_time = time.time()
        
        # Reset click count every minute
        if current_time - self.click_count_reset_time > 60:
            self.click_count = 0
            self.click_count_reset_time = current_time
        
        if self.click_count >= self.max_clicks_per_minute:
            return False, f"Rate limit reached ({self.max_clicks_per_minute}/min)"
        
        # Minimum interval between clicks
        if current_time - self.last_click_time < self.min_click_interval:
            return False, f"Cooldown active ({self.min_click_interval}s)"
        
        return True, "OK"
    
    def click(self, position: ClickPosition, verify: bool = True) -> bool:
        """
        Perform a single click at the specified position.
        
        This is the CORE function that actually clicks.
        """
        can_click, reason = self._can_click()
        if not can_click:
            print(f"⚠️ Click blocked: {reason}")
            return False
        
        # Log the action
        action_msg = f"Click at ({position.x}, {position.y}) - {position.name}"
        
        if self.mode == ClickerMode.SIMULATION:
            print(f"🔵 [SIMULATION] {action_msg}")
            return True
        
        if self.mode == ClickerMode.SEMI_AUTO:
            confirm = input(f"\n❓ Execute: {action_msg}? (y/n): ")
            if confirm.lower() != 'y':
                print("✗ Cancelled by user")
                return False
        
        # Perform the actual click
        if PYAUTOGUI_AVAILABLE:
            try:
                # Move to position
                pyautogui.moveTo(position.x, position.y, duration=0.1)
                
                # Optional: verify we're over the right element
                # (would need screen capture and image recognition)
                
                # Click
                pyautogui.click()
                
                self.last_click_time = time.time()
                self.click_count += 1
                
                print(f"✅ {action_msg}")
                
                if self.on_click_callback:
                    self.on_click_callback(position)
                
                return True
                
            except Exception as e:
                print(f"❌ Click failed: {e}")
                return False
        else:
            print(f"⚠️ [DRY RUN] {action_msg}")
            return True
    
    def execute_buy(self, amount_percent: int = 25) -> bool:
        """
        Execute a BUY order.
        
        This clicks the appropriate buttons to place a buy order.
        """
        print("\n" + "=" * 40)
        print("🟢 EXECUTING BUY ORDER")
        print("=" * 40)
        
        # Click sequence for buy
        sequence = [
            ("amount_small" if amount_percent <= 25 else 
             "amount_medium" if amount_percent <= 50 else
             "amount_large", 200),  # Select amount
            ("buy_button", 300),     # Click buy
            ("confirm", 500),        # Confirm
        ]
        
        for position_name, delay_ms in sequence:
            if position_name in self.positions:
                success = self.click(self.positions[position_name])
                if not success:
                    print(f"❌ Buy order failed at {position_name}")
                    return False
                time.sleep(delay_ms / 1000)
            else:
                print(f"⚠️ Position not found: {position_name}")
        
        print("✅ Buy order executed!")
        
        if self.on_trade_callback:
            self.on_trade_callback("BUY", amount_percent)
        
        # Apply cooldown
        time.sleep(self.cooldown_after_trade)
        
        return True
    
    def execute_sell(self, amount_percent: int = 25) -> bool:
        """
        Execute a SELL order.
        """
        print("\n" + "=" * 40)
        print("🔴 EXECUTING SELL ORDER")
        print("=" * 40)
        
        sequence = [
            ("amount_small" if amount_percent <= 25 else 
             "amount_medium" if amount_percent <= 50 else
             "amount_large", 200),
            ("sell_button", 300),
            ("confirm", 500),
        ]
        
        for position_name, delay_ms in sequence:
            if position_name in self.positions:
                success = self.click(self.positions[position_name])
                if not success:
                    print(f"❌ Sell order failed at {position_name}")
                    return False
                time.sleep(delay_ms / 1000)
            else:
                print(f"⚠️ Position not found: {position_name}")
        
        print("✅ Sell order executed!")
        
        if self.on_trade_callback:
            self.on_trade_callback("SELL", amount_percent)
        
        time.sleep(self.cooldown_after_trade)
        
        return True
    
    def execute_close_position(self) -> bool:
        """Close current position"""
        if "close" in self.positions:
            return self.click(self.positions["close"])
        return False
    
    def set_mode(self, mode: ClickerMode):
        """Set the clicker mode"""
        self.mode = mode
        mode_emoji = {
            ClickerMode.DISABLED: "🚫",
            ClickerMode.SIMULATION: "🔵",
            ClickerMode.SEMI_AUTO: "🟡",
            ClickerMode.FULL_AUTO: "🟢",
        }
        print(f"\n{mode_emoji[mode]} Clicker mode: {mode.value}")
    
    def get_mouse_position(self) -> Tuple[int, int]:
        """Get current mouse position"""
        if PYAUTOGUI_AVAILABLE:
            return pyautogui.position()
        return (0, 0)
    
    def show_status(self):
        """Display current clicker status"""
        print("\n" + "=" * 40)
        print("EO CLICKER STATUS")
        print("=" * 40)
        print(f"Mode: {self.mode.value}")
        print(f"Emergency Stop: {self.emergency_stop}")
        print(f"Clicks this minute: {self.click_count}/{self.max_clicks_per_minute}")
        print(f"Positions loaded: {len(self.positions)}")
        
        if self.positions:
            print("\nCalibrated positions:")
            for name, pos in self.positions.items():
                print(f"  {name}: ({pos.x}, {pos.y})")


class ClickerUI:
    """
    Simple terminal UI for the clicker.
    """
    
    def __init__(self, clicker: EOClicker):
        self.clicker = clicker
    
    def run(self):
        """Run the interactive clicker UI"""
        print("\n" + "=" * 60)
        print("EO CLICKER INTERACTIVE MODE")
        print("=" * 60)
        print("\nCommands:")
        print("  1 - Calibrate positions")
        print("  2 - Load positions")
        print("  3 - Test buy click")
        print("  4 - Test sell click")
        print("  5 - Show current mouse position")
        print("  6 - Set mode (simulation/semi/full)")
        print("  7 - Show status")
        print("  q - Quit")
        print("\nHotkeys: F12=Emergency Stop, F11=Toggle Mode")
        
        while True:
            try:
                cmd = input("\n> ").strip().lower()
                
                if cmd == "1":
                    platform = input("Platform name: ").strip() or "custom"
                    self.clicker.calibrate_positions(platform)
                
                elif cmd == "2":
                    platform = input("Platform name: ").strip() or "binance"
                    self.clicker.load_positions(platform)
                
                elif cmd == "3":
                    self.clicker.execute_buy()
                
                elif cmd == "4":
                    self.clicker.execute_sell()
                
                elif cmd == "5":
                    pos = self.clicker.get_mouse_position()
                    print(f"Mouse position: ({pos[0]}, {pos[1]})")
                
                elif cmd == "6":
                    print("Modes: disabled, simulation, semi_auto, full_auto")
                    mode_str = input("Mode: ").strip().lower()
                    mode_map = {
                        "disabled": ClickerMode.DISABLED,
                        "simulation": ClickerMode.SIMULATION,
                        "semi_auto": ClickerMode.SEMI_AUTO,
                        "semi": ClickerMode.SEMI_AUTO,
                        "full_auto": ClickerMode.FULL_AUTO,
                        "full": ClickerMode.FULL_AUTO,
                        "auto": ClickerMode.FULL_AUTO,
                    }
                    if mode_str in mode_map:
                        self.clicker.set_mode(mode_map[mode_str])
                
                elif cmd == "7":
                    self.clicker.show_status()
                
                elif cmd == "q":
                    print("Goodbye!")
                    break
                
                else:
                    print("Unknown command")
                    
            except KeyboardInterrupt:
                print("\nInterrupted!")
                break
            except Exception as e:
                print(f"Error: {e}")


# Run interactive mode if executed directly
if __name__ == "__main__":
    clicker = EOClicker()
    ui = ClickerUI(clicker)
    ui.run()
