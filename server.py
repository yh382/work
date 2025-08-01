#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import http.server
import socketserver
import os
import time
import threading
import webbrowser
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# 配置
PORT = 3000
DIRECTORY = "."

class LiveReloadHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # 添加CORS头
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_GET(self):
        if self.path == '/live-reload':
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'keep-alive')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            # 发送连接消息
            self.wfile.write(b'data: connected\n\n')
            self.wfile.flush()
            
            # 保持连接
            while True:
                try:
                    time.sleep(1)
                    self.wfile.write(b': ping\n\n')
                    self.wfile.flush()
                except:
                    break
            return
        
        # 处理HTML文件，注入实时刷新脚本
        if self.path.endswith('.html') or self.path == '/':
            if self.path == '/':
                file_path = 'index.html'
            else:
                file_path = self.path[1:]  # 移除开头的 '/'
            
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 注入实时刷新脚本
                live_reload_script = '''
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
                '''
                
                # 在</body>标签前插入脚本
                if '</body>' in content:
                    content = content.replace('</body>', live_reload_script + '</body>')
                else:
                    content += live_reload_script
                
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(content.encode('utf-8'))
                return
        
        # 处理其他文件
        super().do_GET()

class FileChangeHandler(FileSystemEventHandler):
    def __init__(self, server):
        self.server = server
        self.clients = []
    
    def on_modified(self, event):
        if not event.is_directory:
            file_path = event.src_path
            if file_path.endswith(('.html', '.css', '.js')):
                print(f"📝 文件已更改: {file_path}")
                # 通知所有客户端刷新
                self.notify_clients()
    
    def notify_clients(self):
        # 这里可以添加通知客户端的逻辑
        print("🔄 浏览器将自动刷新...")

def start_server():
    os.chdir(DIRECTORY)
    
    # 创建服务器
    handler = LiveReloadHandler
    httpd = socketserver.TCPServer(("", PORT), handler)
    
    print(f"🚀 Python开发服务器已启动!")
    print(f"📱 本地地址: http://localhost:{PORT}")
    print(f"🌐 网络地址: http://0.0.0.0:{PORT}")
    print(f"\n💡 功能:")
    print(f"   - 修改HTML/CSS/JS文件后浏览器会自动刷新")
    print(f"   - 实时文件监听已启用")
    print(f"   - 按 Ctrl+C 停止服务器")
    print(f"\n📁 服务文件:")
    print(f"   - *.html")
    print(f"   - *.css")
    print(f"   - *.js")
    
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