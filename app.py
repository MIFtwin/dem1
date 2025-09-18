from flask import Flask, render_template, request, jsonify, redirect, url_for
import pandas as pd
import os
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'comfort_secret_key'
app.config['DATABASE'] = 'comfort.db'

# Инициализация базы данных
def init_db():
    conn = sqlite3.connect(app.config['DATABASE'])
    cursor = conn.cursor()

    # Таблица партнеров (с полями email и phone)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS partners (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT,
        phone TEXT,
        rating INTEGER DEFAULT 0,
        sales_volume REAL DEFAULT 0,
        discount REAL DEFAULT 0,
        created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Таблица сотрудников
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        position TEXT,
        equipment_access TEXT,
        bank_details TEXT,
        medical_info TEXT,
        created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    conn.commit()
    conn.close()

# Загрузка данных из Excel
def load_data():
    data = {
        'material_types': [],
        'products': [],
        'product_types': [],
        'product_workshops': [],
        'workshops': []
    }
    try:
        if os.path.exists('data/Material_type_import.xlsx'):
            data['material_types'] = pd.read_excel('data/Material_type_import.xlsx').to_dict('records')
        if os.path.exists('data/Products_import.xlsx'):
            data['products'] = pd.read_excel('data/Products_import.xlsx').to_dict('records')
        if os.path.exists('data/Product_type_import.xlsx'):
            data['product_types'] = pd.read_excel('data/Product_type_import.xlsx').to_dict('records')
        if os.path.exists('data/Product_workshops_import.xlsx'):
            data['product_workshops'] = pd.read_excel('data/Product_workshops_import.xlsx').to_dict('records')
        if os.path.exists('data/Workshops_import.xlsx'):
            data['workshops'] = pd.read_excel('data/Workshops_import.xlsx').to_dict('records')
    except Exception as e:
        print(f"Ошибка загрузки данных: {e}")
    return data

# Глобальная переменная с данными
app_data = load_data()

# Функция для работы с БД
def get_db_connection():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn

# Функция для расчёта скидки
def calculate_discount(sales_volume):
    if sales_volume >= 1_000_000:
        return 15.0
    elif sales_volume >= 500_000:
        return 10.0
    elif sales_volume >= 100_000:
        return 5.0
    else:
        return 0.0

# Главная страница
@app.route('/')
def index():
    return render_template('index.html', data=app_data)

# Страницы для продуктов, материалов, производства
@app.route('/products')
def products():
    return render_template('products.html', data=app_data)

@app.route('/materials')
def materials():
    return render_template('materials.html', data=app_data)

@app.route('/production')
def production():
    return render_template('production.html', data=app_data)

# Маршруты для партнеров
@app.route('/partners')
def partners():
    conn = get_db_connection()
    partners = conn.execute('SELECT * FROM partners ORDER BY created_date DESC').fetchall()
    conn.close()
    partners_list = [dict(partner) for partner in partners]
    return render_template('partners.html', data=app_data, partners=partners_list)

@app.route('/add_partner', methods=['POST'])
def add_partner():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form.get('email', '')
        phone = request.form.get('phone', '')
        rating = int(request.form.get('rating', 0))
        sales_volume = float(request.form.get('sales_volume', 0))
        discount = calculate_discount(sales_volume)
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO partners (name, email, phone, rating, sales_volume, discount)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, email, phone, rating, sales_volume, discount))
        conn.commit()
        conn.close()
        return redirect(url_for('partners'))

@app.route('/update_partner/<int:id>', methods=['POST'])
def update_partner(id):
    if request.method == 'POST':
        name = request.form['name']
        email = request.form.get('email', '')
        phone = request.form.get('phone', '')
        rating = int(request.form.get('rating', 0))
        sales_volume = float(request.form.get('sales_volume', 0))
        discount = calculate_discount(sales_volume)
        conn = get_db_connection()
        conn.execute('''
            UPDATE partners
            SET name = ?, email = ?, phone = ?, rating = ?, sales_volume = ?, discount = ?
            WHERE id = ?
        ''', (name, email, phone, rating, sales_volume, discount, id))
        conn.commit()
        conn.close()
        return redirect(url_for('partners'))

@app.route('/delete_partner/<int:id>')
def delete_partner(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM partners WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('partners'))

# Маршруты для сотрудников
@app.route('/employees')
def employees():
    conn = get_db_connection()
    employees = conn.execute('SELECT * FROM employees ORDER BY created_date DESC').fetchall()
    conn.close()
    employees_list = [dict(employee) for employee in employees]
    return render_template('employees.html', data=app_data, employees=employees_list)

@app.route('/add_employee', methods=['POST'])
def add_employee():
    if request.method == 'POST':
        full_name = request.form['full_name']
        position = request.form['position']
        equipment_access = request.form.get('equipment_access', '')
        bank_details = request.form.get('bank_details', '')
        medical_info = request.form.get('medical_info', '')
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO employees (full_name, position, equipment_access, bank_details, medical_info)
            VALUES (?, ?, ?, ?, ?)
        ''', (full_name, position, equipment_access, bank_details, medical_info))
        conn.commit()
        conn.close()
        return redirect(url_for('employees'))

@app.route('/update_employee/<int:id>', methods=['POST'])
def update_employee(id):
    if request.method == 'POST':
        full_name = request.form['full_name']
        position = request.form['position']
        equipment_access = request.form.get('equipment_access', '')
        bank_details = request.form.get('bank_details', '')
        medical_info = request.form.get('medical_info', '')
        conn = get_db_connection()
        conn.execute('''
            UPDATE employees
            SET full_name = ?, position = ?, equipment_access = ?,
                bank_details = ?, medical_info = ?
            WHERE id = ?
        ''', (full_name, position, equipment_access, bank_details, medical_info, id))
        conn.commit()
        conn.close()
        return redirect(url_for('employees'))

@app.route('/delete_employee/<int:id>')
def delete_employee(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM employees WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('employees'))

# API маршруты
@app.route('/api/products')
def api_products():
    return jsonify(app_data['products'])

@app.route('/api/materials')
def api_materials():
    return jsonify(app_data['material_types'])

if __name__ == '__main__':
    if not os.path.exists('data'):
        os.makedirs('data')
    init_db()  # Инициализируем базу данных
    app.run(debug=True, port=5000)
