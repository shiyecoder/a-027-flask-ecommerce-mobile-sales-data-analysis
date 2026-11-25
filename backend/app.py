"""
Flask应用主入口
创建Flask应用实例，注册蓝图路由，同时提供前端页面和静态资源服务
只需启动本服务即可访问整个系统（端口8081）
"""
import os
import sys

# 将项目根目录加入Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, send_from_directory
from flask_cors import CORS
from backend.config import Config, UPLOAD_FOLDER
from backend.models.database import db

# 前端资源目录
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'frontend')
TEMPLATES_DIR = os.path.join(FRONTEND_DIR, 'templates')
STATIC_DIR = os.path.join(FRONTEND_DIR, 'static')


def create_app():
    """应用工厂函数"""
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)

    # 初始化数据库
    db.init_app(app)

    # 启用CORS跨域
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # 注册所有蓝图路由
    from backend.routes.auth import auth_bp
    from backend.routes.menu import menu_bp
    from backend.routes.role import role_bp
    from backend.routes.user import user_bp
    from backend.routes.sales import sales_bp
    from backend.routes.dashboard import dashboard_bp
    from backend.routes.data_screen import screen_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(menu_bp)
    app.register_blueprint(role_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(sales_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(screen_bp)

    # ========== 前端页面路由 ==========

    @app.route('/')
    def index_redirect():
        """根路径 → 登录页"""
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
    def frontend_static(filename):
        """前端静态资源（CSS/JS/图片）"""
        return send_from_directory(STATIC_DIR, filename)

    # ========== 上传文件访问路径 ==========

    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        return send_from_directory(UPLOAD_FOLDER, filename)

    return app


if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
    print(f"系统启动: http://localhost:{Config.PORT}")
    app.run(host='0.0.0.0', port=Config.PORT, debug=True)
