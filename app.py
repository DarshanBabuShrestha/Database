from flask import Flask, render_template, request, redirect, url_for
from mysql.connector import connect, Error

app = Flask(__name__)

# --- Database configuration ---
DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': '',
    'database': 'test'  # Update with your database name
}

def get_connection():
    return connect(**DB_CONFIG)

def init_db():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS employees (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(100) NOT NULL UNIQUE
                );
            """)
        conn.commit()

init_db()

# --- Routes ---
@app.route('/total_revenue')
def total_revenue():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT SUM(TotalRevenue) FROM ItemSalesSummary")
            total = cur.fetchone()[0]
    return render_template("total_revenue.html", total=total)
@app.route('/top_customer')
def top_customer():
    with get_connection() as conn:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT Cname, LoyaltyScore FROM TopLoyalCustomers ORDER BY LoyaltyScore DESC ")
                customers = cur.fetchall()
                columns = [desc[0] for desc in cur.description]
    return render_template("top_customer.html", customers=customers, columns=columns)

@app.route('/mid_loyalty_customers')
def mid_loyalty_customers():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT Cname, LoyaltyScore FROM TopLoyalCustomers WHERE LoyaltyScore BETWEEN 4 AND 5")
            customers = cur.fetchall()
            columns = [desc[0] for desc in cur.description]
    return render_template("mid_loyalty_customers.html", customers=customers, columns=columns)
@app.route('/items_over_50')
def items_over_50():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT Iname, TotalQuantitySold FROM ItemSalesSummary WHERE TotalQuantitySold > 50")
            items = cur.fetchall()
            columns = [desc[0] for desc in cur.description]
    return render_template("items_over_50.html", items=items, columns=columns)
@app.route('/top_items')
def top_items():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT Iname, TotalRevenue FROM ItemSalesSummary ORDER BY TotalRevenue DESC LIMIT 3")
            items = cur.fetchall()
            columns = [desc[0] for desc in cur.description]
    return render_template("top_items.html", items=items, columns=columns)

# Route to delete Almond Nuts and related records
@app.route('/delete', methods=['GET', 'POST'])
def delete_product():
    if request.method == 'POST':
        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    # 1. Remove item from store inventory
                    cur.execute("DELETE FROM store_item WHERE iId = %s", (101,))
                    # 2. Remove vendor-item relationship
                    cur.execute("DELETE FROM vendor_item WHERE iId = %s", (101,))
                    # 3. Remove item from item table
                    cur.execute("DELETE FROM item WHERE iId = %s", (101,))
                    # 4. Remove vendor if no other items supplied
                    cur.execute("DELETE FROM vendor WHERE vId = %s AND NOT EXISTS (SELECT 1 FROM vendor_item WHERE vId = %s)", (201, 201))
                conn.commit()
            return "Almond Nuts and related records deleted."
        except Error as e:
            return f"Error: {str(e)}"
    return render_template('delete.html')

# Route to delete Almond Nuts and related records
@app.route('/delete', methods=['GET', 'POST'])
def delete_almond_nuts():
    if request.method == 'POST':
        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    # 1. Remove item from store inventory
                    cur.execute("DELETE FROM store_item WHERE iId = %s", (101,))
                    # 2. Remove vendor-item relationship
                    cur.execute("DELETE FROM vendor_item WHERE iId = %s", (101,))
                    # 3. Remove item from item table
                    cur.execute("DELETE FROM item WHERE iId = %s", (101,))
                    # 4. Remove vendor if no other items supplied
                    cur.execute("DELETE FROM vendor WHERE vId = %s AND NOT EXISTS (SELECT 1 FROM vendor_item WHERE vId = %s)", (201, 201))
                conn.commit()
            return "Almond Nuts and related records deleted."
        except Error as e:
            return f"Error: {str(e)}"
    return render_template('delete.html')

@app.route('/update', methods=['GET', 'POST'])
def update_price():
    if request.method == 'POST':
        new_price = request.form.get('new_price')
        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("UPDATE item SET Sprice = %s WHERE iId = %s", (new_price, 101))
                conn.commit()
            return f"Price updated to ${new_price}!"
        except Error as e:
            return f"Error: {str(e)}"
    return render_template("update_price.html")

# Route to show inventory for a given store
@app.route('/store_inventory/<int:store_id>')
def store_inventory(store_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT i.Iname, i.Sprice, s.Scount
                FROM store_item s
                JOIN item i ON s.iId = i.iId
                WHERE s.sId = %s
            """, (store_id,))
            products = cur.fetchall()
            columns = [desc[0] for desc in cur.description]
    return render_template("store_inventory.html", products=products, columns=columns, store_id=store_id)

@app.route('/')
def index():
    # Show all tables and their data from the 'test' database
    all_data = {}
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SHOW TABLES")
            tables = [row[0] for row in cur.fetchall()]
            for table in tables:
                cur.execute(f"SELECT * FROM `{table}`")
                columns = [desc[0] for desc in cur.description]
                rows = cur.fetchall()
                all_data[table] = {'columns': columns, 'rows': rows}
    return render_template("index.html", all_data=all_data)

# Route to add Almond Nuts and related records
@app.route('/add_product', methods=['POST'])
def add_product():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO vendor (vId, Vname, Street, City, StateAb, ZipCode) VALUES (201, 'Organic Farms', '123 Greenway Blvd', 'Dallas', 'TX', 75001)")
                cur.execute("INSERT INTO item (iId, Iname, Sprice, Category) VALUES ((101, 'Almond Nuts', 12.99, 'Nuts')")
                cur.execute("INSERT INTO vendor_item (vId, iId) VALUES, (201, 101)")
                cur.execute("INSERT INTO store_item (sId, iId, Scount) VALUES  (1, 101, 50)")
            conn.commit()
        return "Almond Nuts successfully added!"
    except Error as e:
        return f"Error: {e}"

@app.route('/add', methods=['GET', 'POST'])
def add_employee():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO employees (name, email) VALUES (%s, %s);",
                        (name, email)
                    )
                conn.commit()
            return redirect(url_for('index'))
        except Error as e:
            return render_template('add.html', error=str(e))
    return render_template('add.html')

@app.route('/add_almond_nuts', methods=['GET', 'POST'])
def add_almond_nuts():
    if request.method == 'POST':
        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("INSERT IGNORE INTO vendor (vId, Vname, Street, City, StateAb, ZipCode) VALUES (%s, %s, %s, %s, %s, %s)", (201, 'Organic Farms', '123 Greenway Blvd', 'Dallas', 'TX', 75001))
                    cur.execute("INSERT IGNORE INTO item (iId, Iname, Sprice, Category) VALUES (%s, %s, %s, %s)", (101, 'Almond Nuts', 12.99, 'Nuts'))
                    cur.execute("INSERT IGNORE INTO vendor_item (vId, iId) VALUES (%s, %s)", (201, 101))
                    cur.execute("INSERT IGNORE INTO store_item (sId, iId, Scount) VALUES (%s, %s, %s)", (1, 101, 50))
                conn.commit()
            return "✅ Almond Nuts successfully added (or already exists)!"
        except Error as e:
            return f"❌ Error: {str(e)}"
    return render_template('add_almond_nuts.html')

@app.route('/delete/<int:emp_id>')
def delete_employee(emp_id):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM employees WHERE id=%s;", (emp_id,))
            conn.commit()
    except Error as e:
        return f"Error deleting: {e}", 500
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
