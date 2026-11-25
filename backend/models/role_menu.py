"""
角色-菜单关联表
多对多关系中间表，用于实现角色与菜单的权限映射
"""
from backend.models.database import db

# 角色与菜单的多对多关联表
role_menu = db.Table(
    'role_menu',
    db.Column('role_id', db.Integer, db.ForeignKey('role.id'), primary_key=True),
    db.Column('menu_id', db.Integer, db.ForeignKey('menu.id'), primary_key=True)
)
