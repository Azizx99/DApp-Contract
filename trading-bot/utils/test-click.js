#!/usr/bin/env node

/**
 * Click Testing Utility
 * Tests if your configured click coordinates work correctly
 */

import { AutoClicker } from '../src/clicker.js';
import { config } from '../src/config.js';
import chalk from 'chalk';

console.log(chalk.bold.cyan('\n╔════════════════════════════════════════════════╗'));
console.log(chalk.bold.cyan('║        Auto-Clicker Test Utility               ║'));
console.log(chalk.bold.cyan('╚════════════════════════════════════════════════╝\n'));

const clicker = new AutoClicker();

console.log(chalk.yellow('Current Configuration:'));
console.log(chalk.white(`  BUY coordinates:  (${config.buyClickX}, ${config.buyClickY})`));
console.log(chalk.white(`  SELL coordinates: (${config.sellClickX}, ${config.sellClickY})`));
console.log(chalk.white(`  Screen size:      ${clicker.getScreenSize().width}x${clicker.getScreenSize().height}\n`));

console.log(chalk.yellow('Test sequence:'));
console.log(chalk.white('  1. Testing BUY click in 3 seconds...'));
console.log(chalk.white('  2. Testing SELL click 2 seconds later...'));
console.log(chalk.white('  3. Getting current mouse position\n'));

async function runTests() {
  // Wait 3 seconds
  await new Promise(resolve => setTimeout(resolve, 3000));
  
  // Test BUY click
  console.log(chalk.blue('Testing BUY click...'));
  const buySuccess = await clicker.testClick(config.buyClickX, config.buyClickY);
  
  if (buySuccess) {
    console.log(chalk.green('✓ BUY click successful!\n'));
  } else {
    console.log(chalk.red('✗ BUY click failed!\n'));
  }
  
  // Wait 2 seconds
  await new Promise(resolve => setTimeout(resolve, 2000));
  
  // Test SELL click
  console.log(chalk.blue('Testing SELL click...'));
  const sellSuccess = await clicker.testClick(config.sellClickX, config.sellClickY);
  
  if (sellSuccess) {
    console.log(chalk.green('✓ SELL click successful!\n'));
  } else {
    console.log(chalk.red('✗ SELL click failed!\n'));
  }
  
  // Show current position
  const pos = clicker.getMousePosition();
  console.log(chalk.yellow(`Current mouse position: (${pos.x}, ${pos.y})\n`));
  
  // Summary
  console.log(chalk.bold.cyan('Test Results:'));
  if (buySuccess && sellSuccess) {
    console.log(chalk.green('✓ All tests passed!'));
    console.log(chalk.green('✓ Your coordinates are correctly configured\n'));
    console.log(chalk.yellow('You can now enable auto-click in .env:'));
    console.log(chalk.white('  ENABLE_AUTO_CLICK=true\n'));
  } else {
    console.log(chalk.red('✗ Some tests failed!'));
    console.log(chalk.yellow('\nTroubleshooting:'));
    console.log(chalk.white('  1. Verify your trading platform is open'));
    console.log(chalk.white('  2. Check that buttons are visible on screen'));
    console.log(chalk.white('  3. Adjust coordinates in .env file'));
    console.log(chalk.white('  4. Run this test again\n'));
  }
  
  process.exit(buySuccess && sellSuccess ? 0 : 1);
}

runTests().catch(error => {
  console.error(chalk.red('\n❌ Error during testing:'), error);
  process.exit(1);
});
