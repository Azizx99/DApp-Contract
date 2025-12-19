import { startBot } from './bot.js';
import { startServer } from './server.js';
import chalk from 'chalk';

console.log(chalk.bold.cyan('\n╔═══════════════════════════════════════════════════════╗'));
console.log(chalk.bold.cyan('║   TradingView Analysis Bot with Auto-Clicker System   ║'));
console.log(chalk.bold.cyan('╚═══════════════════════════════════════════════════════╝\n'));

async function main() {
  try {
    // Start the web server for monitoring
    const server = await startServer();
    console.log(chalk.green('✓ Web server started'));
    
    // Start the analysis bot
    const bot = await startBot();
    console.log(chalk.green('✓ Analysis bot started'));
    
    console.log(chalk.yellow('\n📊 Bot is now running and analyzing symbols...'));
    console.log(chalk.yellow('🌐 Dashboard available at: http://localhost:3000\n'));
    
  } catch (error) {
    console.error(chalk.red('❌ Error starting bot:'), error);
    process.exit(1);
  }
}

main();
