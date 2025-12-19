import express from 'express';
import { WebSocketServer } from 'ws';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';
import { config } from './config.js';
import { getBot } from './bot.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

const app = express();
let wss;
let server;
let botStatus = { status: 'initializing', message: 'Starting up...' };

// Middleware
app.use(express.json());
app.use(express.static(join(__dirname, '../public')));

// API Routes
app.get('/api/status', (req, res) => {
  res.json(botStatus);
});

app.get('/api/signals', (req, res) => {
  const bot = getBot();
  if (bot) {
    const signals = bot.getRecentSignals();
    res.json({ signals });
  } else {
    res.json({ signals: [] });
  }
});

app.get('/api/config', (req, res) => {
  res.json({
    symbols: config.symbols,
    analysisInterval: config.analysisInterval,
    buyThreshold: config.buyThreshold,
    sellThreshold: config.sellThreshold,
    enableAutoClick: config.enableAutoClick
  });
});

app.post('/api/test-click', (req, res) => {
  const { x, y } = req.body;
  const bot = getBot();
  
  if (bot && bot.clicker) {
    bot.clicker.testClick(x, y).then(success => {
      res.json({ success });
    });
  } else {
    res.json({ success: false, message: 'Bot not initialized' });
  }
});

// WebSocket for real-time updates
function setupWebSocket() {
  wss = new WebSocketServer({ server });
  
  wss.on('connection', (ws) => {
    console.log('Client connected to WebSocket');
    
    // Send current status
    ws.send(JSON.stringify({
      type: 'status',
      data: botStatus
    }));
    
    ws.on('close', () => {
      console.log('Client disconnected from WebSocket');
    });
  });
}

// Broadcast signal to all connected clients
export function broadcastSignal(signal) {
  if (wss) {
    const message = JSON.stringify({
      type: 'signal',
      data: signal
    });
    
    wss.clients.forEach((client) => {
      if (client.readyState === 1) { // OPEN
        client.send(message);
      }
    });
  }
}

// Update bot status
export function updateStatus(status, message) {
  botStatus = { status, message, timestamp: new Date().toISOString() };
  
  if (wss) {
    const msg = JSON.stringify({
      type: 'status',
      data: botStatus
    });
    
    wss.clients.forEach((client) => {
      if (client.readyState === 1) {
        client.send(msg);
      }
    });
  }
}

export async function startServer() {
  return new Promise((resolve) => {
    server = app.listen(config.serverPort, () => {
      console.log(`Server running on http://localhost:${config.serverPort}`);
      setupWebSocket();
      resolve(server);
    });
  });
}
