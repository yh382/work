#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import http.server
import socketserver
import os
import time
import webbrowser
from pathlib import Path

# 配置
PORT = 3001
DIRECTORY = "."

class SimpleHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # 添加CORS头
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_GET(self):
        # 处理HTML文件，注入自动刷新脚本
        if self.path.endswith('.html') or self.path == '/':
            if self.path == '/':
                file_path = 'index.html'
            else:
                file_path = self.path[1:]  # 移除开头的 '/'
            
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 注入自动刷新脚本
                auto_refresh_script = '''
                    <script>
                        // 简单的自动刷新功能
                        let lastModified = new Date().getTime();
                        
                        // 每5秒检查一次文件修改时间
                        setInterval(function() {
                            fetch(window.location.href, {
                                method: 'HEAD',
                                cache: 'no-cache'
                            }).then(function(response) {
                                const currentTime = new Date(response.headers.get('last-modified')).getTime();
                                if (currentTime > lastModified) {
                                    lastModified = currentTime;
                                    window.location.reload();
                                }
                            }).catch(function() {
                                // 忽略错误
                            });
                        }, 5000);
                        
                        // 添加手动刷新快捷键 (Ctrl+R)
                        document.addEventListener('keydown', function(e) {
                            if (e.ctrlKey && e.key === 'r') {
                                e.preventDefault();
                                window.location.reload();
                            }
                        });
                    </script>
                '''
                
                # 在</body>标签前插入脚本
                if '</body>' in content:
                    content = content.replace('</body>', auto_refresh_script + '</body>')
                else:
                    content += auto_refresh_script
                
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(content.encode('utf-8'))
                return
        
        # 处理其他文件
        super().do_GET()

def start_server():
    os.chdir(DIRECTORY)
    
    # 创建服务器
    handler = SimpleHandler
    httpd = socketserver.TCPServer(("", PORT), handler)
    
    print(f"🚀 简单Python开发服务器已启动!")
    print(f"📱 本地地址: http://localhost:{PORT}")
    print(f"🌐 网络地址: http://0.0.0.0:{PORT}")
    print(f"\n💡 功能:")
    print(f"   - 每5秒自动检查文件更新")
    print(f"   - 按 Ctrl+R 手动刷新页面")
    print(f"   - 按 Ctrl+C 停止服务器")
    print(f"\n📁 服务文件:")
    print(f"   - *.html")
    print(f"   - *.css")
    print(f"   - *.js")
    print(f"\n🔄 自动刷新:")
    print(f"   - 修改文件后等待5秒自动刷新")
    print(f"   - 或按 Ctrl+R 立即刷新")
    
    # 自动打开浏览器
    try:
        webbrowser.open(f'http://localhost:{PORT}')
    except:
        pass
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")
        httpd.shutdown()

if __name__ == "__main__":
    start_server() 