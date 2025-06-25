const http = require('http');

// Simple script to test direct connection to backend
// Run with: node test-backend.js

// List of endpoints to try
const endpoints = [
  { path: '/', method: 'GET' },
  { path: '/api', method: 'GET' },
  { path: '/docs', method: 'GET' },
  { path: '/api/openapi.json', method: 'GET' }
];

function checkEndpoint(endpoint) {
  return new Promise((resolve, reject) => {
    console.log(`Testing connection to localhost:8000${endpoint.path}...`);
    
    const req = http.request({
      host: 'localhost',
      port: 8000,
      path: endpoint.path,
      method: endpoint.method,
      timeout: 5000
    }, (res) => {
      console.log(`✅ Endpoint ${endpoint.path} responded with status: ${res.statusCode}`);
      
      let data = '';
      res.on('data', (chunk) => {
        data += chunk;
      });
      
      res.on('end', () => {
        resolve({
          endpoint: endpoint.path,
          status: res.statusCode,
          success: true
        });
      });
    });
    
    req.on('error', (err) => {
      console.error(`❌ Endpoint ${endpoint.path} error: ${err.message}`);
      resolve({
        endpoint: endpoint.path,
        success: false,
        error: err.message
      });
    });
    
    req.on('timeout', () => {
      console.error(`⏱️ Endpoint ${endpoint.path} timed out`);
      req.destroy();
      resolve({
        endpoint: endpoint.path,
        success: false,
        error: 'Timeout'
      });
    });
    
    req.end();
  });
}

async function runTests() {
  console.log('🔍 Testing direct connection to backend server...');
  const results = [];
  
  for (const endpoint of endpoints) {
    const result = await checkEndpoint(endpoint);
    results.push(result);
  }
  
  // Summary
  console.log('\n📋 Test Results Summary:');
  const successful = results.filter(r => r.success).length;
  console.log(`✅ ${successful}/${results.length} endpoints successful`);
  
  if (successful > 0) {
    console.log('\n🟢 CONCLUSION: Backend server is reachable.');
  } else {
    console.log('\n🔴 CONCLUSION: Backend server is NOT reachable.');
    console.log('Make sure the backend is running with: cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000');
  }
  
  return successful > 0;
}

runTests().then(isConnected => {
  console.log(`\nBackend connectivity test complete: ${isConnected ? 'Connected' : 'Not Connected'}`);
}); 