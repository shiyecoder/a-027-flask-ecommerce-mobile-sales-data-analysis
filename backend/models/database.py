"""
数据库实例初始化
创建全局SQLAlchemy实例，供所有模型共享
"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
