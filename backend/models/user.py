"""
用户数据模型
存储系统用户信息，包括账号密码、角色关联、个人资料等
"""
from backend.models.database import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash


class User(db.Model):
    """用户表"""
    __tablename__ = 'user'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False, comment='用户名')
    password_hash = db.Column(db.String(256), nullable=False, comment='密码哈希值')
    nickname = db.Column(db.String(50), default='', comment='昵称')
    email = db.Column(db.String(100), default='', comment='邮箱')
    phone = db.Column(db.String(20), default='', comment='手机号')
    avatar = db.Column(db.String(256), default='', comment='头像路径')
    role_id = db.Column(db.Integer, db.ForeignKey('role.id'), default=2, comment='角色ID')
    status = db.Column(db.Integer, default=1, comment='状态：1启用 0禁用')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关联角色
    role = db.relationship('Role', backref=db.backref('users', lazy='dynamic'))

    def set_password(self, password):
        """设置密码（加密存储）"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """校验密码"""
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        """转换为字典（用于API返回）"""
        return {
            'id': self.id,
            'username': self.username,
            'nickname': self.nickname,
            'email': self.email,
            'phone': self.phone,
            'avatar': self.avatar,
            'role_id': self.role_id,
            'role_name': self.role.name if self.role else '',
            'status': self.status,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else '',
            'update_time': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else ''
        }
