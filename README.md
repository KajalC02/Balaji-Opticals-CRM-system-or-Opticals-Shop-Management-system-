# Shree Balaji Opticals CRM — Customer Portal Update

## What's New (2026 Update)

### Customer Portal Features
- **Customer Registration & Login** — Customers can create their own account
- **Product Shop** — Browse Frames, Glasses, Goggles, Contact Lenses, Lens Solutions
- **Shopping Cart** — Add products, adjust quantities, view totals
- **Online Payment** — Cash on Pickup, UPI (balajiopticals@upi), Debit/Credit Card
- **Order Tracking** — Customers can track their order status in real time
- **Prescription Entry** — Customers can save their eye prescriptions
- **Notifications** — Customers are notified when admin updates their order
- **Customer Dashboard** — Order history, notifications, prescriptions at a glance
- **Profile Management** — Update name, address, mobile number

### Admin Enhancements
- **Customer Orders panel** at `/Dashboard/Customer-Orders/`
- Update order status (Pending → Confirmed → Processing → Ready → Delivered)
- Customer is **auto-notified** on every status change
- New product types: Contact Lenses, Lens Solutions

## Setup Instructions

### 1. Install Requirements
```
pip install -r requirements.txt
```

### 2. Apply Migrations
```
python manage.py migrate
```

### 3. Load 2026 Sample Data & Create Accounts
```
python setup_db.py
```

### 4. Run the Server
```
python manage.py runserver
```

---

## Login Credentials

| Role     | URL                              | Username             | Password      |
|----------|----------------------------------|----------------------|---------------|
| Admin    | `/login`                         | `admin`              | `admin@123`   |
| Customer | `/customer/login`                | `customer@demo.com`  | `customer@123`|

---

## URL Summary

| Path                            | Description                    |
|---------------------------------|--------------------------------|
| `/customer/login`               | Customer login                 |
| `/customer/register`            | Customer registration          |
| `/customer/dashboard`           | Customer home dashboard        |
| `/customer/shop`                | Browse all products            |
| `/customer/cart`                | Cart + payment + place order   |
| `/customer/orders`              | My order history               |
| `/customer/prescriptions`       | Saved prescriptions            |
| `/customer/prescriptions/add`   | Add new prescription           |
| `/customer/notifications`       | Order notifications            |
| `/customer/profile`             | Edit profile                   |
| `/Dashboard/Customer-Orders/`   | Admin: manage customer orders  |
