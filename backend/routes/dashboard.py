"""
仪表盘数据统计路由模块
为首页提供7个图表所需的统计数据接口
"""
from flask import Blueprint
from backend.models import db, SalesData
from backend.utils.auth import login_required
from backend.utils.response import success
from sqlalchemy import func, case

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/api/dashboard')


@dashboard_bp.route('/overview', methods=['GET'])
@login_required
def overview():
    """
    首页概览数据：总销量、总销售额、总记录数、品牌数、平均服务评分、有券占比
    """
    result = db.session.query(
        func.sum(SalesData.sales_volume).label('total_volume'),
        func.sum(SalesData.sales_amount).label('total_amount'),
        func.count(SalesData.id).label('total_records'),
        func.count(func.distinct(SalesData.brand)).label('brand_count'),
        func.avg(SalesData.service_score).label('avg_score'),
        func.sum(case((SalesData.has_coupon == '是', 1), else_=0)).label('coupon_count')
    ).first()

    return success({
        'total_volume': int(result.total_volume or 0),
        'total_amount': float(result.total_amount or 0),
        'total_records': int(result.total_records or 0),
        'brand_count': int(result.brand_count or 0),
        'avg_score': round(float(result.avg_score or 0), 1),
        'coupon_rate': round(int(result.coupon_count or 0) / max(int(result.total_records or 1), 1) * 100, 1)
    })


@dashboard_bp.route('/brand_sales', methods=['GET'])
@login_required
def brand_sales():
    """图表1：各品牌销量排名（柱状图）"""
    results = db.session.query(
        SalesData.brand,
        func.sum(SalesData.sales_volume).label('total_volume')
    ).group_by(SalesData.brand).order_by(func.sum(SalesData.sales_volume).desc()).all()

    return success({
        'brands': [r.brand for r in results],
        'volumes': [int(r.total_volume) for r in results]
    })


@dashboard_bp.route('/brand_amount', methods=['GET'])
@login_required
def brand_amount():
    """图表2：各品牌销售额占比（饼图）"""
    results = db.session.query(
        SalesData.brand,
        func.sum(SalesData.sales_amount).label('total_amount')
    ).group_by(SalesData.brand).order_by(func.sum(SalesData.sales_amount).desc()).all()

    return success([
        {'name': r.brand, 'value': round(float(r.total_amount), 2)}
        for r in results
    ])


@dashboard_bp.route('/monthly_trend', methods=['GET'])
@login_required
def monthly_trend():
    """图表3：月度销售趋势（折线图）"""
    results = db.session.query(
        func.date_format(SalesData.sales_date, '%Y-%m').label('month'),
        func.sum(SalesData.sales_volume).label('volume'),
        func.sum(SalesData.sales_amount).label('amount')
    ).group_by('month').order_by('month').all()

    return success({
        'months': [r.month for r in results],
        'volumes': [int(r.volume) for r in results],
        'amounts': [round(float(r.amount), 2) for r in results]
    })


@dashboard_bp.route('/price_distribution', methods=['GET'])
@login_required
def price_distribution():
    """图表4：价格区间分布（柱状图）"""
    results = db.session.query(
        SalesData.price_range,
        func.count(SalesData.id).label('count'),
        func.sum(SalesData.sales_volume).label('volume')
    ).group_by(SalesData.price_range).all()

    # 固定排序顺序
    order = {'低端': 0, '中端': 1, '高端': 2}
    results = sorted(results, key=lambda x: order.get(x.price_range, 99))

    return success({
        'ranges': [r.price_range for r in results],
        'counts': [int(r.count) for r in results],
        'volumes': [int(r.volume) for r in results]
    })


@dashboard_bp.route('/channel_analysis', methods=['GET'])
@login_required
def channel_analysis():
    """图表5：渠道销售分析（饼图）"""
    results = db.session.query(
        SalesData.channel,
        func.sum(SalesData.sales_volume).label('volume'),
        func.sum(SalesData.sales_amount).label('amount')
    ).group_by(SalesData.channel).order_by(func.sum(SalesData.sales_amount).desc()).all()

    return success([
        {'name': r.channel, 'volume': int(r.volume), 'amount': round(float(r.amount), 2)}
        for r in results
    ])


@dashboard_bp.route('/coupon_effect', methods=['GET'])
@login_required
def coupon_effect():
    """图表6：优惠券效果对比（柱状图）"""
    results = db.session.query(
        SalesData.has_coupon,
        func.avg(SalesData.sales_volume).label('avg_volume'),
        func.avg(SalesData.service_score).label('avg_score'),
        func.count(SalesData.id).label('count')
    ).group_by(SalesData.has_coupon).all()

    return success([
        {
            'has_coupon': r.has_coupon,
            'avg_volume': round(float(r.avg_volume), 1),
            'avg_score': round(float(r.avg_score), 2),
            'count': int(r.count)
        }
        for r in results
    ])


@dashboard_bp.route('/top_models', methods=['GET'])
@login_required
def top_models():
    """图表7：热销机型TOP10（横向柱状图）"""
    results = db.session.query(
        SalesData.brand,
        SalesData.model,
        func.sum(SalesData.sales_volume).label('total_volume')
    ).group_by(SalesData.brand, SalesData.model)\
     .order_by(func.sum(SalesData.sales_volume).desc())\
     .limit(10).all()

    return success({
        'models': [f"{r.brand} {r.model}" for r in results],
        'volumes': [int(r.total_volume) for r in results]
    })


@dashboard_bp.route('/brand_avg_price', methods=['GET'])
@login_required
def brand_avg_price():
    """图表8：各品牌平均售价对比（柱状图）"""
    results = db.session.query(
        SalesData.brand,
        func.avg(SalesData.price).label('avg_price')
    ).group_by(SalesData.brand).order_by(func.avg(SalesData.price).desc()).all()

    return success({
        'brands': [r.brand for r in results],
        'prices': [round(float(r.avg_price), 2) for r in results]
    })


@dashboard_bp.route('/brand_score', methods=['GET'])
@login_required
def brand_score():
    """图表9：各品牌服务评分雷达图"""
    results = db.session.query(
        SalesData.brand,
        func.avg(SalesData.service_score).label('avg_score'),
        func.avg(SalesData.comment_count).label('avg_comments'),
        func.avg(SalesData.favorite_count).label('avg_favorites'),
        func.avg(SalesData.sales_volume).label('avg_volume')
    ).group_by(SalesData.brand).order_by(SalesData.brand).all()

    return success({
        'brands': [r.brand for r in results],
        'scores': [round(float(r.avg_score), 2) for r in results],
        'comments': [round(float(r.avg_comments), 1) for r in results],
        'favorites': [round(float(r.avg_favorites), 1) for r in results],
        'volumes': [round(float(r.avg_volume), 1) for r in results]
    })
