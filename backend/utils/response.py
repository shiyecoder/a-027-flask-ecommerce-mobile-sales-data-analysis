"""
统一响应格式工具
封装API返回的标准JSON格式，确保前后端数据交互规范
"""
from flask import jsonify


def success(data=None, msg='操作成功'):
    """成功响应"""
    return jsonify({'code': 200, 'msg': msg, 'data': data})


def error(msg='操作失败', code=400):
    """失败响应"""
    return jsonify({'code': code, 'msg': msg, 'data': None})


def page_response(items, total, page, page_size):
    """
    分页数据响应
    :param items: 当前页数据列表
    :param total: 总记录数
    :param page: 当前页码
    :param page_size: 每页条数
    """
    return jsonify({
        'code': 200,
        'msg': '查询成功',
        'data': {
            'list': items,
            'total': total,
            'page': page,
            'page_size': page_size
        }
    })
