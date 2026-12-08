
from datetime import datetime
from mysql.connector import Error

from database import DatabaseManager
from product import ProductManager, get_warranty_status
from maintenance import MaintenanceManager
from reports import ReportGenerator


def print_header(title):
    print("\n" + "=" * 75)
    print(f"  {title}")
    print("=" * 75)


def get_non_empty_text(prompt):
    while True:
        text = input(prompt).strip()
        if text != "":
            return text
        print("Input cannot be empty. Please try again.")


def get_int(prompt, min_value=0, allow_empty=False):
    while True:
        raw = input(prompt).strip()
        if allow_empty and raw == "":
            return None

        try:
            number = int(raw)
        except ValueError:
            print("Invalid input. Please enter a whole number.")
            continue

        if number < min_value:
            print(f"Please enter a number that is at least {min_value}.")
            continue

        return number


def get_price(prompt, min_value=0.0, allow_empty=False):
    while True:
        raw = input(prompt).strip()
        if allow_empty and raw == "":
            return None

        try:
            amount = float(raw)
        except ValueError:
            print("Invalid amount. Please enter a number like 199.99.")
            continue

        if amount < min_value:
            print(f"Please enter an amount that is at least {min_value}.")
            continue

        return round(amount, 2)


def get_date(prompt, allow_empty=False):
    while True:
        raw = input(prompt).strip()
        if allow_empty and raw == "":
            return None

        try:
            parsed = datetime.strptime(raw, "%Y-%m-%d")
            return parsed.date()
        except ValueError:
            print("Invalid date. Please use YYYY-MM-DD format (example: 2026-05-15).")


def select_category(product_manager, current_category_id=None):
    categories = product_manager.get_all_categories()

    print("\nAvailable Categories:")
    valid_ids = []
    for cat in categories:
        valid_ids.append(cat["category_id"])
        if cat["category_id"] == current_category_id:
            print(f"  {cat['category_id']}. {cat['category_name']} (current)")
        else:
            print(f"  {cat['category_id']}. {cat['category_name']}")
    print("  0. Add New Category")

    while True:
        if current_category_id is not None:
            raw = input("Select Category ID (or press Enter to keep current): ").strip()
            if raw == "":
                return current_category_id
        else:
            raw = input("Select Category ID: ").strip()

        try:
            choice = int(raw)
        except ValueError:
            print("Please enter a valid number.")
            continue

        if choice == 0:
            new_name = get_non_empty_text("Enter new category name: ")
            return product_manager.add_category(new_name)

        if choice in valid_ids:
            return choice

        print("Category ID not found. Please pick an ID from the list.")


def display_products_table(products):
    if len(products) == 0:
        print("\nNo products found.")
        return

    print(
        f"\n{'ID':<4} {'Product Name':<20} {'Brand':<12} {'Category':<16} "
        f"{'Purchased':<11} {'Price':>10} {'Expires':<11} {'Status (Days)'}"
    )
    print("-" * 108)

    for item in products:
        status, days = get_warranty_status(item["warranty_expiry_date"])
        if days >= 0:
            status_text = f"{status} ({days}d left)"
        else:
            status_text = f"{status} ({abs(days)}d ago)"

        print(
            f"{item['product_id']:<4} "
            f"{item['product_name'][:19]:<20} "
            f"{item['brand'][:11]:<12} "
            f"{item['category_name'][:15]:<16} "
            f"{str(item['purchase_date']):<11} "
            f"{float(item['purchase_price']):>10.2f} "
            f"{str(item['warranty_expiry_date']):<11} "
            f"{status_text}"
        )


def handle_add_product(product_manager):
    print_header("Add New Product")
    name = get_non_empty_text("Product Name: ")
    brand = get_non_empty_text("Brand: ")
    category_id = select_category(product_manager)
    purchase_date = get_date("Purchase Date (YYYY-MM-DD): ")
    purchase_price = get_price("Purchase Price: ")
    warranty_months = get_int("Warranty Duration (in months): ", min_value=0)

    new_id = product_manager.add_product(
        name, brand, category_id, purchase_date, purchase_price, warranty_months
    )
    created = product_manager.get_product_by_id(new_id)

    print(f"\nProduct added successfully! Assigned ID: {new_id}")
    print(f"Calculated Warranty Expiry Date: {created['warranty_expiry_date']}")


