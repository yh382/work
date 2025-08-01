const http = require('http');
const fs = require('fs');
const path = require('path');
const chokidar = require('chokidar');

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

// 存储连接的客户端
let clients = [];

// 创建HTTP服务器
const server = http.createServer((req, res) => {
    let filePath = '.' + req.url;
    
    // 默认页面
    if (filePath === './') {
        filePath = './index.html';
    }
    
    // 处理实时刷新请求
    if (req.url === '/live-reload') {
        res.writeHead(200, {
            'Content-Type': 'text/event-stream',
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'Access-Control-Allow-Origin': '*'
        });
        
        // 发送初始连接消息
        res.write('data: connected\n\n');
        
        // 将客户端添加到列表
        clients.push(res);
        
        // 客户端断开连接时移除
        req.on('close', () => {
            clients = clients.filter(client => client !== res);
        });
        
        return;
    }
    
    // 获取文件扩展名
    const extname = path.extname(filePath);
    let contentType = mimeTypes[extname] || 'application/octet-stream';
    
    // 读取文件
    fs.readFile(filePath, (error, content) => {
        if (error) {
            if (error.code === 'ENOENT') {
                res.writeHead(404);
                res.end('File not found');
            } else {
                res.writeHead(500);
                res.end('Server error: ' + error.code);
            }
        } else {
            // 如果是HTML文件，注入实时刷新脚本
            if (extname === '.html') {
                const liveReloadScript = `
                    <script>
                        (function() {
                            const eventSource = new EventSource('/live-reload');
                            eventSource.onmessage = function(event) {
                                if (event.data === 'reload') {
                                    window.location.reload();
                                }
                            };
                            eventSource.onerror = function() {
                                eventSource.close();
                            };
                        })();
                    </script>
                `;
                
                // 在</body>标签前插入脚本
                const htmlContent = content.toString();
                const modifiedContent = htmlContent.replace('</body>', liveReloadScript + '</body>');
                
                res.writeHead(200, { 'Content-Type': contentType });
                res.end(modifiedContent, 'utf-8');
            } else {
                res.writeHead(200, { 'Content-Type': contentType });
                res.end(content, 'utf-8');
            }
        }
    });
});

// 文件监听器
const watcher = chokidar.watch(['./*.html', './*.css', './*.js'], {
    ignored: /(^|[\/\\])\../, // 忽略隐藏文件
    persistent: true
});

// 文件更改时通知所有客户端
watcher.on('change', (filePath) => {
    console.log(`📝 文件已更改: ${filePath}`);
    
    // 通知所有连接的客户端刷新
    clients.forEach(client => {
        client.write('data: reload\n\n');
    });
    
    // 清理断开的连接
    clients = clients.filter(client => !client.destroyed);
});

// 启动服务器
server.listen(PORT, () => {
    console.log(`🚀 实时开发服务器已启动!`);
    console.log(`📱 本地地址: http://localhost:${PORT}`);
    console.log(`🌐 网络地址: http://0.0.0.0:${PORT}`);
    console.log(`\n💡 功能:`);
    console.log(`   - 修改HTML/CSS/JS文件后浏览器会自动刷新`);
    console.log(`   - 实时文件监听已启用`);
    console.log(`   - 按 Ctrl+C 停止服务器`);
    console.log(`\n📁 监听文件:`);
    console.log(`   - *.html`);
    console.log(`   - *.css`);
    console.log(`   - *.js`);
});

// 优雅关闭服务器
process.on('SIGINT', () => {
    console.log('\n👋 服务器已停止');
    watcher.close();
    process.exit(0);
}); 