
import calendar
from datetime import date, datetime
from mysql.connector import Error


def calculate_warranty_expiry(purchase_date, warranty_months):
    year = purchase_date.year
    month = purchase_date.month + warranty_months

    while month > 12:
        month = month - 12
        year = year + 1

    last_day_of_month = calendar.monthrange(year, month)[1]
    day = min(purchase_date.day, last_day_of_month)

    return date(year, month, day)


def get_warranty_status(warranty_expiry_date):

    if isinstance(warranty_expiry_date, datetime):
        warranty_expiry_date = warranty_expiry_date.date()

    today = date.today()
    remaining_days = (warranty_expiry_date - today).days

    if remaining_days < 0:
        return "Expired", remaining_days
    elif remaining_days <= 30:
        return "Expiring Soon", remaining_days
    else:
        return "Active", remaining_days


class ProductManager:

    def __init__(self, db_manager):
        self.db = db_manager

    def get_all_categories(self):
        query = "SELECT category_id, category_name FROM categories ORDER BY category_id ASC"
        return self.db.fetch_all(query)

    def add_category(self, category_name):
        check_query = "SELECT category_id FROM categories WHERE LOWER(category_name) = LOWER(%s)"
        existing = self.db.fetch_one(check_query, (category_name,))
        if existing is not None:
            return existing["category_id"]

        insert_query = "INSERT INTO categories (category_name) VALUES (%s)"
        return self.db.insert(insert_query, (category_name,))

    def add_product(
        self,
        product_name,
        brand,
        category_id,
        purchase_date,
        purchase_price,
        warranty_months,
    ):
        expiry_date = calculate_warranty_expiry(purchase_date, warranty_months)
        query = """
            INSERT INTO products (
                product_name,
                brand,
                category_id,
                purchase_date,
                purchase_price,
                warranty_months,
                warranty_expiry_date
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        values = (
            product_name,
            brand,
            category_id,
            purchase_date,
            purchase_price,
            warranty_months,
            expiry_date,
        )
        return self.db.insert(query, values)

    def get_all_products(self):
        query = """
            SELECT
                p.product_id,
                p.product_name,
                p.brand,
                p.category_id,
                c.category_name,
                p.purchase_date,
                p.purchase_price,
                p.warranty_months,
                p.warranty_expiry_date
            FROM products p
            INNER JOIN categories c ON p.category_id = c.category_id
            ORDER BY p.product_id ASC
        """
        return self.db.fetch_all(query)

    def get_product_by_id(self, product_id):
        query = """
            SELECT
                p.product_id,
                p.product_name,
                p.brand,
                p.category_id,
                c.category_name,
                p.purchase_date,
                p.purchase_price,
                p.warranty_months,
                p.warranty_expiry_date
            FROM products p
            INNER JOIN categories c ON p.category_id = c.category_id
            WHERE p.product_id = %s
        """
        return self.db.fetch_one(query, (product_id,))

    def search_products_by_name(self, keyword):
        query = """
            SELECT
                p.product_id,
                p.product_name,
                p.brand,
                p.category_id,
                c.category_name,
                p.purchase_date,
                p.purchase_price,
                p.warranty_months,
                p.warranty_expiry_date
            FROM products p
            INNER JOIN categories c ON p.category_id = c.category_id
            WHERE p.product_name LIKE %s
            ORDER BY p.product_id ASC
        """
        search_pattern = f"%{keyword}%"
        return self.db.fetch_all(query, (search_pattern,))

    def update_product(
        self,
        product_id,
        product_name,
        brand,
        category_id,
        purchase_date,
        purchase_price,
        warranty_months,
    ):
        expiry_date = calculate_warranty_expiry(purchase_date, warranty_months)
        query = """
            UPDATE products
            SET
                product_name = %s,
                brand = %s,
                category_id = %s,
                purchase_date = %s,
                purchase_price = %s,
                warranty_months = %s,
                warranty_expiry_date = %s
            WHERE product_id = %s
        """
        values = (
            product_name,
            brand,
            category_id,
            purchase_date,
            purchase_price,
            warranty_months,
            expiry_date,
            product_id,
        )
        return self.db.execute(query, values)

    def count_maintenance_records(self, product_id):
        query = "SELECT COUNT(*) AS record_count FROM maintenance WHERE product_id = %s"
        row = self.db.fetch_one(query, (product_id,))
        if row is None:
            return 0
        return row["record_count"]

    def delete_product(self, product_id):
    
        connection = None
        cursor = None
        try:
            connection = self.db.get_connection()
            cursor = connection.cursor()

            cursor.execute("DELETE FROM maintenance WHERE product_id = %s", (product_id,))
            deleted_maintenance = cursor.rowcount

            cursor.execute("DELETE FROM products WHERE product_id = %s", (product_id,))
            deleted_products = cursor.rowcount

            connection.commit()
            return deleted_products > 0, deleted_maintenance
        except Error as err:
            if connection is not None and connection.is_connected():
                connection.rollback()
            raise err
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None and connection.is_connected():
                connection.close()