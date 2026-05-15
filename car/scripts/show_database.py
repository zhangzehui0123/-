"""显示数据库内容"""
import sqlite3
from prettytable import PrettyTable

conn = sqlite3.connect('data/car.db')
cursor = conn.cursor()

print('='*70)
print('数据库表结构')
print('='*70)
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
for row in cursor.fetchall():
    if row[0] != 'sqlite_sequence':
        print(f"* {row[0]}")

print('\n' + '='*70)
print('用户信息表 (users)')
print('='*70)
cursor.execute('SELECT id, username, email, phone, created_at FROM users')
users_table = PrettyTable(['ID', '用户名', '邮箱', '电话', '注册时间'])
for row in cursor.fetchall():
    users_table.add_row([row[0], row[1], row[2], row[3], row[4]])
print(users_table)

print('\n' + '='*70)
print('品牌信息表 (brands)')
print('='*70)
cursor.execute('SELECT id, name, country FROM brands')
brands_table = PrettyTable(['ID', '品牌名称', '国家'])
for row in cursor.fetchall():
    brands_table.add_row([row[0], row[1], row[2]])
print(brands_table)

print('\n' + '='*70)
print('车型信息表 (models) - 前10条')
print('='*70)
cursor.execute('SELECT id, brand_id, name, category, body_type, year FROM models LIMIT 10')
models_table = PrettyTable(['ID', '品牌ID', '车型名称', '分类', '车身类型', '年份'])
for row in cursor.fetchall():
    models_table.add_row([row[0], row[1], row[2], row[3], row[4], row[5]])
print(models_table)

print('\n' + '='*70)
print('二手车价格表 (used_car_prices) - 前10条')
print('='*70)
cursor.execute('SELECT id, model_id, year, mileage, price, source FROM used_car_prices LIMIT 10')
used_cars_table = PrettyTable(['ID', '车型ID', '年份', '里程(万km)', '价格(万)', '数据来源'])
for row in cursor.fetchall():
    used_cars_table.add_row([row[0], row[1], row[2], row[3], row[4], row[5]])
print(used_cars_table)

print('\n' + '='*70)
print('评测数据表 (reviews) - 前5条')
print('='*70)
cursor.execute('SELECT id, model_id, title, review_type, source, created_at FROM reviews LIMIT 5')
reviews_table = PrettyTable(['ID', '车型ID', '评测标题', '评测类型', '来源', '创建时间'])
for row in cursor.fetchall():
    title = row[2][:25] + '...' if len(row[2]) > 25 else row[2]
    reviews_table.add_row([row[0], row[1], title, row[3], row[4], row[5]])
print(reviews_table)

print('\n' + '='*70)
print('收藏记录表 (favorites)')
print('='*70)
cursor.execute('SELECT id, user_id, model_id, created_at FROM favorites')
favorites_table = PrettyTable(['ID', '用户ID', '车型ID', '收藏时间'])
for row in cursor.fetchall():
    favorites_table.add_row([row[0], row[1], row[2], row[3]])
print(favorites_table)

print('\n' + '='*70)
print('浏览历史表 (browsing_history)')
print('='*70)
cursor.execute('SELECT id, user_id, model_id, viewed_at FROM browsing_history')
history_table = PrettyTable(['ID', '用户ID', '车型ID', '浏览时间'])
for row in cursor.fetchall():
    history_table.add_row([row[0], row[1], row[2], row[3]])
print(history_table)

print('\n' + '='*70)
print('数据统计汇总')
print('='*70)
cursor.execute('SELECT COUNT(*) FROM users')
users_count = cursor.fetchone()[0]
cursor.execute('SELECT COUNT(*) FROM models')
models_count = cursor.fetchone()[0]
cursor.execute('SELECT COUNT(*) FROM brands')
brands_count = cursor.fetchone()[0]
cursor.execute('SELECT COUNT(*) FROM used_car_prices')
used_cars_count = cursor.fetchone()[0]
cursor.execute('SELECT COUNT(*) FROM reviews')
reviews_count = cursor.fetchone()[0]
cursor.execute('SELECT COUNT(*) FROM favorites')
favorites_count = cursor.fetchone()[0]
cursor.execute('SELECT COUNT(*) FROM browsing_history')
history_count = cursor.fetchone()[0]

stats_table = PrettyTable(['数据类型', '记录数量'])
stats_table.add_row(['用户', users_count])
stats_table.add_row(['车型', models_count])
stats_table.add_row(['品牌', brands_count])
stats_table.add_row(['二手车价格', used_cars_count])
stats_table.add_row(['评测', reviews_count])
stats_table.add_row(['收藏', favorites_count])
stats_table.add_row(['浏览历史', history_count])
print(stats_table)

conn.close()
