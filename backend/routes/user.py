"""
用户管理路由模块
提供管理员对用户进行增删改查的接口
"""
from flask import Blueprint, request
from backend.models import db, User
from backend.utils.auth import login_required
from backend.utils.response import success, error, page_response

user_bp = Blueprint('user', __name__, url_prefix='/api/user')


@user_bp.route('/list', methods=['GET'])
@login_required
def user_list():
    """获取用户列表（分页+搜索）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    username = request.args.get('username', '').strip()
    role_id = request.args.get('role_id', '', type=str).strip()
    status = request.args.get('status', '', type=str).strip()

    query = User.query
    if username:
        query = query.filter(User.username.like(f'%{username}%'))
    if role_id:
        query = query.filter(User.role_id == int(role_id))
    if status != '':
        query = query.filter(User.status == int(status))

    query = query.order_by(User.create_time.desc())
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return page_response([u.to_dict() for u in items], total, page, page_size)


@user_bp.route('/add', methods=['POST'])
@login_required
def add_user():
    """管理员新增用户"""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return error('用户名和密码不能为空')
    if User.query.filter_by(username=username).first():
        return error('用户名已存在')

    user = User(
        username=username,
        nickname=data.get('nickname', username),
        email=data.get('email', ''),
        phone=data.get('phone', ''),
        role_id=data.get('role_id', 2),
        status=data.get('status', 1)
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return success(user.to_dict(), '添加成功')


@user_bp.route('/update', methods=['PUT'])
@login_required
def update_user():
    """修改用户信息"""
    data = request.get_json()
    user = User.query.get(data.get('id'))
    if not user:
        return error('用户不存在')

    if 'nickname' in data:
        user.nickname = data['nickname']
    if 'email' in data:
        user.email = data['email']
    if 'phone' in data:
        user.phone = data['phone']
    if 'role_id' in data:
        user.role_id = data['role_id']
    if 'status' in data:
        user.status = data['status']
    if 'password' in data and data['password'].strip():
        user.set_password(data['password'].strip())

    db.session.commit()
    return success(user.to_dict(), '修改成功')


@user_bp.route('/delete/<int:user_id>', methods=['DELETE'])
@login_required
def delete_user(user_id):
    """删除用户"""
    user = User.query.get(user_id)
    if not user:
        return error('用户不存在')
    if user.id == 1:
        return error('超级管理员不能删除')

    db.session.delete(user)
    db.session.commit()
    return success(msg='删除成功')
