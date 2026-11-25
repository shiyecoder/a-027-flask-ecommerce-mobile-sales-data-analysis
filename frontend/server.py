"""
前端静态文件服务器
基于Flask提供HTML页面和静态资源服务，端口5175
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, send_from_directory

app = Flask(__name__,
            static_folder='static',
            template_folder='templates')

# 前端页面目录
TEMPLATES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static')


@app.route('/')
def index_redirect():
    """根路径重定向到登录页"""
    return send_from_directory(TEMPLATES_DIR, 'login.html')


@app.route('/login.html')
def login_page():
    """登录页面"""
    return send_from_directory(TEMPLATES_DIR, 'login.html')


@app.route('/index.html')
def index_page():
    """管理后台主页面"""
    return send_from_directory(TEMPLATES_DIR, 'index.html')


@app.route('/static/<path:filename>')
def static_files(filename):
    """静态资源文件服务"""
    return send_from_directory(STATIC_DIR, filename)


if __name__ == '__main__':
    print("前端服务启动: http://localhost:5175")
    app.run(host='0.0.0.0', port=5175, debug=True)
