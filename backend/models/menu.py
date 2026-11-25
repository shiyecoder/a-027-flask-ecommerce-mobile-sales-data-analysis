"""
菜单数据模型
定义系统菜单结构，支持树形层级菜单和权限控制
"""
from backend.models.database import db
from datetime import datetime


class Menu(db.Model):
    """菜单表"""
    __tablename__ = 'menu'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), nullable=False, comment='菜单名称')
    path = db.Column(db.String(200), default='', comment='前端路由路径')
    icon = db.Column(db.String(50), default='', comment='菜单图标')
    parent_id = db.Column(db.Integer, default=0, comment='父菜单ID，0为顶级菜单')
    sort_order = db.Column(db.Integer, default=0, comment='排序序号')
    status = db.Column(db.Integer, default=1, comment='状态：1显示 0隐藏')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'path': self.path,
            'icon': self.icon,
            'parent_id': self.parent_id,
            'sort_order': self.sort_order,
            'status': self.status,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else ''
        }
