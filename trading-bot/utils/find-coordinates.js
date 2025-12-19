#!/usr/bin/env node

/**
 * Coordinate Finder Utility
 * Helps you find the X,Y coordinates for auto-clicking
 */

import { findClickCoordinates } from '../src/clicker.js';
import chalk from 'chalk';

console.log(chalk.bold.cyan('\n╔════════════════════════════════════════════════╗'));
console.log(chalk.bold.cyan('║     Auto-Clicker Coordinate Finder Utility     ║'));
console.log(chalk.bold.cyan('╚════════════════════════════════════════════════╝\n'));

console.log(chalk.yellow('Instructions:'));
console.log(chalk.white('1. Open your trading platform (Binance, etc.)'));
console.log(chalk.white('2. Move your mouse over the BUY button'));
console.log(chalk.white('3. Keep it there for 2-3 seconds'));
console.log(chalk.white('4. Note the X and Y coordinates'));
console.log(chalk.white('5. Repeat for SELL button\n'));

console.log(chalk.green('Starting in 3 seconds...\n'));

setTimeout(async () => {
  await findClickCoordinates(15);
  
  console.log(chalk.bold.green('\n✨ Coordinate finding complete!\n'));
  console.log(chalk.yellow('Next steps:'));
  console.log(chalk.white('1. Copy the coordinates you noted'));
  console.log(chalk.white('2. Edit the .env file'));
  console.log(chalk.white('3. Update BUY_CLICK_X, BUY_CLICK_Y, SELL_CLICK_X, SELL_CLICK_Y'));
  console.log(chalk.white('4. Test clicks with: npm run test-click\n'));
  
  process.exit(0);
}, 3000);
