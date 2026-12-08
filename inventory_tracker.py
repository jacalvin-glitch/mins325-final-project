"""
Retail Inventory Tracker
MINS 325 - Business Programming | Final Project | Fall 2026

BUSINESS PROBLEM
----------------
A small retail store manager keeps stock counts in a spreadsheet. Because
nothing calculates automatically, the manager cannot quickly answer three
questions that drive daily decisions:

    1. How much money is tied up in inventory right now?
    2. Which products are about to run out and need a reorder?
    3. Which categories and products actually earn the store the most margin?

This program loads the store's inventory file, validates and cleans the data,
and produces reports that answer those questions along with concrete
reordering recommendations.

INTENDED USER
-------------
A store manager or inventory clerk at a single-location retail store.
"""

import csv
import json
import os
import re


# ---------------------------------------------------------------------------
# CONSTANTS
# ---------------------------------------------------------------------------

DATA_FILE = "inventory_data.csv"
REPORT_FILE = "inventory_summary.json"

# A valid SKU is three uppercase letters, a hyphen, then four digits.
# Example of a match: ELC-1001        Example of a reject: elc-9999
SKU_PATTERN = re.compile(r"^[A-Z]{3}-\d{4}$")

# Matches any character that is NOT a digit or a decimal point. Used to strip
# dollar signs, commas, and stray spaces out of price fields such as "$1,299.00".
MONEY_CLEANUP_PATTERN = re.compile(r"[^\d.]")

# Matches one or more whitespace characters in a row, so that a product name
# like "  bluetooth   speaker " can be collapsed to "bluetooth speaker".
EXTRA_SPACE_PATTERN = re.compile(r"\s+")


# ---------------------------------------------------------------------------
# REGULAR EXPRESSION HELPER FUNCTIONS (data validation and cleaning)
# ---------------------------------------------------------------------------

def is_valid_sku(sku):
    """Return True only if the SKU matches the store's required format."""
    return bool(SKU_PATTERN.match(sku.strip()))


def clean_money(raw_value):
    """
    Turn a messy price string into a float.

    "$18.50"   -> 18.5
    "$1,299.00" -> 1299.0
    " 22.00 "  -> 22.0
    """
    cleaned_text = MONEY_CLEANUP_PATTERN.sub("", str(raw_value))
    if cleaned_text == "":
        return 0.0
    return float(cleaned_text)


def clean_product_name(raw_name):
    """
    Collapse repeated spaces and trim the ends.

    If the name was typed entirely in lowercase it is also capitalized,
    because that signals sloppy data entry. Names that already have
    capital letters are left alone so that product names like
    "USB-C Charging Cable" are not damaged.
    """
    collapsed = EXTRA_SPACE_PATTERN.sub(" ", str(raw_name)).strip()
    if collapsed.islower():
        return collapsed.title()
    return collapsed


# ---------------------------------------------------------------------------
# CLASS 1: Product
# ---------------------------------------------------------------------------

class Product:
    """A single item the store sells."""

    def __init__(self, sku, name, category, quantity, unit_cost,
                 sale_price, reorder_point):
        """Constructor - stores the attributes that describe one product."""
        self.sku = sku
        self.name = name
        self.category = category
        self.quantity = quantity
        self.unit_cost = unit_cost
        self.sale_price = sale_price
        self.reorder_point = reorder_point

    # --- instance methods: calculations about this one product -------------

    def inventory_value(self):
        """What the store paid for the units currently on the shelf."""
        return self.quantity * self.unit_cost

    def retail_value(self):
        """What those same units would bring in if they all sold."""
        return self.quantity * self.sale_price

    def profit_per_unit(self):
        """Dollar profit earned on one unit."""
        return self.sale_price - self.unit_cost

    def profit_margin(self):
        """Profit as a percentage of the sale price."""
        if self.sale_price == 0:
            return 0.0
        return (self.profit_per_unit() / self.sale_price) * 100

    def needs_reorder(self):
        """True when stock has fallen to or below the reorder point."""
        return self.quantity <= self.reorder_point

    def suggested_order_quantity(self):
        """
        Recommend bringing stock back up to twice the reorder point, which
        gives the store a working buffer instead of reordering again next week.
        """
        if not self.needs_reorder():
            return 0
        target_level = self.reorder_point * 2
        return target_level - self.quantity

    def record_sale(self, units_sold):
        """Reduce stock when units sell. Returns True if the sale was valid."""
        if units_sold <= 0:
            return False
        if units_sold > self.quantity:
            return False
        self.quantity -= units_sold
        return True

    def receive_shipment(self, units_received):
        """Increase stock when a shipment arrives."""
        if units_received <= 0:
            return False
        self.quantity += units_received
        return True

    def __str__(self):
        """Readable one-line version of the product, used in reports."""
        return "{:<10} {:<26} {:<13} {:>5} units".format(
            self.sku, self.name, self.category, self.quantity
        )


