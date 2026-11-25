"""
手机销售数据模型
存储京东手机销售数据，包含14个字段，对应CSV数据集
"""
from backend.models.database import db
from datetime import datetime


class SalesData(db.Model):
    """手机销售数据表"""
    __tablename__ = 'sales_data'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    product_id = db.Column(db.String(20), unique=True, nullable=False, comment='产品ID')
    brand = db.Column(db.String(20), nullable=False, index=True, comment='品牌')
    model = db.Column(db.String(50), nullable=False, comment='型号')
    price = db.Column(db.Numeric(10, 2), nullable=False, comment='售价')
    coupon_price = db.Column(db.Numeric(10, 2), nullable=False, comment='券后价')
    sales_volume = db.Column(db.Integer, nullable=False, comment='销售量')
    sales_amount = db.Column(db.Numeric(14, 2), nullable=False, comment='销售金额')
    comment_count = db.Column(db.Integer, default=0, comment='评论数')
    favorite_count = db.Column(db.Integer, default=0, comment='收藏数')
    sales_date = db.Column(db.Date, nullable=False, index=True, comment='销售日期')
    channel = db.Column(db.String(20), default='', index=True, comment='销售渠道')
    has_coupon = db.Column(db.String(4), default='否', comment='是否有优惠券')
    service_score = db.Column(db.Numeric(2, 1), default=0, comment='服务评分')
    price_range = db.Column(db.String(10), default='', index=True, comment='价格区间')

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'product_id': self.product_id,
            'brand': self.brand,
            'model': self.model,
            'price': float(self.price),
            'coupon_price': float(self.coupon_price),
            'sales_volume': self.sales_volume,
            'sales_amount': float(self.sales_amount),
            'comment_count': self.comment_count,
            'favorite_count': self.favorite_count,
            'sales_date': self.sales_date.strftime('%Y-%m-%d') if self.sales_date else '',
            'channel': self.channel,
            'has_coupon': self.has_coupon,
            'service_score': float(self.service_score),
            'price_range': self.price_range
        }
