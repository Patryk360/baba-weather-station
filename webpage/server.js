const express = require('express');
const net = require('net');
const path = require('path');

try {
  process.loadEnvFile(path.join(__dirname, '.env'));
} catch (error) {
}

const app = express();
const port = process.env.PORT || 8080;

const gatewayHost = process.env.GATEWAY_HOST || '192.168.1.100';
const gatewayPort = Number(process.env.GATEWAY_PORT || 5000);

app.use(express.static(path.join(__dirname, 'public')));

function fetchGatewayData() {
  return new Promise((resolve, reject) => {
    const client = new net.Socket();
    let buffer = '';
    let settled = false;

    function succeed(data) {
      if (settled) return;
      settled = true;
      client.destroy();
      resolve(data);
    }

    function fail(error) {
      if (settled) return;
      settled = true;
      client.destroy();
      reject(error);
    }

    client.setTimeout(3000);
    client.connect(gatewayPort, gatewayHost, () => {
      client.write('GET\n');
    });
    client.on('data', (chunk) => {
      buffer += chunk.toString();
      const newlineIndex = buffer.indexOf('\n');
      if (newlineIndex !== -1) {
        try {
          succeed(JSON.parse(buffer.slice(0, newlineIndex)));
        } catch (error) {
          fail(error);
        }
      }
    });
    client.on('end', () => {
      if (buffer) {
        try {
          succeed(JSON.parse(buffer));
        } catch (error) {
          fail(error);
        }
      }
    });
    client.on('timeout', () => fail(new Error('Gateway timeout')));
    client.on('error', fail);
  });
}

app.get('/api/weather', async (req, res) => {
  try {
    const data = await fetchGatewayData();
    res.json(data);
  } catch (error) {
    res.status(500).json({
      error: 'Gateway unreachable',
      details: error.message
    });
  }
});

app.listen(port, () => {
  console.log(`Server running at http://localhost:${port}`);
});
