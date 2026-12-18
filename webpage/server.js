const express = require('express');
const path = require('path');

const app = express();
const port = process.env.PORT || 8080;

const gatewayUrl = process.env.GATEWAY_URL || 'http://192.168.1.100';

app.use(express.static(path.join(__dirname, 'public')));

app.get('/api/weather', async (req, res) => {
  try {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 3000);

    const response = await fetch(`${gatewayUrl}/`, {
      signal: controller.signal
    });
    clearTimeout(timeout);

    if (!response.ok) {
      throw new Error(`HTTP error: ${response.status}`);
    }

    const data = await response.json();
    res.json(data);
  } catch (error) {
    res.status(500).json({
      error: 'ESP32 unreachable',
      details: error.message
    });
  }
});

app.listen(port, () => {
  console.log(`Server running at http://localhost:${port}`);
});