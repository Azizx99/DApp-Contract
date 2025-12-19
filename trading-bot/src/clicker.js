import robot from 'robotjs';
import chalk from 'chalk';
import { config } from './config.js';

/**
 * AutoClicker System - Executes automated clicks when signals are detected
 * This is the "EO Clicker System" that triggers on trading signals
 */
export class AutoClicker {
  constructor() {
    this.lastClickTime = 0;
    this.clickHistory = [];
  }

  /**
   * Execute a click based on the signal action
   */
  async executeClick(action) {
    try {
      // Rate limiting - prevent clicking too frequently
      const now = Date.now();
      if (now - this.lastClickTime < config.clickDelay) {
        console.log(chalk.yellow('⏳ Click throttled - too soon since last click'));
        return false;
      }

      let x, y;
      
      if (action === 'BUY') {
        x = config.buyClickX;
        y = config.buyClickY;
        console.log(chalk.bold.green(`\n🖱️  AUTO-CLICK: BUY signal at (${x}, ${y})`));
      } else if (action === 'SELL') {
        x = config.sellClickX;
        y = config.sellClickY;
        console.log(chalk.bold.red(`\n🖱️  AUTO-CLICK: SELL signal at (${x}, ${y})`));
      } else {
        return false;
      }

      // Move mouse to position
      robot.moveMouse(x, y);
      
      // Small delay for visual confirmation
      await this.sleep(100);
      
      // Execute click
      robot.mouseClick();
      
      // Record click
      this.lastClickTime = now;
      this.clickHistory.push({
        action,
        x,
        y,
        timestamp: new Date().toISOString()
      });

      console.log(chalk.green('✓ Click executed successfully'));
      return true;
      
    } catch (error) {
      console.error(chalk.red('❌ Error executing click:'), error.message);
      return false;
    }
  }

  /**
   * Execute a custom click at specific coordinates
   */
  async clickAt(x, y, button = 'left') {
    try {
      robot.moveMouse(x, y);
      await this.sleep(100);
      robot.mouseClick(button);
      
      console.log(chalk.green(`✓ Clicked at (${x}, ${y})`));
      return true;
      
    } catch (error) {
      console.error(chalk.red('Error clicking:'), error.message);
      return false;
    }
  }

  /**
   * Double click at specific coordinates
   */
  async doubleClick(x, y) {
    try {
      robot.moveMouse(x, y);
      await this.sleep(100);
      robot.mouseClick();
      await this.sleep(50);
      robot.mouseClick();
      
      console.log(chalk.green(`✓ Double-clicked at (${x}, ${y})`));
      return true;
      
    } catch (error) {
      console.error(chalk.red('Error double-clicking:'), error.message);
      return false;
    }
  }

  /**
   * Type text at current cursor position
   */
  async typeText(text, delayMs = 50) {
    try {
      for (const char of text) {
        robot.typeString(char);
        await this.sleep(delayMs);
      }
      
      console.log(chalk.green(`✓ Typed: ${text}`));
      return true;
      
    } catch (error) {
      console.error(chalk.red('Error typing:'), error.message);
      return false;
    }
  }

  /**
   * Press keyboard key
   */
  pressKey(key, modifiers = []) {
    try {
      if (modifiers.length > 0) {
        robot.keyTap(key, modifiers);
      } else {
        robot.keyTap(key);
      }
      
      console.log(chalk.green(`✓ Pressed key: ${key}`));
      return true;
      
    } catch (error) {
      console.error(chalk.red('Error pressing key:'), error.message);
      return false;
    }
  }

  /**
   * Get current mouse position (useful for finding coordinates)
   */
  getMousePosition() {
    const pos = robot.getMousePos();
    return { x: pos.x, y: pos.y };
  }

  /**
   * Get screen size
   */
  getScreenSize() {
    const size = robot.getScreenSize();
    return { width: size.width, height: size.height };
  }

  /**
   * Get click history
   */
  getClickHistory(limit = 20) {
    return this.clickHistory.slice(-limit).reverse();
  }

  /**
   * Clear click history
   */
  clearHistory() {
    this.clickHistory = [];
  }

  sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
  }

  /**
   * Test clicking functionality (for setup and calibration)
   */
  async testClick(x, y) {
    console.log(chalk.yellow(`🧪 Testing click at (${x}, ${y})...`));
    const screenSize = this.getScreenSize();
    
    if (x > screenSize.width || y > screenSize.height) {
      console.log(chalk.red(`❌ Coordinates out of screen bounds!`));
      console.log(chalk.yellow(`   Screen size: ${screenSize.width}x${screenSize.height}`));
      return false;
    }
    
    return await this.clickAt(x, y);
  }
}

/**
 * Utility function to help find click coordinates
 * This will print mouse position every second for 10 seconds
 */
export async function findClickCoordinates(durationSeconds = 10) {
  console.log(chalk.cyan('\n🎯 Mouse Position Finder'));
  console.log(chalk.cyan('Move your mouse to the desired position...'));
  console.log(chalk.cyan(`Will record positions for ${durationSeconds} seconds\n`));
  
  const clicker = new AutoClicker();
  const screenSize = clicker.getScreenSize();
  
  console.log(chalk.gray(`Screen size: ${screenSize.width}x${screenSize.height}\n`));
  
  for (let i = 0; i < durationSeconds; i++) {
    const pos = clicker.getMousePosition();
    console.log(chalk.yellow(`Position: X=${pos.x}, Y=${pos.y}`));
    await new Promise(resolve => setTimeout(resolve, 1000));
  }
  
  console.log(chalk.green('\n✓ Done! Use these coordinates in your .env file\n'));
}
