class MaintenanceManager:

    def __init__(self, db_manager):
        self.db = db_manager

    def add_maintenance_record(
        self,
        product_id,
        service_date,
        repair_description,
        repair_cost,
        next_maintenance_date=None,
    ):
        query = """
            INSERT INTO maintenance (
                product_id,
                service_date,
                repair_description,
                repair_cost,
                next_maintenance_date
            )
            VALUES (%s, %s, %s, %s, %s)
        """
        values = (
            product_id,
            service_date,
            repair_description,
            repair_cost,
            next_maintenance_date,
        )
        return self.db.insert(query, values)

    def get_maintenance_history(self, product_id):
        query = """
            SELECT
                m.maintenance_id,
                m.product_id,
                p.product_name,
                p.brand,
                m.service_date,
                m.repair_description,
                m.repair_cost,
                m.next_maintenance_date
            FROM maintenance m
            INNER JOIN products p ON m.product_id = p.product_id
            WHERE m.product_id = %s
            ORDER BY m.service_date DESC, m.maintenance_id DESC
        """
        return self.db.fetch_all(query, (product_id,))

    def get_upcoming_maintenance(self):
        query = """
            SELECT
                m.maintenance_id,
                m.product_id,
                p.product_name,
                p.brand,
                m.service_date,
                m.repair_description,
                m.next_maintenance_date,
                DATEDIFF(m.next_maintenance_date, CURDATE()) AS days_until_due
            FROM maintenance m
            INNER JOIN products p ON m.product_id = p.product_id
            WHERE m.next_maintenance_date IS NOT NULL
              AND m.next_maintenance_date >= CURDATE()
            ORDER BY m.next_maintenance_date ASC
        """
        return self.db.fetch_all(query)

    def get_overdue_maintenance(self):
        query = """
            SELECT
                m.maintenance_id,
                m.product_id,
                p.product_name,
                p.brand,
                m.service_date,
                m.repair_description,
                m.next_maintenance_date,
                DATEDIFF(CURDATE(), m.next_maintenance_date) AS days_overdue
            FROM maintenance m
            INNER JOIN products p ON m.product_id = p.product_id
            WHERE m.next_maintenance_date IS NOT NULL
              AND m.next_maintenance_date < CURDATE()
            ORDER BY m.next_maintenance_date ASC
        """
        return self.db.fetch_all(query)