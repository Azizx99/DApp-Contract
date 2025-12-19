# Astro Supabase Starter

![Astro Supabase Starter Preview](astro-supabase-starter-preview.png)

**View demo:** [https://astro-supabase-starter.netlify.app/](https://astro-supabase-starter.netlify.app/)

The Astro Supabase starter demonstrates how to integrate **Supabase** into an Astro project deployed on Netlify.

## Deploying to Netlify

If you click "Deploy to Netlify" button, it will create a new repo for you that looks exactly like this one, and sets that repo up immediately for deployment on Netlify.

[![Deploy to Netlify](https://www.netlify.com/img/deploy/button.svg)](https://app.netlify.com/start/deploy?repository=https://github.com/netlify-templates/astro-supabase-starter&fullConfiguration=true)

## Astro Commands

All commands are run from the root of the project, from a terminal:

| Command                   | Action                                           |
| :------------------------ | :----------------------------------------------- |
| `npm install`             | Installs dependencies                            |
| `npm run dev`             | Starts local dev server at `localhost:4321`      |
| `npm run build`           | Build your production site to `./dist/`          |
| `npm run preview`         | Preview your build locally, before deploying     |
| `npm run astro ...`       | Run CLI commands like `astro add`, `astro check` |
| `npm run astro -- --help` | Get help using the Astro CLI                     |

## Developing Locally

| Prerequisites                                                                |
| :--------------------------------------------------------------------------- |
| [Node.js](https://nodejs.org/) v18.14+                                       |
| (optional) [nvm](https://github.com/nvm-sh/nvm) for Node version management  |
| [Netlify account](https://netlify.com/)                                      |
| [Netlify CLI](https://docs.netlify.com/cli/get-started/).                    |
| [Supabase account](https://supabase.com/)                                    |

### Set up the database

To use this template, you’ll need to set up and seed a new Supabase database.

1. Create a new Supabase project.
2. Run the SQL commands found in the `supabase/migrations` directory in the Supabase UI.
3. To seed the database with data, you can import the contents of the `supabase/seed.csv` file in the Supabase UI.

ℹ️ _Note: This template was created to be used with the Supabase extension for Netlify. If you don’t wish to use the Netlify Supabase extension, you will need to set the `SUPABASE_DATABASE_URL` and `SUPABASE_ANON_KEY` environment variables in the `.env` file._

### Install and run locally

1. Clone this repository, then run `npm install` in its root directory.

2. For the starter to have full functionality locally, please ensure you have an up-to-date version of Netlify CLI. Run:

```
npm install netlify-cli@latest -g
```

3. Link your local repository to the deployed Netlify site. This will ensure you're using the same runtime version for both local development and your deployed site.

```
netlify link
```

4. Then, run the Astro.js development server via Netlify CLI:

```
netlify dev --target-port 4321
```

If your browser doesn't navigate to the site automatically, visit [localhost:8888](http://localhost:8888).

## TradingView Analysis Bot

This project includes a sophisticated TradingView analysis bot that can automatically analyze charts and execute trades using multiple detection methods and an EO (Event-Observer) clicker system.

### Quick Start

1. **Install dependencies:**
   ```bash
   npm install
   ```

2. **Run the bot:**
   ```bash
   npm run bot
   ```

3. **Test webhook (in another terminal):**
   ```bash
   curl -X POST http://localhost:3000/webhook \
     -H "Content-Type: application/json" \
     -d '{"symbol":"BTCUSDT","message":"BUY signal","price":50000}'
   ```

### Documentation

- **[Bot Setup Guide](./BOT_SETUP_GUIDE.md)** - Complete explanation of how TradingView bots work
- **[Bot README](./src/bot/README.md)** - Technical documentation and API reference
- **[TradingView Bot Explanation](./TRADINGVIEW_BOT_EXPLANATION.md)** - High-level overview

### Features

- 🔍 Multiple signal detection methods (webhooks, browser automation)
- ⚡ EO Clicker system for instant trade execution
- 📊 Real-time TradingView chart monitoring
- 🤖 Automated trade execution
- 🔄 Support for custom Pine Script strategies

### Important Notes

⚠️ **This bot is for educational purposes only.** Always:
- Test thoroughly before live trading
- Use proper risk management
- Check broker's terms of service
- Never share webhook URLs publicly

## Support

If you get stuck along the way, get help in our [support forums](https://answers.netlify.com/).