# ---------------------------------------------------------------------------
# CLASS 2: Inventory
# ---------------------------------------------------------------------------

class Inventory:
    """
    The whole store's stock. Holds many Product objects in a dictionary
    so that any product can be looked up instantly by its SKU.
    """

    def __init__(self, store_name):
        """Constructor - starts with an empty catalog."""
        self.store_name = store_name
        self.products = {}          # dictionary collection: SKU -> Product
        self.rejected_rows = []     # list collection: rows that failed validation

    # --- file processing: reading --------------------------------------------

    def load_from_csv(self, file_path):
        """
        Read the inventory CSV, validate each row, and build Product objects.
        Rows with a bad SKU are skipped and recorded instead of crashing.
        """
        if not os.path.exists(file_path):
            print("ERROR: could not find the file '{}'".format(file_path))
            return 0

        loaded_count = 0

        with open(file_path, "r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)

            for row in reader:
                raw_sku = row["sku"].strip()

                # REGEX VALIDATION: reject anything not in SKU format
                if not is_valid_sku(raw_sku):
                    self.rejected_rows.append(
                        (raw_sku, "SKU does not match the AAA-9999 format")
                    )
                    continue

                # REGEX CLEANING: fix the name and the two price fields
                product = Product(
                    sku=raw_sku,
                    name=clean_product_name(row["name"]),
                    category=row["category"].strip(),
                    quantity=int(row["quantity"]),
                    unit_cost=clean_money(row["unit_cost"]),
                    sale_price=clean_money(row["sale_price"]),
                    reorder_point=int(row["reorder_point"]),
                )

                self.products[product.sku] = product
                loaded_count += 1

        return loaded_count

    # --- file processing: writing -------------------------------------------

    def save_to_csv(self, file_path):
        """Write the current inventory back out to a CSV file."""
        column_names = ["sku", "name", "category", "quantity",
                        "unit_cost", "sale_price", "reorder_point"]

        with open(file_path, "w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(column_names)

            for product in self.products.values():
                writer.writerow([
                    product.sku,
                    product.name,
                    product.category,
                    product.quantity,
                    round(product.unit_cost, 2),
                    round(product.sale_price, 2),
                    product.reorder_point,
                ])

        print("Saved {} products to {}".format(len(self.products), file_path))

    def export_summary_json(self, file_path):
        """Write the key business numbers to a JSON file for other systems."""
        summary = {
            "store_name": self.store_name,
            "product_count": len(self.products),
            "total_inventory_value": round(self.total_inventory_value(), 2),
            "total_retail_value": round(self.total_retail_value(), 2),
            "potential_profit": round(self.potential_profit(), 2),
            "products_needing_reorder": len(self.low_stock_products()),
            "value_by_category": {
                category: round(value, 2)
                for category, value in self.value_by_category().items()
            },
        }

        with open(file_path, "w", encoding="utf-8") as json_file:
            json.dump(summary, json_file, indent=4)

        print("Exported summary to {}".format(file_path))

    # --- calculations across the whole inventory ---------------------------

    def total_inventory_value(self):
        """Total cost of everything currently on the shelf."""
        running_total = 0.0
        for product in self.products.values():
            running_total += product.inventory_value()
        return running_total

    def total_retail_value(self):
        """Total revenue if every unit on hand sold at full price."""
        running_total = 0.0
        for product in self.products.values():
            running_total += product.retail_value()
        return running_total

    def potential_profit(self):
        """Profit locked up in current stock."""
        return self.total_retail_value() - self.total_inventory_value()

    def total_units(self):
        """Count of physical units in the store."""
        unit_count = 0
        for product in self.products.values():
            unit_count += product.quantity
        return unit_count

    def low_stock_products(self):
        """List of products at or below their reorder point."""
        low_stock = []
        for product in self.products.values():
            if product.needs_reorder():
                low_stock.append(product)
        return low_stock

    def value_by_category(self):
        """Dictionary of category -> total inventory cost in that category."""
        totals = {}
        for product in self.products.values():
            if product.category in totals:
                totals[product.category] += product.inventory_value()
            else:
                totals[product.category] = product.inventory_value()
        return totals

    def top_margin_products(self, how_many=5):
        """The products with the highest profit margin percentage."""
        all_products = list(self.products.values())
        all_products.sort(key=lambda item: item.profit_margin(), reverse=True)
        return all_products[:how_many]

    def reorder_cost(self):
        """What it would cost to restock everything that is running low."""
        total_cost = 0.0
        for product in self.low_stock_products():
            total_cost += product.suggested_order_quantity() * product.unit_cost
        return total_cost

    def find_product(self, sku):
        """Look up one product by SKU. Returns None if it is not stocked."""
        return self.products.get(sku.strip().upper())

    def add_product(self, product):
        """Add a new product, refusing duplicates and invalid SKUs."""
        if not is_valid_sku(product.sku):
            print("Rejected: '{}' is not a valid SKU.".format(product.sku))
            return False
        if product.sku in self.products:
            print("Rejected: {} is already stocked.".format(product.sku))
            return False
        self.products[product.sku] = product
        print("Added {} - {}".format(product.sku, product.name))
        return True


# ---------------------------------------------------------------------------
# REPORT FUNCTIONS (the business output)
# ---------------------------------------------------------------------------

def print_header(title):
    """Print a consistent section header so reports are easy to read."""
    print("")
    print("=" * 68)
    print(title.upper())
    print("=" * 68)


def report_overview(inventory):
    """Report 1: the store's headline inventory numbers."""
    print_header("Inventory overview - {}".format(inventory.store_name))

    print("Products stocked:        {}".format(len(inventory.products)))
    print("Total units on hand:     {}".format(inventory.total_units()))
    print("Inventory value (cost):  ${:,.2f}".format(inventory.total_inventory_value()))
    print("Retail value (if sold):  ${:,.2f}".format(inventory.total_retail_value()))
    print("Potential profit:        ${:,.2f}".format(inventory.potential_profit()))

    if inventory.total_retail_value() > 0:
        overall_margin = (inventory.potential_profit()
                          / inventory.total_retail_value()) * 100
        print("Overall profit margin:   {:.1f}%".format(overall_margin))

    if inventory.rejected_rows:
        print("")
        print("Data quality check - {} row(s) rejected during import:".format(
            len(inventory.rejected_rows)))
        for bad_sku, reason in inventory.rejected_rows:
            print("   '{}' -> {}".format(bad_sku, reason))


def report_low_stock(inventory):
    """Report 2: what needs reordering, and what the order would cost."""
    print_header("Low stock reorder report")

    low_stock = inventory.low_stock_products()

    if not low_stock:
        print("No products are below their reorder point.")
        return

    low_stock.sort(key=lambda item: item.quantity)

    print("{:<10} {:<26} {:>6} {:>8} {:>8}".format(
        "SKU", "PRODUCT", "ON HAND", "TRIGGER", "ORDER"))
    print("-" * 68)

    for product in low_stock:
        print("{:<10} {:<26} {:>6} {:>8} {:>8}".format(
            product.sku,
            product.name[:26],
            product.quantity,
            product.reorder_point,
            product.suggested_order_quantity(),
        ))

    print("-" * 68)
    print("{} product(s) need restocking.".format(len(low_stock)))
    print("Estimated purchase cost: ${:,.2f}".format(inventory.reorder_cost()))


def report_by_category(inventory):
    """Report 3: where the store's money is concentrated."""
    print_header("Inventory value by category")

    category_totals = inventory.value_by_category()
    grand_total = inventory.total_inventory_value()

    sorted_categories = sorted(category_totals.items(),
                               key=lambda pair: pair[1],
                               reverse=True)

    print("{:<16} {:>14} {:>9}  {}".format("CATEGORY", "VALUE", "SHARE", "CHART"))
    print("-" * 68)

    for category, value in sorted_categories:
        if grand_total > 0:
            share = (value / grand_total) * 100
        else:
            share = 0
        bar = "#" * int(share / 2)
        print("{:<16} {:>14} {:>8.1f}%  {}".format(
            category, "${:,.2f}".format(value), share, bar))


def report_margins(inventory):
    """Report 4: the most profitable products to promote."""
    print_header("Top profit margin products")

    print("{:<10} {:<26} {:>8} {:>8} {:>8}".format(
        "SKU", "PRODUCT", "COST", "PRICE", "MARGIN"))
    print("-" * 68)

    for product in inventory.top_margin_products(5):
        print("{:<10} {:<26} {:>8} {:>8} {:>7.1f}%".format(
            product.sku,
            product.name[:26],
            "${:.2f}".format(product.unit_cost),
            "${:.2f}".format(product.sale_price),
            product.profit_margin(),
        ))


def report_recommendations(inventory):
    """Report 5: turn the numbers into decisions the manager can act on."""
    print_header("Business recommendations")

    low_stock = inventory.low_stock_products()
    category_totals = inventory.value_by_category()

    # Recommendation 1: urgency of restocking
    if low_stock:
        most_urgent = min(low_stock, key=lambda item: item.quantity)
        print("1. Place a restock order for {} product(s), costing about "
              "${:,.2f}.".format(len(low_stock), inventory.reorder_cost()))
        print("   Start with {} ({}) - only {} unit(s) left.".format(
            most_urgent.name, most_urgent.sku, most_urgent.quantity))
    else:
        print("1. Stock levels are healthy. No restock order is needed today.")

    # Recommendation 2: concentration risk
    if category_totals:
        biggest_category = max(category_totals, key=category_totals.get)
        biggest_share = (category_totals[biggest_category]
                         / inventory.total_inventory_value()) * 100
        print("2. {} holds the largest share of inventory value at {:.1f}%."
              .format(biggest_category, biggest_share))
        if biggest_share > 40:
            print("   That is a concentration risk - slow sales in one "
                  "category would tie up most of the store's cash.")
        else:
            print("   Inventory value is spread reasonably across categories.")

    # Recommendation 3: what to promote
    best_margin = inventory.top_margin_products(1)
    if best_margin:
        star = best_margin[0]
        print("3. Promote {} - the highest margin item at {:.1f}%.".format(
            star.name, star.profit_margin()))
        print("   It earns ${:.2f} profit per unit, the best return on "
              "shelf space.".format(star.profit_per_unit()))

    # Recommendation 4: overstock warning
    overstocked = []
    for product in inventory.products.values():
        if product.quantity > product.reorder_point * 3:
            overstocked.append(product)

    if overstocked:
        overstocked.sort(key=lambda item: item.inventory_value(), reverse=True)
        print("4. {} product(s) are stocked at more than 3x their reorder "
              "point.".format(len(overstocked)))
        print("   Consider a markdown to free up cash, starting with {}."
              .format(overstocked[0].name))
    else:
        print("4. No products appear significantly overstocked.")


def run_all_reports(inventory):
    """Print every report in order - the main demonstration."""
    report_overview(inventory)
    report_low_stock(inventory)
    report_by_category(inventory)
    report_margins(inventory)
    report_recommendations(inventory)


# ---------------------------------------------------------------------------
# INTERACTIVE MENU
# ---------------------------------------------------------------------------

def print_menu():
    """Show the list of actions the user can take."""
    print("")
    print("-" * 68)
    print("MENU")
    print("  1. Run all reports")
    print("  2. Look up a product by SKU")
    print("  3. Record a sale")
    print("  4. Receive a shipment")
    print("  5. Add a new product")
    print("  6. Save inventory to CSV")
    print("  7. Export summary to JSON")
    print("  8. Quit")
    print("-" * 68)


def handle_lookup(inventory):
    """Menu option 2: show everything known about one product."""
    sku = input("Enter a SKU (example ELC-1001): ")
    product = inventory.find_product(sku)

    if product is None:
        print("No product found with SKU '{}'.".format(sku.strip().upper()))
        return

    print("")
    print("SKU:              {}".format(product.sku))
    print("Name:             {}".format(product.name))
    print("Category:         {}".format(product.category))
    print("On hand:          {} units".format(product.quantity))
    print("Reorder point:    {} units".format(product.reorder_point))
    print("Unit cost:        ${:.2f}".format(product.unit_cost))
    print("Sale price:       ${:.2f}".format(product.sale_price))
    print("Profit per unit:  ${:.2f}".format(product.profit_per_unit()))
    print("Profit margin:    {:.1f}%".format(product.profit_margin()))
    print("Inventory value:  ${:,.2f}".format(product.inventory_value()))

    if product.needs_reorder():
        print("STATUS:           REORDER - suggest ordering {} units".format(
            product.suggested_order_quantity()))
    else:
        print("STATUS:           Stock level OK")


def handle_sale(inventory):
    """Menu option 3: sell units and reduce stock."""
    sku = input("Enter the SKU sold: ")
    product = inventory.find_product(sku)

    if product is None:
        print("No product found with that SKU.")
        return

    try:
        units = int(input("How many units sold? "))
    except ValueError:
        print("Please enter a whole number.")
        return

    if product.record_sale(units):
        revenue = units * product.sale_price
        print("Recorded. {} now has {} units on hand.".format(
            product.name, product.quantity))
        print("Sale revenue: ${:,.2f}".format(revenue))
        if product.needs_reorder():
            print("WARNING: {} has dropped to its reorder point.".format(
                product.name))
    else:
        print("Sale rejected - check the quantity (only {} on hand).".format(
            product.quantity))


def handle_shipment(inventory):
    """Menu option 4: receive units and increase stock."""
    sku = input("Enter the SKU received: ")
    product = inventory.find_product(sku)

    if product is None:
        print("No product found with that SKU.")
        return

    try:
        units = int(input("How many units received? "))
    except ValueError:
        print("Please enter a whole number.")
        return

    if product.receive_shipment(units):
        print("Received. {} now has {} units on hand.".format(
            product.name, product.quantity))
        print("Added ${:,.2f} of inventory value.".format(
            units * product.unit_cost))
    else:
        print("Shipment rejected - quantity must be greater than zero.")


def handle_add_product(inventory):
    """Menu option 5: create a new product, validating the SKU with regex."""
    sku = input("New SKU (format AAA-9999): ").strip().upper()

    if not is_valid_sku(sku):
        print("Rejected: '{}' does not match the required AAA-9999 "
              "format.".format(sku))
        return

    name = clean_product_name(input("Product name: "))
    category = input("Category: ").strip().title()

    try:
        quantity = int(input("Quantity on hand: "))
        unit_cost = clean_money(input("Unit cost (example $4.50): "))
        sale_price = clean_money(input("Sale price (example $9.99): "))
        reorder_point = int(input("Reorder point: "))
    except ValueError:
        print("Rejected: numbers could not be read. Product not added.")
        return

    new_product = Product(sku, name, category, quantity,
                          unit_cost, sale_price, reorder_point)
    inventory.add_product(new_product)


def main():
    """Program entry point: load the data, then loop on the menu."""
    print("=" * 68)
    print("RETAIL INVENTORY TRACKER")
    print("MINS 325 Final Project - Fall 2026")
    print("=" * 68)

    inventory = Inventory("Chico Campus Store")

    loaded = inventory.load_from_csv(DATA_FILE)
    print("")
    print("Loaded {} valid product(s) from {}".format(loaded, DATA_FILE))

    if inventory.rejected_rows:
        print("Rejected {} invalid row(s) - see the overview report for "
              "details.".format(len(inventory.rejected_rows)))

    if loaded == 0:
        print("No products loaded. Check that {} is in this folder."
              .format(DATA_FILE))
        return

    keep_running = True
    while keep_running:
        print_menu()
        choice = input("Choose an option (1-8): ").strip()

        if choice == "1":
            run_all_reports(inventory)
        elif choice == "2":
            handle_lookup(inventory)
        elif choice == "3":
            handle_sale(inventory)
        elif choice == "4":
            handle_shipment(inventory)
        elif choice == "5":
            handle_add_product(inventory)
        elif choice == "6":
            inventory.save_to_csv("inventory_updated.csv")
        elif choice == "7":
            inventory.export_summary_json(REPORT_FILE)
        elif choice == "8":
            print("Closing the inventory tracker. Goodbye.")
            keep_running = False
        else:
            print("'{}' is not a valid option. Please choose 1-8.".format(choice))


# Only run the menu when this file is executed directly.
if __name__ == "__main__":
    main()
