# uthan
A marketplace where everyone belongs.

# UTHAN — Full-Stack Local Marketplace Web Application

**UTHAN** is a full-stack e-commerce and local marketplace web application built with **Django**, **Tailwind CSS**, and **MongoDB**. It enables local sellers to list products and manage sales while allowing buyers to place Cash-on-Delivery (COD) orders and leave verified product reviews.

## Key Features
- **User Authentication & Profiles:** Custom user model supporting registration, login, profile updates, and contact management.
- **Marketplace & Smart Filtering:** Browse products with keyword search and filtering by category and district.
- **Cash-on-Delivery (COD) Order System:** End-to-end order placement with automatic inventory deduction, stock restoration on cancellation, and real-time order status tracking (`Pending`, `Confirmed`, `Shipped`, `Delivered`, `Cancelled`).
- **Seller Analytics Dashboard:** Dedicated dashboard tracking active listings, order volume, and delivered revenue.
- **Verified Rating & Review System:** Buyers can rate products (1–5 stars) and post reviews with dynamic average rating calculations.
- **Customized Admin Panel:** Streamlined Django Admin interface with search, filtering, and inline status/inventory updates.

## Tech Stack
- **Backend:** Python, Django
- **Database:** MongoDB
- **Frontend:** HTML5, Tailwind CSS, Django Templates
- **Tools:** Git, GitHub, VS Code

## Local Setup & Installation
1. **Clone the repository:**
   ```bash
   git clone <your-github-repo-url>
   cd "Real project"