"""
数据大屏路由模块
为三个数据大屏页面提供专用统计数据接口
大屏1：销售总览大屏 - 宏观销售指标和趋势
大屏2：品牌竞争大屏 - 品牌间对比分析
大屏3：渠道与用户大屏 - 渠道表现和用户行为
"""
from flask import Blueprint
from backend.models import db, SalesData
from backend.utils.auth import login_required
from backend.utils.response import success
from sqlalchemy import func, case

screen_bp = Blueprint('screen', __name__, url_prefix='/api/screen')


@screen_bp.route('/screen1', methods=['GET'])
@login_required
def screen1():
    """
    大屏1：销售总览大屏
    包含核心指标卡片、月度趋势、价格区间分布、日销量走势
    """
    # 核心指标
    overview = db.session.query(
        func.sum(SalesData.sales_volume).label('total_volume'),
        func.sum(SalesData.sales_amount).label('total_amount'),
        func.count(SalesData.id).label('total_records'),
        func.avg(SalesData.price).label('avg_price'),
        func.avg(SalesData.service_score).label('avg_score'),
        func.sum(SalesData.comment_count).label('total_comments')
    ).first()

    # 月度销售趋势
    monthly = db.session.query(
        func.date_format(SalesData.sales_date, '%Y-%m').label('month'),
        func.sum(SalesData.sales_volume).label('volume'),
        func.sum(SalesData.sales_amount).label('amount')
    ).group_by('month').order_by('month').all()

    # 价格区间销售额分布
    price_dist = db.session.query(
        SalesData.price_range,
        func.sum(SalesData.sales_amount).label('amount'),
        func.sum(SalesData.sales_volume).label('volume')
    ).group_by(SalesData.price_range).all()

    order = {'低端': 0, '中端': 1, '高端': 2}
    price_dist = sorted(price_dist, key=lambda x: order.get(x.price_range, 99))

    # 每日销量走势（最近30条日数据）
    daily = db.session.query(
        func.date_format(SalesData.sales_date, '%m-%d').label('day'),
        func.sum(SalesData.sales_volume).label('volume')
    ).group_by(SalesData.sales_date).order_by(SalesData.sales_date.desc()).limit(30).all()
    daily = list(reversed(daily))

    return success({
        'overview': {
            'total_volume': int(overview.total_volume or 0),
            'total_amount': round(float(overview.total_amount or 0), 2),
            'total_records': int(overview.total_records or 0),
            'avg_price': round(float(overview.avg_price or 0), 2),
            'avg_score': round(float(overview.avg_score or 0), 1),
            'total_comments': int(overview.total_comments or 0)
        },
        'monthly': {
            'months': [r.month for r in monthly],
            'volumes': [int(r.volume) for r in monthly],
            'amounts': [round(float(r.amount), 2) for r in monthly]
        },
        'price_dist': {
            'ranges': [r.price_range for r in price_dist],
            'amounts': [round(float(r.amount), 2) for r in price_dist],
            'volumes': [int(r.volume) for r in price_dist]
        },
        'daily': {
            'days': [r.day for r in daily],
            'volumes': [int(r.volume) for r in daily]
        }
    })


@screen_bp.route('/screen2', methods=['GET'])
@login_required
def screen2():
    """
    大屏2：品牌竞争分析大屏
    包含品牌市场份额、品牌销量排名、品牌平均价格、品牌月度趋势、热销机型TOP10
    """
    # 品牌市场份额（饼图）
    brand_share = db.session.query(
        SalesData.brand,
        func.sum(SalesData.sales_amount).label('amount')
    ).group_by(SalesData.brand).order_by(func.sum(SalesData.sales_amount).desc()).all()

    total_amount = sum(float(r.amount) for r in brand_share)

    # 品牌综合指标（雷达图数据）
    brand_stats = db.session.query(
        SalesData.brand,
        func.sum(SalesData.sales_volume).label('volume'),
        func.avg(SalesData.price).label('avg_price'),
        func.avg(SalesData.service_score).label('avg_score'),
        func.sum(SalesData.comment_count).label('comments'),
        func.sum(SalesData.favorite_count).label('favorites')
    ).group_by(SalesData.brand).order_by(func.sum(SalesData.sales_volume).desc()).all()

    # 品牌月度销量趋势（前5品牌）
    top5_brands = [r.brand for r in brand_stats[:5]]
    brand_monthly = db.session.query(
        SalesData.brand,
        func.date_format(SalesData.sales_date, '%Y-%m').label('month'),
        func.sum(SalesData.sales_volume).label('volume')
    ).filter(SalesData.brand.in_(top5_brands))\
     .group_by(SalesData.brand, 'month')\
     .order_by('month').all()

    # 整理品牌月度数据
    months_set = sorted(set(r.month for r in brand_monthly))
    brand_monthly_data = {}
    for r in brand_monthly:
        if r.brand not in brand_monthly_data:
            brand_monthly_data[r.brand] = {}
        brand_monthly_data[r.brand][r.month] = int(r.volume)

    # 热销机型TOP10
    top_models = db.session.query(
        SalesData.brand,
        SalesData.model,
        func.sum(SalesData.sales_volume).label('volume'),
        func.avg(SalesData.price).label('avg_price')
    ).group_by(SalesData.brand, SalesData.model)\
     .order_by(func.sum(SalesData.sales_volume).desc())\
     .limit(10).all()

    # 品牌价格区间分布
    brand_price = db.session.query(
        SalesData.brand,
        SalesData.price_range,
        func.count(SalesData.id).label('count')
    ).group_by(SalesData.brand, SalesData.price_range).all()

    brand_price_data = {}
    for r in brand_price:
        if r.brand not in brand_price_data:
            brand_price_data[r.brand] = {'低端': 0, '中端': 0, '高端': 0}
        brand_price_data[r.brand][r.price_range] = int(r.count)

    return success({
        'brand_share': [
            {'name': r.brand, 'value': round(float(r.amount), 2),
             'percent': round(float(r.amount) / total_amount * 100, 1) if total_amount else 0}
            for r in brand_share
        ],
        'brand_stats': [
            {
                'brand': r.brand,
                'volume': int(r.volume),
                'avg_price': round(float(r.avg_price), 2),
                'avg_score': round(float(r.avg_score), 2),
                'comments': int(r.comments),
                'favorites': int(r.favorites)
            }
            for r in brand_stats
        ],
        'brand_monthly': {
            'months': months_set,
            'series': [
                {
                    'name': brand,
                    'data': [brand_monthly_data.get(brand, {}).get(m, 0) for m in months_set]
                }
                for brand in top5_brands
            ]
        },
        'top_models': {
            'models': [f"{r.brand} {r.model}" for r in top_models],
            'volumes': [int(r.volume) for r in top_models],
            'prices': [round(float(r.avg_price), 2) for r in top_models]
        },
        'brand_price': brand_price_data
    })


