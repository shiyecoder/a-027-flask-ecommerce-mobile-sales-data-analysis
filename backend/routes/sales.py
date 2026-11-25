"""
销售数据管理路由模块
提供手机销售数据的增删改查、搜索筛选等接口
"""
from flask import Blueprint, request
from backend.models import db, SalesData
from backend.utils.auth import login_required
from backend.utils.response import success, error, page_response

sales_bp = Blueprint('sales', __name__, url_prefix='/api/sales')


@sales_bp.route('/list', methods=['GET'])
@login_required
def sales_list():
    """
    获取销售数据列表（分页+多条件搜索）
    支持按品牌、型号、渠道、价格区间、优惠券、日期范围筛选
    """
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    brand = request.args.get('brand', '').strip()
    model = request.args.get('model', '').strip()
    channel = request.args.get('channel', '').strip()
    price_range = request.args.get('price_range', '').strip()
    has_coupon = request.args.get('has_coupon', '').strip()
    start_date = request.args.get('start_date', '').strip()
    end_date = request.args.get('end_date', '').strip()

    query = SalesData.query

    # 拼接筛选条件
    if brand:
        query = query.filter(SalesData.brand == brand)
    if model:
        query = query.filter(SalesData.model.like(f'%{model}%'))
    if channel:
        query = query.filter(SalesData.channel == channel)
    if price_range:
        query = query.filter(SalesData.price_range == price_range)
    if has_coupon:
        query = query.filter(SalesData.has_coupon == has_coupon)
    if start_date:
        query = query.filter(SalesData.sales_date >= start_date)
    if end_date:
        query = query.filter(SalesData.sales_date <= end_date)

    query = query.order_by(SalesData.sales_date.desc())
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return page_response([s.to_dict() for s in items], total, page, page_size)


@sales_bp.route('/detail/<int:sid>', methods=['GET'])
@login_required
def sales_detail(sid):
    """获取单条销售数据详情"""
    item = SalesData.query.get(sid)
    if not item:
        return error('数据不存在')
    return success(item.to_dict())


@sales_bp.route('/add', methods=['POST'])
@login_required
def add_sales():
    """新增销售数据"""
    data = request.get_json()
    if not data.get('product_id') or not data.get('brand'):
        return error('产品ID和品牌不能为空')

    if SalesData.query.filter_by(product_id=data['product_id']).first():
        return error('产品ID已存在')

    item = SalesData(
        product_id=data['product_id'],
        brand=data['brand'],
        model=data.get('model', ''),
        price=data.get('price', 0),
        coupon_price=data.get('coupon_price', 0),
        sales_volume=data.get('sales_volume', 0),
        sales_amount=data.get('sales_amount', 0),
        comment_count=data.get('comment_count', 0),
        favorite_count=data.get('favorite_count', 0),
        sales_date=data.get('sales_date'),
        channel=data.get('channel', ''),
        has_coupon=data.get('has_coupon', '否'),
        service_score=data.get('service_score', 0),
        price_range=data.get('price_range', '')
    )
    db.session.add(item)
    db.session.commit()
    return success(item.to_dict(), '添加成功')


@sales_bp.route('/update', methods=['PUT'])
@login_required
def update_sales():
    """修改销售数据"""
    data = request.get_json()
    item = SalesData.query.get(data.get('id'))
    if not item:
        return error('数据不存在')

    fields = ['product_id', 'brand', 'model', 'price', 'coupon_price',
              'sales_volume', 'sales_amount', 'comment_count', 'favorite_count',
              'sales_date', 'channel', 'has_coupon', 'service_score', 'price_range']
    for field in fields:
        if field in data:
            setattr(item, field, data[field])

    db.session.commit()
    return success(item.to_dict(), '修改成功')


@sales_bp.route('/delete/<int:sid>', methods=['DELETE'])
@login_required
def delete_sales(sid):
    """删除销售数据"""
    item = SalesData.query.get(sid)
    if not item:
        return error('数据不存在')
    db.session.delete(item)
    db.session.commit()
    return success(msg='删除成功')


@sales_bp.route('/brands', methods=['GET'])
@login_required
def get_brands():
    """获取所有品牌列表（用于下拉筛选）"""
    brands = db.session.query(SalesData.brand).distinct().order_by(SalesData.brand).all()
    return success([b[0] for b in brands])


@sales_bp.route('/channels', methods=['GET'])
@login_required
def get_channels():
    """获取所有渠道列表（用于下拉筛选）"""
    channels = db.session.query(SalesData.channel).distinct().order_by(SalesData.channel).all()
    return success([c[0] for c in channels])
