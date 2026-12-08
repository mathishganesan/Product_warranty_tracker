
class ReportGenerator:

    def __init__(self, db_manager):
        self.db = db_manager

    def get_summary_metrics(self):
        total_row = self.db.fetch_one("SELECT COUNT(*) AS total FROM products")

        active_row = self.db.fetch_one(
            "SELECT COUNT(*) AS total FROM products WHERE warranty_expiry_date >= CURDATE()"
        )

        expired_row = self.db.fetch_one(
            "SELECT COUNT(*) AS total FROM products WHERE warranty_expiry_date < CURDATE()"
        )

        expiring_soon_row = self.db.fetch_one(
            """
            SELECT COUNT(*) AS total
            FROM products
            WHERE warranty_expiry_date >= CURDATE()
              AND warranty_expiry_date <= DATE_ADD(CURDATE(), INTERVAL 30 DAY)
            """
        )

        expense_row = self.db.fetch_one(
            "SELECT COALESCE(SUM(repair_cost), 0) AS total_cost FROM maintenance"
        )

        return {
            "total_products": total_row["total"],
            "active_warranties": active_row["total"],
            "expired_warranties": expired_row["total"],
            "expiring_soon_warranties": expiring_soon_row["total"],
            "total_maintenance_cost": float(expense_row["total_cost"]),
        }

    def get_product_wise_expenses(self):
        query = """
            SELECT
                p.product_id,
                p.product_name,
                p.brand,
                COUNT(m.maintenance_id) AS service_count,
                COALESCE(SUM(m.repair_cost), 0) AS total_repair_cost
            FROM products p
            LEFT JOIN maintenance m ON p.product_id = m.product_id
            GROUP BY p.product_id, p.product_name, p.brand
            ORDER BY total_repair_cost DESC, p.product_id ASC
        """
        return self.db.fetch_all(query)

    def get_expiring_soon_products(self, days=30):
        query = """
            SELECT
                p.product_id,
                p.product_name,
                p.brand,
                c.category_name,
                p.warranty_expiry_date,
                DATEDIFF(p.warranty_expiry_date, CURDATE()) AS remaining_days
            FROM products p
            INNER JOIN categories c ON p.category_id = c.category_id
            WHERE p.warranty_expiry_date >= CURDATE()
              AND p.warranty_expiry_date <= DATE_ADD(CURDATE(), INTERVAL %s DAY)
            ORDER BY p.warranty_expiry_date ASC
        """
        return self.db.fetch_all(query, (days,))