"""
系统配置文件
包含数据库连接、JWT密钥、文件上传路径等全局配置
"""
import os

# 项目根目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 文件上传保存路径（项目根目录下的uploads文件夹）
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# 允许上传的文件类型
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}


class Config:
    """Flask应用配置类"""
    # 数据库配置
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:123456@localhost:3306/jd_phone_sales?charset=utf8mb4'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False

    # JWT密钥
    SECRET_KEY = 'REPLACED_SENSITIVE_PLACEHOLDER'
    JWT_EXPIRATION = 86400  # Token过期时间：24小时

    # 文件上传
    UPLOAD_FOLDER = UPLOAD_FOLDER
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 最大上传16MB

    # 分页默认配置
    PAGE_SIZE = 10

    # 后端端口
    PORT = 8081

    # CSV数据文件路径
    CSV_FILE = os.path.join(BASE_DIR, 'jd_phone_sales.csv')