def handle_view_all_products(product_manager):
    print_header("All Registered Products")
    products = product_manager.get_all_products()
    display_products_table(products)


def handle_search_product(product_manager):
    print_header("Search Product")
    print("1. Search by Product ID")
    print("2. Search by Product Name")
    choice = input("Choose search method (1-2): ").strip()

    if choice == "1":
        product_id = get_int("Enter Product ID: ", min_value=1)
        product = product_manager.get_product_by_id(product_id)
        if product is None:
            display_products_table([])
        else:
            display_products_table([product])
    elif choice == "2":
        keyword = get_non_empty_text("Enter Product Name (or part of name): ")
        results = product_manager.search_products_by_name(keyword)
        display_products_table(results)
    else:
        print("Invalid search option.")


def handle_update_product(product_manager):
    print_header("Update Product")
    product_id = get_int("Enter Product ID to update: ", min_value=1)
    existing = product_manager.get_product_by_id(product_id)

    if existing is None:
        print(f"No product found with ID {product_id}.")
        return

    print("\nPress Enter to keep the current value shown in [brackets].")

    new_name = input(f"Product Name [{existing['product_name']}]: ").strip()
    if new_name == "":
        new_name = existing["product_name"]

    new_brand = input(f"Brand [{existing['brand']}]: ").strip()
    if new_brand == "":
        new_brand = existing["brand"]

    new_category_id = select_category(product_manager, current_category_id=existing["category_id"])

    new_purchase_date = get_date(
        f"Purchase Date [{existing['purchase_date']}] (YYYY-MM-DD): ",
        allow_empty=True,
    )
    if new_purchase_date is None:
        new_purchase_date = existing["purchase_date"]

    new_price = get_price(
        f"Purchase Price [{existing['purchase_price']}]: ",
        allow_empty=True,
    )
    if new_price is None:
        new_price = float(existing["purchase_price"])

    new_warranty = get_int(
        f"Warranty Months [{existing['warranty_months']}]: ",
        min_value=0,
        allow_empty=True,
    )
    if new_warranty is None:
        new_warranty = existing["warranty_months"]

    product_manager.update_product(
        product_id,
        new_name,
        new_brand,
        new_category_id,
        new_purchase_date,
        new_price,
        new_warranty,
    )

    updated = product_manager.get_product_by_id(product_id)
    print("\nProduct updated successfully!")
    print(f"Updated Warranty Expiry Date: {updated['warranty_expiry_date']}")


def handle_delete_product(product_manager):
    print_header("Delete Product")
    product_id = get_int("Enter Product ID to delete: ", min_value=1)
    existing = product_manager.get_product_by_id(product_id)

    if existing is None:
        print(f"No product found with ID {product_id}.")
        return

    maint_count = product_manager.count_maintenance_records(product_id)
    print(f"\nSelected Product: {existing['product_name']} ({existing['brand']})")
    if maint_count > 0:
        print(f"Warning: {maint_count} maintenance record(s) for this product will also be deleted.")

    confirm = input("Are you sure you want to delete this product? (yes/no): ").strip().lower()
    if confirm == "yes" or confirm == "y":
        deleted, deleted_maint = product_manager.delete_product(product_id)
        if deleted:
            print(f"Product ID {product_id} deleted (removed {deleted_maint} maintenance record(s)).")
        else:
            print("Product could not be deleted.")
    else:
        print("Deletion cancelled.")


