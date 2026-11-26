# CampusBites — Campus Food Delivery Web Application

A full-stack campus canteen ordering and live delivery tracking web application built with HTML, CSS, JavaScript, Python (Flask), and SQLite.

## Submitted By
- **Name:** Swapnil Prakash Gupta
- **Roll No:** 202410101110245
- **Course:** B.Tech Computer Science and Engineering, Shri Ramswaroop Memorial University

## Features
- **Student Storefront:** Category filter, live search, promo codes (`CAMPUS20`, `HOSTEL10`), Pay on Delivery & UPI QR checkout, and digital receipts.
- **Live Order Tracking:** 4-stage progress bar with automatic 5-second live sync.
- **Admin Kitchen Panel:** PIN-protected dashboard (`1234`), live KPI metrics, order status controls, and menu stock management.

## How to Run
1. Install Flask: `pip install -r requirements.txt`
2. Run server: `python app.py`
3. Open `http://127.0.0.1:5000/` (Student) or `http://127.0.0.1:5000/admin` (Admin).