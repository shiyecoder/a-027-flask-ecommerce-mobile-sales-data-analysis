"""
菜单管理路由模块
提供菜单的增删改查、树形结构获取、用户菜单权限获取等接口
"""
from flask import Blueprint, request, g
from backend.models import db, Menu, User
from backend.utils.auth import login_required
from backend.utils.response import success, error, page_response

menu_bp = Blueprint('menu', __name__, url_prefix='/api/menu')


def build_menu_tree(menus, parent_id=0):
    """
    递归构建菜单树形结构
    :param menus: 菜单字典列表
    :param parent_id: 父级菜单ID
    :return: 树形结构列表
    """
    tree = []
    for menu in menus:
        if menu['parent_id'] == parent_id:
            children = build_menu_tree(menus, menu['id'])
            if children:
                menu['children'] = children
            tree.append(menu)
    # 按sort_order排序
    tree.sort(key=lambda x: x['sort_order'])
    return tree


@menu_bp.route('/list', methods=['GET'])
@login_required
def menu_list():
    """获取菜单列表（分页）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    name = request.args.get('name', '').strip()

    query = Menu.query
    if name:
        query = query.filter(Menu.name.like(f'%{name}%'))

    query = query.order_by(Menu.sort_order.asc())
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return page_response([m.to_dict() for m in items], total, page, page_size)


@menu_bp.route('/tree', methods=['GET'])
@login_required
def menu_tree():
    """获取完整菜单树（用于菜单分配等场景）"""
    menus = Menu.query.order_by(Menu.sort_order.asc()).all()
    menu_list_data = [m.to_dict() for m in menus]
    tree = build_menu_tree(menu_list_data)
    return success(tree)


@menu_bp.route('/user_menus', methods=['GET'])
@login_required
def user_menus():
    """
    根据当前用户角色获取有权限的菜单树
    菜单管理(id=7)和分配菜单功能对应的菜单项在前端隐藏
    """
    user = User.query.get(g.user_id)
    if not user or not user.role:
        return success([])

    # 获取用户角色关联的菜单
    role_menus = user.role.menus
    menu_list_data = [m.to_dict() for m in role_menus if m.status == 1]
    tree = build_menu_tree(menu_list_data)
    return success(tree)


@menu_bp.route('/add', methods=['POST'])
@login_required
def add_menu():
    """新增菜单"""
    data = request.get_json()
    name = data.get('name', '').strip()
    if not name:
        return error('菜单名称不能为空')

    menu = Menu(
        name=name,
        path=data.get('path', ''),
        icon=data.get('icon', ''),
        parent_id=data.get('parent_id', 0),
        sort_order=data.get('sort_order', 0),
        status=data.get('status', 1)
    )
    db.session.add(menu)
    db.session.commit()
    return success(menu.to_dict(), '添加成功')


@menu_bp.route('/update', methods=['PUT'])
@login_required
def update_menu():
    """修改菜单"""
    data = request.get_json()
    menu = Menu.query.get(data.get('id'))
    if not menu:
        return error('菜单不存在')

    if 'name' in data:
        menu.name = data['name'].strip()
    if 'path' in data:
        menu.path = data['path']
    if 'icon' in data:
        menu.icon = data['icon']
    if 'parent_id' in data:
        menu.parent_id = data['parent_id']
    if 'sort_order' in data:
        menu.sort_order = data['sort_order']
    if 'status' in data:
        menu.status = data['status']

    db.session.commit()
    return success(menu.to_dict(), '修改成功')


@menu_bp.route('/delete/<int:menu_id>', methods=['DELETE'])
@login_required
def delete_menu(menu_id):
    """删除菜单"""
    menu = Menu.query.get(menu_id)
    if not menu:
        return error('菜单不存在')

    # 检查是否有子菜单
    children = Menu.query.filter_by(parent_id=menu_id).count()
    if children > 0:
        return error('该菜单下有子菜单，不能删除')

    db.session.delete(menu)
    db.session.commit()
    return success(msg='删除成功')
