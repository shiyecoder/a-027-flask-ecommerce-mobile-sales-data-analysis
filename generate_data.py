#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成6000条京东手机销售模拟数据并保存到CSV文件
"""

import csv
import random
import os
from datetime import datetime, timedelta

BRANDS_WEIGHT = {
    "华为": 20, "苹果": 18, "小米": 16, "OPPO": 12,
    "vivo": 12, "荣耀": 10, "三星": 6, "一加": 4, "真我": 2,
}

MODEL_PRICES = {
    ("华为", "Mate 60 Pro"):  6999, ("华为", "Mate 60"):       5499,
    ("华为", "Pura 70 Pro"):  6499, ("华为", "Pura 70"):       5499,
    ("华为", "nova 12"):      2499, ("华为", "nova 12 Pro"):    2999,
    ("华为", "Pocket 2"):     7499, ("华为", "畅享 70"):        1049,

    ("苹果", "iPhone 15 Pro Max"): 9999, ("苹果", "iPhone 15 Pro"): 7999,
    ("苹果", "iPhone 15"):         5999, ("苹果", "iPhone 15 Plus"): 6999,
    ("苹果", "iPhone 14"):         4599, ("苹果", "iPhone SE 3"):    3499,

    ("小米", "小米14 Ultra"): 5999, ("小米", "小米14 Pro"):     4599,
    ("小米", "小米14"):       3999, ("小米", "Redmi K70 Pro"):  2999,
    ("小米", "Redmi K70"):    2499, ("小米", "Redmi Note 13"):  1199,
    ("小米", "小米13"):       2999,

    ("OPPO", "Find X7 Ultra"): 5999, ("OPPO", "Find X7"):      3999,
    ("OPPO", "Reno 11 Pro"):   2999, ("OPPO", "Reno 11"):      2499,
    ("OPPO", "A3 Pro"):        1599, ("OPPO", "K12"):           1799,

    ("vivo", "X100 Ultra"): 5999, ("vivo", "X100 Pro"):    4999,
    ("vivo", "X100"):       3999, ("vivo", "S19 Pro"):     2999,
    ("vivo", "S19"):        2499, ("vivo", "iQOO 12"):     3999,
    ("vivo", "iQOO Neo9"):  2299,

    ("荣耀", "Magic6 Pro"): 5499, ("荣耀", "Magic6"):     3799,
    ("荣耀", "Magic V2"):   7999, ("荣耀", "200 Pro"):     3999,
    ("荣耀", "100 Pro"):    2999, ("荣耀", "X50"):         1399,

    ("三星", "Galaxy S24 Ultra"): 9699, ("三星", "Galaxy S24+"): 7499,
    ("三星", "Galaxy S24"):       5999, ("三星", "Galaxy Z Fold5"): 12999,
    ("三星", "Galaxy A55"):       2699,

    ("一加", "一加12"):      4299, ("一加", "一加Ace 3"):   2599,
    ("一加", "一加Ace 3V"):  1999, ("一加", "一加11"):      2999,

    ("真我", "GT5 Pro"):     2599, ("真我", "GT Neo5 SE"):  1699,
    ("真我", "真我12 Pro+"): 1799, ("真我", "真我V30"):      999,
}

BRAND_MODELS = {}
for (brand, model) in MODEL_PRICES:
    BRAND_MODELS.setdefault(brand, []).append(model)

CHANNELS = ["京东自营", "京东POP", "京东国际", "品牌旗舰店", "授权专卖店"]
CHANNEL_WEIGHTS = [40, 25, 5, 20, 10]

START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2024, 12, 31)
TOTAL_DAYS = (END_DATE - START_DATE).days + 1

MONTH_WEIGHTS = {
    1: 1.0, 2: 0.8, 3: 0.9, 4: 0.85, 5: 0.95, 6: 1.3,
    7: 1.1, 8: 1.0, 9: 1.2, 10: 1.1, 11: 1.8, 12: 1.5,
}


def random_date():
    while True:
        day_offset = random.randint(0, TOTAL_DAYS - 1)
        dt = START_DATE + timedelta(days=day_offset)
        if random.random() < MONTH_WEIGHTS.get(dt.month, 1.0) / 1.8:
            return dt


def classify_price(price):
    if price < 2000:
        return "低端"
    elif price < 5000:
        return "中端"
    else:
        return "高端"


def generate_records(n=6000):
    brand_names = list(BRANDS_WEIGHT.keys())
    brand_weights = [BRANDS_WEIGHT[b] for b in brand_names]

    records = []
    for i in range(1, n + 1):
        brand = random.choices(brand_names, weights=brand_weights, k=1)[0]
        model = random.choice(BRAND_MODELS[brand])

        base_price = MODEL_PRICES[(brand, model)]
        price = round(base_price * random.uniform(0.88, 1.12), 2)

        sales_date = random_date()

        is_high = price > 5000
        if is_high:
            sales_volume = random.randint(5, 300)
        else:
            sales_volume = random.randint(20, 2000)

        if sales_date.month in (6, 11, 12):
            sales_volume = int(sales_volume * random.uniform(1.2, 1.8))

        sales_amount = round(price * sales_volume, 2)

        comment_count = int(sales_volume * random.uniform(0.05, 0.6))
        comment_count = max(comment_count, 0)

        price_range = classify_price(price)

        product_id = f"JD{brand[0]}{i:06d}"

        has_coupon = random.random() < (0.7 if sales_date.month in (6, 11, 12) else 0.35)

        if has_coupon:
            if price < 2000:
                discount = random.choice([30, 50, 80, 100])
            elif price < 5000:
                discount = random.choice([50, 100, 150, 200, 300])
            else:
                discount = random.choice([100, 200, 300, 500, 800])
            coupon_price = round(price - discount, 2)
        else:
            coupon_price = price

        favorite_count = int(sales_volume * random.uniform(0.3, 2.5))

        channel = random.choices(CHANNELS, weights=CHANNEL_WEIGHTS, k=1)[0]
        if brand == "苹果" and channel == "京东国际":
            channel = "京东自营"

        service_score = round(random.uniform(3.8, 5.0), 1)
        if channel == "京东自营":
            service_score = round(random.uniform(4.3, 5.0), 1)
        elif channel == "品牌旗舰店":
            service_score = round(random.uniform(4.1, 5.0), 1)

        records.append({
            "product_id": product_id,
            "brand": brand,
            "model": model,
            "price": price,
            "coupon_price": coupon_price,
            "sales_volume": sales_volume,
            "sales_amount": sales_amount,
            "comment_count": comment_count,
            "favorite_count": favorite_count,
            "sales_date": sales_date.strftime("%Y-%m-%d"),
            "channel": channel,
            "has_coupon": "是" if has_coupon else "否",
            "service_score": service_score,
            "price_range": price_range,
        })

    return records


def main():
    records = generate_records(6000)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(base_dir, "jd_phone_sales.csv")

    fieldnames = [
        "product_id", "brand", "model", "price", "coupon_price",
        "sales_volume", "sales_amount", "comment_count", "favorite_count",
        "sales_date", "channel", "has_coupon", "service_score", "price_range",
    ]

    with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print(f"已生成 {len(records)} 条数据，保存到: {output_path}")

    brand_counts = {}
    for r in records:
        brand_counts[r["brand"]] = brand_counts.get(r["brand"], 0) + 1
    print("\n各品牌数据量：")
    for brand, count in sorted(brand_counts.items(), key=lambda x: -x[1]):
        print(f"  {brand}: {count} 条")

    range_counts = {}
    for r in records:
        range_counts[r["price_range"]] = range_counts.get(r["price_range"], 0) + 1
    print("\n价格区间分布：")
    for pr in ["低端", "中端", "高端"]:
        print(f"  {pr}: {range_counts.get(pr, 0)} 条")

    channel_counts = {}
    for r in records:
        channel_counts[r["channel"]] = channel_counts.get(r["channel"], 0) + 1
    print("\n渠道分布：")
    for ch, cnt in sorted(channel_counts.items(), key=lambda x: -x[1]):
        print(f"  {ch}: {cnt} 条")

    coupon_count = sum(1 for r in records if r["has_coupon"] == "是")
    print(f"\n优惠券：有券 {coupon_count} 条，无券 {len(records) - coupon_count} 条")


if __name__ == "__main__":
    main()