def handle_warranty_status(product_manager):
    print_header("Warranty Status Overview")
    print("1. All Products")
    print("2. Active Warranties (more than 30 days left)")
    print("3. Expiring Soon (within 30 days)")
    print("4. Expired Warranties")
    choice = input("Select filter (1-4): ").strip()

    if choice == "1":
        selected_filter = "All"
    elif choice == "2":
        selected_filter = "Active"
    elif choice == "3":
        selected_filter = "Expiring Soon"
    elif choice == "4":
        selected_filter = "Expired"
    else:
        print("Invalid filter option.")
        return

    products = product_manager.get_all_products()
    matching_rows = []

    for item in products:
        status, days = get_warranty_status(item["warranty_expiry_date"])
        if selected_filter == "All" or status == selected_filter:
            matching_rows.append({"product": item, "status": status, "days": days})

    if len(matching_rows) == 0:
        print(f"\nNo products matched the '{selected_filter}' warranty filter.")
        return

    print(f"\n{'ID':<4} {'Product Name':<22} {'Brand':<14} {'Expiry Date':<12} {'Status':<15} {'Remaining Days'}")
    print("-" * 85)

    for entry in matching_rows:
        item = entry["product"]
        status = entry["status"]
        days = entry["days"]

        if days >= 0:
            days_text = f"{days} day(s)"
        else:
            days_text = f"Expired {abs(days)} day(s) ago"

        print(
            f"{item['product_id']:<4} "
            f"{item['product_name'][:21]:<22} "
            f"{item['brand'][:13]:<14} "
            f"{str(item['warranty_expiry_date']):<12} "
            f"{status:<15} "
            f"{days_text}"
        )


def handle_maintenance_management(product_manager, maintenance_manager):
    while True:
        print_header("Maintenance Management")
        print("1. Add Maintenance Record")
        print("2. View Maintenance History for a Product")
        print("3. Return to Main Menu")
        choice = input("Enter choice (1-3): ").strip()

        if choice == "1":
            product_id = get_int("Enter Product ID: ", min_value=1)
            product = product_manager.get_product_by_id(product_id)
            if product is None:
                print(f"No product found with ID {product_id}.")
                continue

            print(f"Adding maintenance for: {product['product_name']} ({product['brand']})")
            service_date = get_date("Service Date (YYYY-MM-DD): ")
            description = get_non_empty_text("Repair Description: ")
            cost = get_price("Repair Cost: ")
            next_date = get_date(
                "Next Maintenance Date (YYYY-MM-DD, or press Enter if none): ",
                allow_empty=True,
            )

            record_id = maintenance_manager.add_maintenance_record(
                product_id, service_date, description, cost, next_date
            )
            print(f"\nMaintenance record added successfully! Record ID: {record_id}")

        elif choice == "2":
            product_id = get_int("Enter Product ID: ", min_value=1)
            product = product_manager.get_product_by_id(product_id)
            if product is None:
                print(f"No product found with ID {product_id}.")
                continue

            history = maintenance_manager.get_maintenance_history(product_id)
            print(f"\nMaintenance History for {product['product_name']} ({product['brand']}):")

            if len(history) == 0:
                print("No maintenance records found for this product.")
                continue

            print(
                f"\n{'Rec ID':<7} {'Service Date':<13} {'Cost':>10} "
                f"{'Next Service':<13} {'Description'}"
            )
            print("-" * 80)

            for rec in history:
                if rec["next_maintenance_date"] is None:
                    next_service = "N/A"
                else:
                    next_service = str(rec["next_maintenance_date"])

                print(
                    f"{rec['maintenance_id']:<7} "
                    f"{str(rec['service_date']):<13} "
                    f"{float(rec['repair_cost']):>10.2f} "
                    f"{next_service:<13} "
                    f"{rec['repair_description']}"
                )

        elif choice == "3":
            break
        else:
            print("Invalid option. Please choose 1, 2, or 3.")


def handle_maintenance_schedule(maintenance_manager):
    print_header("Maintenance Schedule")

    overdue = maintenance_manager.get_overdue_maintenance()
    print("\n--- Overdue Maintenance ---")
    if len(overdue) == 0:
        print("No overdue maintenance tasks.")
    else:
        print(f"{'ID':<4} {'Product':<22} {'Due Date':<12} {'Overdue By':<14} {'Last Service Note'}")
        print("-" * 80)
        for rec in overdue:
            print(
                f"{rec['product_id']:<4} "
                f"{rec['product_name'][:21]:<22} "
                f"{str(rec['next_maintenance_date']):<12} "
                f"{rec['days_overdue']} day(s)    "
                f"{rec['repair_description']}"
            )

    upcoming = maintenance_manager.get_upcoming_maintenance()
    print("\n--- Upcoming Maintenance ---")
    if len(upcoming) == 0:
        print("No upcoming maintenance scheduled.")
    else:
        print(f"{'ID':<4} {'Product':<22} {'Due Date':<12} {'Due In':<14} {'Last Service Note'}")
        print("-" * 80)
        for rec in upcoming:
            if rec["days_until_due"] == 0:
                due_text = "Today"
            else:
                due_text = f"{rec['days_until_due']} day(s)"

            print(
                f"{rec['product_id']:<4} "
                f"{rec['product_name'][:21]:<22} "
                f"{str(rec['next_maintenance_date']):<12} "
                f"{due_text:<14} "
                f"{rec['repair_description']}"
            )


