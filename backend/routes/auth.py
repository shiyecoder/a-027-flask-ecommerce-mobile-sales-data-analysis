"""
用户认证路由模块
包含登录、注册、获取用户信息、修改个人资料、修改密码、上传头像等接口
"""
from flask import Blueprint, request, g
from backend.models import db, User, Role
from backend.utils.auth import generate_token, login_required
from backend.utils.response import success, error
from backend.utils.file_upload import save_file

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录接口"""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return error('用户名和密码不能为空')

    user = User.query.filter_by(username=username).first()
    if not user:
        return error('用户不存在')
    if user.status == 0:
        return error('账号已被禁用')
    if not user.check_password(password):
        return error('密码错误')

    # 生成Token并返回用户信息
    token = generate_token(user.id)
    return success({
        'token': token,
        'user': user.to_dict()
    }, '登录成功')


@auth_bp.route('/register', methods=['POST'])
def register():
    """用户注册接口"""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    nickname = data.get('nickname', '').strip()

    if not username or not password:
        return error('用户名和密码不能为空')
    if len(username) < 3:
        return error('用户名至少3个字符')
    if len(password) < 6:
        return error('密码至少6个字符')

    # 检查用户名是否已存在
    if User.query.filter_by(username=username).first():
        return error('用户名已存在')

    # 创建新用户，默认角色为普通用户(role_id=2)
    user = User(username=username, nickname=nickname or username, role_id=2)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return success(msg='注册成功')


@auth_bp.route('/info', methods=['GET'])
@login_required
def get_info():
    """获取当前登录用户信息"""
    user = User.query.get(g.user_id)
    if not user:
        return error('用户不存在', 401)
    return success(user.to_dict())


@auth_bp.route('/profile', methods=['PUT'])
@login_required
def update_profile():
    """修改个人资料（昵称、邮箱、手机号）"""
    user = User.query.get(g.user_id)
    if not user:
        return error('用户不存在')

    data = request.get_json()
    if 'nickname' in data:
        user.nickname = data['nickname'].strip()
    if 'email' in data:
        user.email = data['email'].strip()
    if 'phone' in data:
        user.phone = data['phone'].strip()

    db.session.commit()
    return success(user.to_dict(), '修改成功')


@auth_bp.route('/password', methods=['PUT'])
@login_required
def change_password():
    """修改密码"""
    user = User.query.get(g.user_id)
    data = request.get_json()
    old_password = data.get('old_password', '')
    new_password = data.get('new_password', '')

    if not old_password or not new_password:
        return error('请填写完整的密码信息')
    if not user.check_password(old_password):
        return error('原密码错误')
    if len(new_password) < 6:
        return error('新密码至少6个字符')

    user.set_password(new_password)
    db.session.commit()
    return success(msg='密码修改成功')


@auth_bp.route('/avatar', methods=['POST'])
@login_required
def upload_avatar():
    """上传头像"""
    user = User.query.get(g.user_id)
    if 'file' not in request.files:
        return error('请选择要上传的图片')

    file = request.files['file']
    if file.filename == '':
        return error('请选择要上传的图片')

    path = save_file(file)
    if not path:
        return error('文件格式不支持，请上传图片文件')

    user.avatar = path
    db.session.commit()
    return success({'avatar': path}, '头像上传成功')
