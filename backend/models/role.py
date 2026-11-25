"""
角色数据模型
定义系统角色，用于权限控制和菜单分配
"""
from backend.models.database import db
from backend.models.role_menu import role_menu
from datetime import datetime


class Role(db.Model):
    """角色表"""
    __tablename__ = 'role'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), unique=True, nullable=False, comment='角色名称')
    description = db.Column(db.String(200), default='', comment='角色描述')
    status = db.Column(db.Integer, default=1, comment='状态：1启用 0禁用')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 多对多关联菜单
    menus = db.relationship('Menu', secondary=role_menu, backref=db.backref('roles', lazy='dynamic'))

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'status': self.status,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else '',
            'update_time': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else ''
        }
