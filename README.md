Online Order System
A comprehensive Python-based online ordering system with MySQL database integration for managing menus, processing orders, tracking order history, and managing payment status.
📋 Table of Contents

Features
Prerequisites
Installation
Database Setup
Usage
Features Guide
Database Schema
Troubleshooting
Contributing

✨ Features
Core Functionality

✅ Menu Management - Add, update, delete, and manage menu items
✅ Place Orders - Shopping cart functionality with customer details
✅ Order Tracking - Complete order history and status tracking
✅ Payment Management - Track and update payment status
✅ Order Status Updates - Real-time order status management

Advanced Features

🛒 Shopping cart with multiple items
📱 Customer information management
🔔 Automatic order number generation
💳 Payment status tracking (Pending, Paid, Failed, Refunded)
📦 Order status workflow (Placed → Processing → Out for Delivery → Delivered)
🔍 Order search by order number
📊 Order history filtering
🍽️ Category-based menu organization

🔧 Prerequisites
Before running the application, ensure you have:

Python 3.7+ installed
XAMPP (for MySQL database)
mysql-connector-python library


 Features Guide
1. Menu Management
Add New Item
Add items to your menu with complete details:

Item Name - Name of the dish/product
Category - Category (e.g., Appetizer, Main Course, Beverage, Dessert)
Price - Item price (₹)
Description - Item details (optional)

View All Items

Complete menu organized by category
Shows ID, name, category, price, and availability
Easy-to-read category sections

Update Item
Modify existing menu items:

Change item name
Update category
Adjust price
Edit description

Delete Item
Remove items from menu with confirmation.
Toggle Availability

Mark items as Available/Unavailable
Unavailable items won't appear when placing orders
Useful for temporarily out-of-stock items