def handle_reports(report_generator):
    print_header("System Reports")
    summary = report_generator.get_summary_metrics()

    print("\n--- Summary Metrics ---")
    print(f"Total Registered Products       : {summary['total_products']}")
    print(f"Active Warranties (incl. soon)  : {summary['active_warranties']}")
    print(f"Warranties Expiring Within 30d  : {summary['expiring_soon_warranties']}")
    print(f"Expired Warranties              : {summary['expired_warranties']}")
    print(f"Total Maintenance Expenses      : {summary['total_maintenance_cost']:.2f}")

    print("\n--- Product-Wise Repair Expenses ---")
    expenses = report_generator.get_product_wise_expenses()
    if len(expenses) == 0:
        print("No products available.")
    else:
        print(f"{'ID':<4} {'Product Name':<24} {'Brand':<14} {'Services':>8} {'Total Repair Cost':>18}")
        print("-" * 74)
        for row in expenses:
            print(
                f"{row['product_id']:<4} "
                f"{row['product_name'][:23]:<24} "
                f"{row['brand'][:13]:<14} "
                f"{row['service_count']:>8} "
                f"{float(row['total_repair_cost']):>18.2f}"
            )

    print("\n--- Products With Warranties Expiring Soon (Next 30 Days) ---")
    expiring = report_generator.get_expiring_soon_products(days=30)
    if len(expiring) == 0:
        print("No warranties expiring within the next 30 days.")
    else:
        print(f"{'ID':<4} {'Product Name':<22} {'Brand':<14} {'Category':<16} {'Expiry Date':<12} {'Days Left'}")
        print("-" * 80)
        for row in expiring:
            print(
                f"{row['product_id']:<4} "
                f"{row['product_name'][:21]:<22} "
                f"{row['brand'][:13]:<14} "
                f"{row['category_name'][:15]:<16} "
                f"{str(row['warranty_expiry_date']):<12} "
                f"{row['remaining_days']}"
            )


def main():
    db_manager = DatabaseManager()
    if not db_manager.test_connection():
        print("\nUnable to connect to MySQL. Check DB_CONFIG in database.py and ensure MySQL is running.")
        return

    product_manager = ProductManager(db_manager)
    maintenance_manager = MaintenanceManager(db_manager)
    report_generator = ReportGenerator(db_manager)

    while True:
        print_header("Product Warranty & Maintenance Tracker")
        print("1.  Add Product")
        print("2.  View All Products")
        print("3.  Search Product")
        print("4.  Update Product")
        print("5.  Delete Product")
        print("6.  Check Warranty Status")
        print("7.  Maintenance Management")
        print("8.  Maintenance Schedule")
        print("9.  Reports")
        print("10. Exit")

        choice = input("\nEnter your choice (1-10): ").strip()

        try:
            if choice == "1":
                handle_add_product(product_manager)
            elif choice == "2":
                handle_view_all_products(product_manager)
            elif choice == "3":
                handle_search_product(product_manager)
            elif choice == "4":
                handle_update_product(product_manager)
            elif choice == "5":
                handle_delete_product(product_manager)
            elif choice == "6":
                handle_warranty_status(product_manager)
            elif choice == "7":
                handle_maintenance_management(product_manager, maintenance_manager)
            elif choice == "8":
                handle_maintenance_schedule(maintenance_manager)
            elif choice == "9":
                handle_reports(report_generator)
            elif choice == "10":
                print("\nThank you for using Product Warranty & Maintenance Tracker. Goodbye!")
                break
            else:
                print("\nInvalid choice. Please enter a number from 1 to 10.")
        except Error as db_err:
            print(f"\nDatabase error occurred: {db_err}")
        except KeyboardInterrupt:
            print("\n\nApplication interrupted. Exiting safely.")
            break


if __name__ == "__main__":
    main()