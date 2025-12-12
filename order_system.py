import mysql.connector
from mysql.connector import Error
from datetime import datetime
import random

class OnlineOrderSystem:
    def __init__(self):
        self.conn = None
        self.cursor = None
        self.current_cart = []
        
    def connect_db(self):
        """Connect to MySQL database"""
        try:
            self.conn = mysql.connector.connect(
                host='localhost',
                user='root',
                password='',
                database='order_system_db'
            )
            if self.conn.is_connected():
                self.cursor = self.conn.cursor(dictionary=True)
                print("✓ Connected to MySQL database successfully!")
                return True
        except Error as e:
            if e.errno == 1049:
                self.create_database()
            else:
                print(f"✗ Error connecting to database: {e}")
                return False
    
    def create_database(self):
        """Create database and tables"""
        try:
            conn = mysql.connector.connect(
                host='localhost',
                user='root',
                password=''
            )
            cursor = conn.cursor()
            
            # Create database
            cursor.execute("CREATE DATABASE IF NOT EXISTS order_system_db")
            print("✓ Database created successfully!")
            
            conn.database = 'order_system_db'
            
            # Create menu_items table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS menu_items (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    item_name VARCHAR(100) NOT NULL,
                    category VARCHAR(50) NOT NULL,
                    price DECIMAL(10, 2) NOT NULL,
                    description TEXT,
                    availability BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create orders table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    order_number VARCHAR(20) UNIQUE NOT NULL,
                    customer_name VARCHAR(100) NOT NULL,
                    customer_phone VARCHAR(15) NOT NULL,
                    customer_address TEXT,
                    total_amount DECIMAL(10, 2) NOT NULL,
                    payment_status VARCHAR(20) DEFAULT 'Pending',
                    order_status VARCHAR(20) DEFAULT 'Placed',
                    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create order_items table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS order_items (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    order_id INT NOT NULL,
                    item_id INT NOT NULL,
                    item_name VARCHAR(100) NOT NULL,
                    quantity INT NOT NULL,
                    price DECIMAL(10, 2) NOT NULL,
                    subtotal DECIMAL(10, 2) NOT NULL,
                    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
                    FOREIGN KEY (item_id) REFERENCES menu_items(id)
                )
            """)
            
            print("✓ Tables created successfully!")
            
            conn.commit()
            cursor.close()
            conn.close()
            
            self.connect_db()
            
        except Error as e:
            print(f"✗ Error creating database: {e}")
    
    def manage_menu(self):
        """Menu management options"""
        print("\n=== MENU MANAGEMENT ===")
        print("1. Add New Item")
        print("2. View All Items")
        print("3. Update Item")
        print("4. Delete Item")
        print("5. Toggle Availability")
        
        choice = input("\nEnter choice (1-5): ").strip()
        
        if choice == '1':
            self.add_menu_item()
        elif choice == '2':
            self.view_menu()
        elif choice == '3':
            self.update_menu_item()
        elif choice == '4':
            self.delete_menu_item()
        elif choice == '5':
            self.toggle_availability()
        else:
            print("✗ Invalid choice!")
    
    def add_menu_item(self):
        """Add new item to menu"""
        print("\n=== ADD MENU ITEM ===")
        try:
            name = input("Enter item name: ").strip()
            category = input("Enter category (e.g., Appetizer, Main Course, Beverage, Dessert): ").strip()
            price = float(input("Enter price: "))
            description = input("Enter description (optional): ").strip() or None
            
            if price < 0:
                print("✗ Price cannot be negative!")
                return
            
            query = """
                INSERT INTO menu_items (item_name, category, price, description)
                VALUES (%s, %s, %s, %s)
            """
            self.cursor.execute(query, (name, category, price, description))
            self.conn.commit()
            
            print(f"\n✓ Menu item added successfully! Item ID: {self.cursor.lastrowid}")
            
        except ValueError:
            print("✗ Invalid input!")
        except Error as e:
            print(f"✗ Error adding menu item: {e}")
    
    def view_menu(self, available_only=False):
        """View menu items"""
        try:
            if available_only:
                self.cursor.execute("SELECT * FROM menu_items WHERE availability = TRUE ORDER BY category, item_name")
            else:
                self.cursor.execute("SELECT * FROM menu_items ORDER BY category, item_name")
            
            items = self.cursor.fetchall()
            
            if items:
                print("\n" + "="*100)
                print("MENU")
                print("="*100)
                print(f"{'ID':<5} {'Item Name':<30} {'Category':<15} {'Price':<10} {'Status':<12}")
                print("-"*100)
                
                current_category = None
                for item in items:
                    if current_category != item['category']:
                        current_category = item['category']
                        print(f"\n{current_category.upper()}")
                        print("-"*100)
                    
                    status = "Available" if item['availability'] else "Unavailable"
                    print(f"{item['id']:<5} {item['item_name']:<30} {item['category']:<15} "
                          f"₹{item['price']:<9.2f} {status:<12}")
                print("="*100)
            else:
                print("No menu items found!")
                
        except Error as e:
            print(f"✗ Error viewing menu: {e}")
    
    def update_menu_item(self):
        """Update menu item details"""
        print("\n=== UPDATE MENU ITEM ===")
        try:
            item_id = int(input("Enter item ID to update: "))
            
            self.cursor.execute("SELECT * FROM menu_items WHERE id = %s", (item_id,))
            item = self.cursor.fetchone()
            
            if not item:
                print("✗ Item not found!")
                return
            
            print(f"\nCurrent details:")
            print(f"Name: {item['item_name']}")
            print(f"Category: {item['category']}")
            print(f"Price: ₹{item['price']}")
            print(f"Description: {item['description']}")
            
            print("\nWhat to update?")
            print("1. Name")
            print("2. Category")
            print("3. Price")
            print("4. Description")
            
            choice = input("Enter choice (1-4): ").strip()
            
            if choice == '1':
                new_value = input("Enter new name: ").strip()
                self.cursor.execute("UPDATE menu_items SET item_name = %s WHERE id = %s", (new_value, item_id))
            elif choice == '2':
                new_value = input("Enter new category: ").strip()
                self.cursor.execute("UPDATE menu_items SET category = %s WHERE id = %s", (new_value, item_id))
            elif choice == '3':
                new_value = float(input("Enter new price: "))
                if new_value < 0:
                    print("✗ Price cannot be negative!")
                    return
                self.cursor.execute("UPDATE menu_items SET price = %s WHERE id = %s", (new_value, item_id))
            elif choice == '4':
                new_value = input("Enter new description: ").strip()
                self.cursor.execute("UPDATE menu_items SET description = %s WHERE id = %s", (new_value, item_id))
            else:
                print("✗ Invalid choice!")
                return
            
            self.conn.commit()
            print("✓ Menu item updated successfully!")
            
        except ValueError:
            print("✗ Invalid input!")
        except Error as e:
            print(f"✗ Error updating item: {e}")
    
    def delete_menu_item(self):
        """Delete menu item"""
        print("\n=== DELETE MENU ITEM ===")
        try:
            item_id = int(input("Enter item ID to delete: "))
            
            self.cursor.execute("SELECT item_name FROM menu_items WHERE id = %s", (item_id,))
            item = self.cursor.fetchone()
            
            if not item:
                print("✗ Item not found!")
                return
            
            confirm = input(f"Delete '{item['item_name']}'? (yes/no): ").strip().lower()
            
            if confirm == 'yes':
                self.cursor.execute("DELETE FROM menu_items WHERE id = %s", (item_id,))
                self.conn.commit()
                print("✓ Menu item deleted successfully!")
            else:
                print("Deletion cancelled.")
                
        except ValueError:
            print("✗ Invalid input!")
        except Error as e:
            print(f"✗ Error deleting item: {e}")
    
    def toggle_availability(self):
        """Toggle item availability"""
        print("\n=== TOGGLE AVAILABILITY ===")
        try:
            item_id = int(input("Enter item ID: "))
            
            self.cursor.execute("SELECT item_name, availability FROM menu_items WHERE id = %s", (item_id,))
            item = self.cursor.fetchone()
            
            if not item:
                print("✗ Item not found!")
                return
            
            new_status = not item['availability']
            self.cursor.execute("UPDATE menu_items SET availability = %s WHERE id = %s", (new_status, item_id))
            self.conn.commit()
            
            status_text = "Available" if new_status else "Unavailable"
            print(f"✓ '{item['item_name']}' is now {status_text}")
            
        except ValueError:
            print("✗ Invalid input!")
        except Error as e:
            print(f"✗ Error toggling availability: {e}")
    
    def place_order(self):
        """Place a new order"""
        print("\n=== PLACE ORDER ===")
        
        # Show available menu
        self.cursor.execute("SELECT * FROM menu_items WHERE availability = TRUE ORDER BY category")
        items = self.cursor.fetchall()
        
        if not items:
            print("✗ No items available for order!")
            return
        
        self.view_menu(available_only=True)
        
        # Get customer details
        print("\n--- Customer Details ---")
        name = input("Enter customer name: ").strip()
        phone = input("Enter phone number: ").strip()
        address = input("Enter delivery address: ").strip()
        
        if not name or not phone:
            print("✗ Name and phone are required!")
            return
        
        # Build cart
        self.current_cart = []
        total = 0
        
        print("\n--- Add Items to Cart ---")
        print("(Enter 0 when done)")
        
        while True:
            try:
                item_id = int(input("\nEnter item ID to add: "))
                
                if item_id == 0:
                    break
                
                self.cursor.execute("SELECT * FROM menu_items WHERE id = %s AND availability = TRUE", (item_id,))
                item = self.cursor.fetchone()
                
                if not item:
                    print("✗ Item not found or unavailable!")
                    continue
                
                quantity = int(input(f"Enter quantity for {item['item_name']}: "))
                
                if quantity <= 0:
                    print("✗ Quantity must be positive!")
                    continue
                
                subtotal = item['price'] * quantity
                total += subtotal
                
                self.current_cart.append({
                    'item_id': item['id'],
                    'item_name': item['item_name'],
                    'price': item['price'],
                    'quantity': quantity,
                    'subtotal': subtotal
                })
                
                print(f"✓ Added {quantity} x {item['item_name']} = ₹{subtotal:.2f}")
                print(f"Current total: ₹{total:.2f}")
                
            except ValueError:
                print("✗ Invalid input!")
        
        if not self.current_cart:
            print("✗ Cart is empty! Order cancelled.")
            return
        
        # Display cart summary
        print("\n" + "="*80)
        print("ORDER SUMMARY")
        print("="*80)
        for item in self.current_cart:
            print(f"{item['quantity']}x {item['item_name']:<30} ₹{item['price']:.2f} = ₹{item['subtotal']:.2f}")
        print("-"*80)
        print(f"{'TOTAL:':<40} ₹{total:.2f}")
        print("="*80)
        
        confirm = input("\nConfirm order? (yes/no): ").strip().lower()
        
        if confirm != 'yes':
            print("Order cancelled.")
            self.current_cart = []
            return
        
        # Create order
        try:
            order_number = f"ORD{random.randint(10000, 99999)}"
            
            query = """
                INSERT INTO orders (order_number, customer_name, customer_phone, customer_address, total_amount)
                VALUES (%s, %s, %s, %s, %s)
            """
            self.cursor.execute(query, (order_number, name, phone, address, total))
            order_id = self.cursor.lastrowid
            
            # Add order items
            for item in self.current_cart:
                query = """
                    INSERT INTO order_items (order_id, item_id, item_name, quantity, price, subtotal)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """
                self.cursor.execute(query, (order_id, item['item_id'], item['item_name'], 
                                           item['quantity'], item['price'], item['subtotal']))
            
            self.conn.commit()
            
            print(f"\n✓ Order placed successfully!")
            print(f"Order Number: {order_number}")
            print(f"Total Amount: ₹{total:.2f}")
            print(f"Payment Status: Pending")
            print(f"Order Status: Placed")
            
            self.current_cart = []
            
        except Error as e:
            print(f"✗ Error placing order: {e}")
    
    def view_orders(self):
        """View order history"""
        print("\n=== ORDER HISTORY ===")
        print("1. View All Orders")
        print("2. View Pending Payments")
        print("3. View Order by Number")
        print("4. View Recent Orders")
        
        choice = input("\nEnter choice (1-4): ").strip()
        
        try:
            if choice == '1':
                self.cursor.execute("SELECT * FROM orders ORDER BY order_date DESC")
                orders = self.cursor.fetchall()
                self.display_orders(orders)
                
            elif choice == '2':
                self.cursor.execute("SELECT * FROM orders WHERE payment_status = 'Pending' ORDER BY order_date DESC")
                orders = self.cursor.fetchall()
                if orders:
                    print(f"\n⚠ Pending Payments: {len(orders)} order(s)")
                    self.display_orders(orders)
                else:
                    print("✓ No pending payments!")
                    
            elif choice == '3':
                order_num = input("Enter order number: ").strip()
                self.cursor.execute("SELECT * FROM orders WHERE order_number = %s", (order_num,))
                order = self.cursor.fetchone()
                
                if order:
                    self.display_order_details(order)
                else:
                    print("✗ Order not found!")
                    
            elif choice == '4':
                limit = int(input("How many recent orders to show? (default 10): ") or 10)
                self.cursor.execute("SELECT * FROM orders ORDER BY order_date DESC LIMIT %s", (limit,))
                orders = self.cursor.fetchall()
                self.display_orders(orders)
            else:
                print("✗ Invalid choice!")
                
        except ValueError:
            print("✗ Invalid input!")
        except Error as e:
            print(f"✗ Error viewing orders: {e}")
    
    def display_orders(self, orders):
        """Display orders in table format"""
        if not orders:
            print("No orders found!")
            return
        
        print("\n" + "="*120)
        print(f"{'Order #':<12} {'Customer':<20} {'Phone':<15} {'Amount':<12} {'Payment':<12} {'Status':<12} {'Date':<20}")
        print("="*120)
        
        for order in orders:
            print(f"{order['order_number']:<12} {order['customer_name']:<20} {order['customer_phone']:<15} "
                  f"₹{order['total_amount']:<11.2f} {order['payment_status']:<12} "
                  f"{order['order_status']:<12} {str(order['order_date']):<20}")
        print("="*120)
    
    def display_order_details(self, order):
        """Display detailed order information"""
        print("\n" + "="*80)
        print("ORDER DETAILS")
        print("="*80)
        print(f"Order Number: {order['order_number']}")
        print(f"Customer: {order['customer_name']}")
        print(f"Phone: {order['customer_phone']}")
        print(f"Address: {order['customer_address']}")
        print(f"Order Date: {order['order_date']}")
        print(f"Payment Status: {order['payment_status']}")
        print(f"Order Status: {order['order_status']}")
        print("-"*80)
        
        # Get order items
        self.cursor.execute("SELECT * FROM order_items WHERE order_id = %s", (order['id'],))
        items = self.cursor.fetchall()
        
        print("\nORDERED ITEMS:")
        for item in items:
            print(f"{item['quantity']}x {item['item_name']:<30} ₹{item['price']:.2f} = ₹{item['subtotal']:.2f}")
        
        print("-"*80)
        print(f"{'TOTAL:':<40} ₹{order['total_amount']:.2f}")
        print("="*80)
    
    def update_payment_status(self):
        """Update payment status for an order"""
        print("\n=== UPDATE PAYMENT STATUS ===")
        try:
            order_num = input("Enter order number: ").strip()
            
            self.cursor.execute("SELECT * FROM orders WHERE order_number = %s", (order_num,))
            order = self.cursor.fetchone()
            
            if not order:
                print("✗ Order not found!")
                return
            
            print(f"\nOrder: {order['order_number']}")
            print(f"Customer: {order['customer_name']}")
            print(f"Amount: ₹{order['total_amount']:.2f}")
            print(f"Current Payment Status: {order['payment_status']}")
            
            print("\nSelect new payment status:")
            print("1. Pending")
            print("2. Paid")
            print("3. Failed")
            print("4. Refunded")
            
            choice = input("Enter choice (1-4): ").strip()
            
            status_map = {
                '1': 'Pending',
                '2': 'Paid',
                '3': 'Failed',
                '4': 'Refunded'
            }
            
            if choice not in status_map:
                print("✗ Invalid choice!")
                return
            
            new_status = status_map[choice]
            self.cursor.execute("UPDATE orders SET payment_status = %s WHERE id = %s", (new_status, order['id']))
            self.conn.commit()
            
            print(f"✓ Payment status updated to '{new_status}'")
            
            # Auto-update order status if paid
            if new_status == 'Paid' and order['order_status'] == 'Placed':
                self.cursor.execute("UPDATE orders SET order_status = 'Processing' WHERE id = %s", (order['id'],))
                self.conn.commit()
                print("✓ Order status updated to 'Processing'")
            
        except Error as e:
            print(f"✗ Error updating payment status: {e}")
    
    def update_order_status(self):
        """Update order status"""
        print("\n=== UPDATE ORDER STATUS ===")
        try:
            order_num = input("Enter order number: ").strip()
            
            self.cursor.execute("SELECT * FROM orders WHERE order_number = %s", (order_num,))
            order = self.cursor.fetchone()
            
            if not order:
                print("✗ Order not found!")
                return
            
            print(f"\nOrder: {order['order_number']}")
            print(f"Customer: {order['customer_name']}")
            print(f"Current Status: {order['order_status']}")
            
            print("\nSelect new order status:")
            print("1. Placed")
            print("2. Processing")
            print("3. Out for Delivery")
            print("4. Delivered")
            print("5. Cancelled")
            
            choice = input("Enter choice (1-5): ").strip()
            
            status_map = {
                '1': 'Placed',
                '2': 'Processing',
                '3': 'Out for Delivery',
                '4': 'Delivered',
                '5': 'Cancelled'
            }
            
            if choice not in status_map:
                print("✗ Invalid choice!")
                return
            
            new_status = status_map[choice]
            self.cursor.execute("UPDATE orders SET order_status = %s WHERE id = %s", (new_status, order['id']))
            self.conn.commit()
            
            print(f"✓ Order status updated to '{new_status}'")
            
        except Error as e:
            print(f"✗ Error updating order status: {e}")
    
    def close_connection(self):
        """Close database connection"""
        if self.conn and self.conn.is_connected():
            self.cursor.close()
            self.conn.close()
            print("\n✓ Database connection closed.")

def main():
    system = OnlineOrderSystem()
    
    if not system.connect_db():
        return
    
    while True:
        print("\n" + "="*50)
        print("   ONLINE ORDER SYSTEM")
        print("="*50)
        print("1. Menu Management")
        print("2. Place Order")
        print("3. View Order History")
        print("4. Update Payment Status")
        print("5. Update Order Status")
        print("6. Exit")
        print("="*50)
        
        choice = input("Enter your choice (1-6): ").strip()
        
        if choice == '1':
            system.manage_menu()
        elif choice == '2':
            system.place_order()
        elif choice == '3':
            system.view_orders()
        elif choice == '4':
            system.update_payment_status()
        elif choice == '5':
            system.update_order_status()
        elif choice == '6':
            system.close_connection()
            print("\nThank you for using Online Order System!")
            break
        else:
            print("✗ Invalid choice! Please try again.")

if __name__ == "__main__":
    main()