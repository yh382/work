const http = require('http');
const fs = require('fs');
const path = require('path');
const url = require('url');

const PORT = 3000;

// MIME类型映射
const mimeTypes = {
    '.html': 'text/html',
    '.css': 'text/css',
    '.js': 'application/javascript',
    '.json': 'application/json',
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.gif': 'image/gif',
    '.svg': 'image/svg+xml',
    '.ico': 'image/x-icon'
};

// 创建HTTP服务器
const server = http.createServer((req, res) => {
    let filePath = '.' + req.url;
    
    // 默认页面
    if (filePath === './') {
        filePath = './index.html';
    }
    
    // 获取文件扩展名
    const extname = path.extname(filePath);
    let contentType = mimeTypes[extname] || 'application/octet-stream';
    
    // 读取文件
    fs.readFile(filePath, (error, content) => {
        if (error) {
            if (error.code === 'ENOENT') {
                // 文件不存在
                res.writeHead(404);
                res.end('File not found');
            } else {
                // 服务器错误
                res.writeHead(500);
                res.end('Server error: ' + error.code);
            }
        } else {
            // 成功响应
            res.writeHead(200, { 'Content-Type': contentType });
            res.end(content, 'utf-8');
        }
    });
});

// 启动服务器
server.listen(PORT, () => {
    console.log(`🚀 开发服务器已启动!`);
    console.log(`📱 本地地址: http://localhost:${PORT}`);
    console.log(`🌐 网络地址: http://0.0.0.0:${PORT}`);
    console.log(`\n💡 提示:`);
    console.log(`   - 修改HTML/CSS/JS文件后刷新浏览器即可看到更改`);
    console.log(`   - 按 Ctrl+C 停止服务器`);
    console.log(`\n📁 服务文件:`);
    console.log(`   - index.html`);
    console.log(`   - styles.css`);
    console.log(`   - script.js`);
});

// 优雅关闭服务器
process.on('SIGINT', () => {
    console.log('\n👋 服务器已停止');
    process.exit(0);
}); 