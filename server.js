/**
 * 论文查询助手 - 后端代理服务
 *
 * 作用：代理前端请求到 Dify API，解决跨域问题，保护 API Key 安全
 *
 * 使用方法：
 *   1. 修改下方 DIFY_API_KEY 和 DIFY_BASE_URL
 *   2. 运行: node server.js
 *   3. 访问: http://localhost:3456
 */

const http = require('http');
const https = require('https');
const fs = require('fs');
const path = require('path');
const url = require('url');

// ==================== 配置 ====================
// TODO: 替换为你的 Dify API 信息
const DIFY_API_KEY = 'app-xxxxxxxxxxxxxxxx'; // 你的 Dify 应用 API Key
const DIFY_BASE_URL = 'https://cloud.dify.ai'; // Dify 平台地址
const DIFY_API_PATH = '/v1/workflows/run'; // 工作流执行接口

const PORT = 3456;

// ==================== MIME 类型 ====================
const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon',
};

// ==================== HTTP 服务 ====================
const server = http.createServer((req, res) => {
  const parsedUrl = url.parse(req.url, true);
  const pathname = parsedUrl.pathname;

  // ---- CORS 头 ----
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type, Authorization');

  // ---- OPTIONS 预检 ----
  if (req.method === 'OPTIONS') {
    res.writeHead(204);
    res.end();
    return;
  }

  // ---- API 代理路由 ----
  if (pathname === '/api/proxy' && req.method === 'POST') {
    handleProxy(req, res);
    return;
  }

  // ---- 健康检查 ----
  if (pathname === '/api/health') {
    res.writeHead(200, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ status: 'ok', timestamp: Date.now() }));
    return;
  }

  // ---- 静态文件服务 ----
  let filePath = pathname === '/' ? '/index.html' : pathname;
  filePath = path.join(__dirname, filePath);

  const ext = path.extname(filePath).toLowerCase();
  const contentType = MIME_TYPES[ext] || 'application/octet-stream';

  fs.readFile(filePath, (err, data) => {
    if (err) {
      if (err.code === 'ENOENT') {
        res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' });
        res.end('<h2>404 - 页面未找到</h2>');
      } else {
        res.writeHead(500);
        res.end('Internal Server Error');
      }
      return;
    }
    res.writeHead(200, { 'Content-Type': contentType });
    res.end(data);
  });
});

// ==================== API 代理 ====================
function handleProxy(req, res) {
  let body = '';
  req.on('data', chunk => { body += chunk; });
  req.on('end', () => {
    try {
      const payload = JSON.parse(body);
      console.log(`[代理] 收到请求 → 关键词: ${payload.inputs?.keyword || '(未提供)'}`);

      const difyUrl = new url.URL(DIFY_API_PATH, DIFY_BASE_URL);

      const options = {
        hostname: difyUrl.hostname,
        port: difyUrl.port || (difyUrl.protocol === 'https:' ? 443 : 80),
        path: difyUrl.pathname,
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${DIFY_API_KEY}`,
        },
        timeout: 120000, // 2 分钟超时
      };

      const proxyReq = (difyUrl.protocol === 'https:' ? https : http).request(options, (proxyRes) => {
        let responseBody = '';
        proxyRes.on('data', chunk => { responseBody += chunk; });
        proxyRes.on('end', () => {
          console.log(`[代理] Dify 响应 → 状态码: ${proxyRes.statusCode}`);

          // 转发响应头
          res.writeHead(proxyRes.statusCode, {
            'Content-Type': 'application/json; charset=utf-8',
          });

          // 如果 Dify 返回错误，添加友好提示
          if (proxyRes.statusCode >= 400) {
            try {
              const errData = JSON.parse(responseBody);
              console.error('[代理] Dify 错误:', errData);
            } catch (e) {
              console.error('[代理] 响应解析失败:', responseBody.substring(0, 200));
            }
          }

          res.end(responseBody);
        });
      });

      proxyReq.on('error', (err) => {
        console.error('[代理] 请求 Dify 失败:', err.message);
        res.writeHead(502, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({
          data: {
            status: 'failed',
            error: `无法连接到 Dify: ${err.message}。请检查 DIFY_BASE_URL 配置和网络连接。`,
          }
        }));
      });

      proxyReq.on('timeout', () => {
        proxyReq.destroy();
        res.writeHead(504, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({
          data: {
            status: 'failed',
            error: '请求超时（120秒），Dify 工作流可能执行时间过长。',
          }
        }));
      });

      proxyReq.write(JSON.stringify(payload));
      proxyReq.end();

    } catch (err) {
      console.error('[代理] 请求体解析失败:', err.message);
      res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({ error: '无效的请求体' }));
    }
  });
}

// ==================== 启动 ====================
server.listen(PORT, () => {
  console.log('');
  console.log('  ╔══════════════════════════════════════════════╗');
  console.log('  ║     📚  论文查询助手 Web UI 已启动          ║');
  console.log('  ╠══════════════════════════════════════════════╣');
  console.log(`  ║  访问地址:  http://localhost:${PORT}              ║`);
  console.log('  ║  健康检查:  http://localhost:' + PORT + '/api/health        ║');
  console.log('  ╠══════════════════════════════════════════════╣');
  console.log('  ║  请确认 server.js 中的配置:                ║');
  console.log('  ║  - DIFY_API_KEY   (你的 API Key)            ║');
  console.log('  ║  - DIFY_BASE_URL  (Dify 平台地址)            ║');
  console.log('  ╚══════════════════════════════════════════════╝');
  console.log('');
});
