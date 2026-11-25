"""
数据库模型包
导出所有数据模型供其他模块使用
"""
from backend.models.database import db
from backend.models.user import User
from backend.models.role import Role
from backend.models.menu import Menu
from backend.models.role_menu import role_menu
from backend.models.sales import SalesData
