"""
数据库初始化脚本
功能：创建数据库、初始化表结构、导入CSV销售数据、创建默认角色/菜单/管理员账号
运行方式：python backend/init_db.py
"""
import os
import sys
import csv
import pymysql

# 将项目根目录加入路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app import create_app
from backend.models import db, User, Role, Menu, SalesData
from backend.config import Config


def create_database():
    """如果数据库不存在则创建"""
    conn = pymysql.connect(host='localhost', user='root', password='123456', charset='utf8mb4')
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS jd_phone_sales DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    conn.commit()
    cursor.close()
    conn.close()
    print("[1/5] 数据库创建成功")


def init_menus():
    """初始化系统菜单"""
    menus = [
        # 顶级菜单
        Menu(id=1, name='首页', path='/dashboard', icon='el-icon-s-home', parent_id=0, sort_order=1, status=1),
        Menu(id=2, name='销售数据管理', path='/sales', icon='el-icon-s-data', parent_id=0, sort_order=2, status=1),
        Menu(id=3, name='数据大屏', path='', icon='el-icon-monitor', parent_id=0, sort_order=3, status=1),
        Menu(id=4, name='系统管理', path='', icon='el-icon-s-tools', parent_id=0, sort_order=4, status=1),
        # 数据大屏子菜单
        Menu(id=5, name='销售总览大屏', path='/screen1', icon='el-icon-data-line', parent_id=3, sort_order=1, status=1),
        Menu(id=6, name='品牌竞争大屏', path='/screen2', icon='el-icon-s-marketing', parent_id=3, sort_order=2, status=1),
        Menu(id=7, name='渠道分析大屏', path='/screen3', icon='el-icon-pie-chart', parent_id=3, sort_order=3, status=1),
        # 系统管理子菜单
        Menu(id=8, name='用户管理', path='/users', icon='el-icon-user', parent_id=4, sort_order=1, status=1),
        Menu(id=9, name='角色管理', path='/roles', icon='el-icon-s-custom', parent_id=4, sort_order=2, status=1),
        Menu(id=10, name='菜单管理', path='/menus', icon='el-icon-menu', parent_id=4, sort_order=3, status=1),
        Menu(id=11, name='个人中心', path='/profile', icon='el-icon-user-solid', parent_id=0, sort_order=5, status=1),
    ]
    for menu in menus:
        existing = Menu.query.get(menu.id)
        if not existing:
            db.session.add(menu)
    db.session.commit()
    print("[2/5] 菜单初始化成功")


def init_roles():
    """初始化系统角色并分配菜单"""
    # 管理员角色
    admin_role = Role.query.get(1)
    if not admin_role:
        admin_role = Role(id=1, name='管理员', description='系统管理员，拥有全部权限')
        db.session.add(admin_role)
        db.session.flush()

    # 普通用户角色
    user_role = Role.query.get(2)
    if not user_role:
        user_role = Role(id=2, name='普通用户', description='普通用户，拥有基本查看权限')
        db.session.add(user_role)
        db.session.flush()

    # 管理员拥有所有菜单
    all_menus = Menu.query.all()
    admin_role.menus = all_menus

    # 普通用户拥有首页、销售数据、数据大屏、个人中心
    user_menus = Menu.query.filter(Menu.id.in_([1, 2, 3, 5, 6, 7, 11])).all()
    user_role.menus = user_menus

    db.session.commit()
    print("[3/5] 角色初始化成功")


def init_admin():
    """创建默认管理员账号"""
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(username='admin', nickname='系统管理员', role_id=1, status=1)
        admin.set_password('123456')
        db.session.add(admin)
        db.session.commit()
    print("[4/5] 管理员账号创建成功 (admin / 123456)")


def import_csv():
    """从CSV文件批量导入销售数据"""
    csv_path = Config.CSV_FILE
    if not os.path.exists(csv_path):
        print(f"[5/5] CSV文件不存在: {csv_path}")
        return

    # 如果已有数据则跳过导入
    existing_count = SalesData.query.count()
    if existing_count > 0:
        print(f"[5/5] 数据库已有 {existing_count} 条销售数据，跳过CSV导入")
        return

    # 读取CSV并批量插入
    with open(csv_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        batch = []
        count = 0
        for row in reader:
            item = SalesData(
                product_id=row['product_id'],
                brand=row['brand'],
                model=row['model'],
                price=float(row['price']),
                coupon_price=float(row['coupon_price']),
                sales_volume=int(row['sales_volume']),
                sales_amount=float(row['sales_amount']),
                comment_count=int(row['comment_count']),
                favorite_count=int(row['favorite_count']),
                sales_date=row['sales_date'],
                channel=row['channel'],
                has_coupon=row['has_coupon'],
                service_score=float(row['service_score']),
                price_range=row['price_range']
            )
            batch.append(item)
            count += 1

            # 每500条提交一次，提升导入效率
            if len(batch) >= 500:
                db.session.bulk_save_objects(batch)
                db.session.commit()
                batch = []
                print(f"  已导入 {count} 条...")

        # 提交剩余数据
        if batch:
            db.session.bulk_save_objects(batch)
            db.session.commit()

    print(f"[5/5] CSV数据导入成功，共 {count} 条")


if __name__ == '__main__':
    print("=" * 50)
    print("京东手机销售数据分析系统 - 数据库初始化")
    print("=" * 50)

    create_database()

    app = create_app()
    with app.app_context():
        db.create_all()
        init_menus()
        init_roles()
        init_admin()
        import_csv()

    print("=" * 50)
    print("初始化完成！可以启动系统了。")
    print("=" * 50)
