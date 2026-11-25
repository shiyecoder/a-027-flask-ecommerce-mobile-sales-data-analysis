"""
角色管理路由模块
提供角色的增删改查、菜单分配等接口
"""
from flask import Blueprint, request
from backend.models import db, Role, Menu
from backend.utils.auth import login_required
from backend.utils.response import success, error, page_response

role_bp = Blueprint('role', __name__, url_prefix='/api/role')


@role_bp.route('/list', methods=['GET'])
@login_required
def role_list():
    """获取角色列表（分页）"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    name = request.args.get('name', '').strip()

    query = Role.query
    if name:
        query = query.filter(Role.name.like(f'%{name}%'))

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return page_response([r.to_dict() for r in items], total, page, page_size)


@role_bp.route('/all', methods=['GET'])
@login_required
def role_all():
    """获取全部角色（不分页，用于下拉选择）"""
    roles = Role.query.filter_by(status=1).all()
    return success([r.to_dict() for r in roles])


@role_bp.route('/add', methods=['POST'])
@login_required
def add_role():
    """新增角色"""
    data = request.get_json()
    name = data.get('name', '').strip()
    if not name:
        return error('角色名称不能为空')
    if Role.query.filter_by(name=name).first():
        return error('角色名称已存在')

    role = Role(
        name=name,
        description=data.get('description', ''),
        status=data.get('status', 1)
    )
    db.session.add(role)
    db.session.commit()
    return success(role.to_dict(), '添加成功')


@role_bp.route('/update', methods=['PUT'])
@login_required
def update_role():
    """修改角色"""
    data = request.get_json()
    role = Role.query.get(data.get('id'))
    if not role:
        return error('角色不存在')

    if 'name' in data:
        # 检查名称是否被其他角色占用
        existing = Role.query.filter(Role.name == data['name'], Role.id != role.id).first()
        if existing:
            return error('角色名称已存在')
        role.name = data['name'].strip()
    if 'description' in data:
        role.description = data['description']
    if 'status' in data:
        role.status = data['status']

    db.session.commit()
    return success(role.to_dict(), '修改成功')


@role_bp.route('/delete/<int:role_id>', methods=['DELETE'])
@login_required
def delete_role(role_id):
    """删除角色"""
    role = Role.query.get(role_id)
    if not role:
        return error('角色不存在')
    if role.id in (1, 2):
        return error('系统内置角色不能删除')
    if role.users.count() > 0:
        return error('该角色下有用户，不能删除')

    db.session.delete(role)
    db.session.commit()
    return success(msg='删除成功')


@role_bp.route('/menus/<int:role_id>', methods=['GET'])
@login_required
def get_role_menus(role_id):
    """获取角色已分配的菜单ID列表"""
    role = Role.query.get(role_id)
    if not role:
        return error('角色不存在')
    menu_ids = [m.id for m in role.menus]
    return success(menu_ids)


@role_bp.route('/assign_menus', methods=['POST'])
@login_required
def assign_menus():
    """为角色分配菜单"""
    data = request.get_json()
    role_id = data.get('role_id')
    menu_ids = data.get('menu_ids', [])

    role = Role.query.get(role_id)
    if not role:
        return error('角色不存在')

    # 查询选中的菜单对象并更新关联关系
    menus = Menu.query.filter(Menu.id.in_(menu_ids)).all() if menu_ids else []
    role.menus = menus
    db.session.commit()
    return success(msg='菜单分配成功')
