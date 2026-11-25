"""
JWT认证工具模块
提供Token生成、验证及登录装饰器
"""
import jwt
import functools
from datetime import datetime, timedelta
from flask import request, jsonify, g
from backend.config import Config


def generate_token(user_id):
    """
    生成JWT Token
    :param user_id: 用户ID
    :return: Token字符串
    """
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(seconds=Config.JWT_EXPIRATION),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, Config.SECRET_KEY, algorithm='HS256')


def verify_token(token):
    """
    验证JWT Token
    :param token: Token字符串
    :return: 解码后的payload或None
    """
    try:
        payload = jwt.decode(token, Config.SECRET_KEY, algorithms=['HS256'])
        return payload
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None


def login_required(f):
    """
    登录验证装饰器
    检查请求头中的Authorization Token是否有效
    """
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization', '')
        if token.startswith('Bearer '):
            token = token[7:]
        if not token:
            return jsonify({'code': 401, 'msg': '请先登录'}), 401
        payload = verify_token(token)
        if not payload:
            return jsonify({'code': 401, 'msg': '登录已过期，请重新登录'}), 401
        g.user_id = payload['user_id']
        return f(*args, **kwargs)
    return decorated