@screen_bp.route('/screen3', methods=['GET'])
@login_required
def screen3():
    """
    大屏3：渠道与用户分析大屏
    包含渠道销售占比、渠道评分对比、优惠券效果、收藏与评论、渠道月度趋势
    """
    # 渠道销售额占比（饼图）
    channel_share = db.session.query(
        SalesData.channel,
        func.sum(SalesData.sales_amount).label('amount'),
        func.sum(SalesData.sales_volume).label('volume')
    ).group_by(SalesData.channel).order_by(func.sum(SalesData.sales_amount).desc()).all()

    # 渠道服务评分对比（柱状图）
    channel_score = db.session.query(
        SalesData.channel,
        func.avg(SalesData.service_score).label('avg_score'),
        func.count(SalesData.id).label('count')
    ).group_by(SalesData.channel).all()

    # 优惠券效果分析
    coupon_analysis = db.session.query(
        SalesData.has_coupon,
        func.avg(SalesData.sales_volume).label('avg_volume'),
        func.avg(SalesData.price).label('avg_price'),
        func.avg(SalesData.coupon_price).label('avg_coupon_price'),
        func.avg(SalesData.service_score).label('avg_score'),
        func.count(SalesData.id).label('count')
    ).group_by(SalesData.has_coupon).all()

    # 收藏与评论关系散点数据（取样200条）
    scatter_data = db.session.query(
        SalesData.favorite_count,
        SalesData.comment_count,
        SalesData.brand,
        SalesData.sales_volume
    ).limit(200).all()

    # 渠道月度销售趋势
    channel_monthly = db.session.query(
        SalesData.channel,
        func.date_format(SalesData.sales_date, '%Y-%m').label('month'),
        func.sum(SalesData.sales_volume).label('volume')
    ).group_by(SalesData.channel, 'month').order_by('month').all()

    months_set = sorted(set(r.month for r in channel_monthly))
    channels = list(set(r.channel for r in channel_monthly))
    channel_monthly_data = {}
    for r in channel_monthly:
        if r.channel not in channel_monthly_data:
            channel_monthly_data[r.channel] = {}
        channel_monthly_data[r.channel][r.month] = int(r.volume)

    # 价格区间优惠券占比
    coupon_by_price = db.session.query(
        SalesData.price_range,
        SalesData.has_coupon,
        func.count(SalesData.id).label('count')
    ).group_by(SalesData.price_range, SalesData.has_coupon).all()

    coupon_price_data = {}
    for r in coupon_by_price:
        if r.price_range not in coupon_price_data:
            coupon_price_data[r.price_range] = {'是': 0, '否': 0}
        coupon_price_data[r.price_range][r.has_coupon] = int(r.count)

    return success({
        'channel_share': [
            {'name': r.channel, 'amount': round(float(r.amount), 2), 'volume': int(r.volume)}
            for r in channel_share
        ],
        'channel_score': [
            {'channel': r.channel, 'avg_score': round(float(r.avg_score), 2), 'count': int(r.count)}
            for r in channel_score
        ],
        'coupon_analysis': [
            {
                'has_coupon': r.has_coupon,
                'avg_volume': round(float(r.avg_volume), 1),
                'avg_price': round(float(r.avg_price or 0), 2),
                'avg_coupon_price': round(float(r.avg_coupon_price or 0), 2),
                'avg_score': round(float(r.avg_score), 2),
                'count': int(r.count)
            }
            for r in coupon_analysis
        ],
        'scatter': [
            {'favorites': r.favorite_count, 'comments': r.comment_count,
             'brand': r.brand, 'volume': r.sales_volume}
            for r in scatter_data
        ],
        'channel_monthly': {
            'months': months_set,
            'series': [
                {
                    'name': ch,
                    'data': [channel_monthly_data.get(ch, {}).get(m, 0) for m in months_set]
                }
                for ch in channels
            ]
        },
        'coupon_by_price': coupon_price_data
    })
