# DriveNow Car Rental Management System

CP317A Group 22 (Wilfrid Laurier University). A desktop application for **Drive Now Car Rentals**: customers search and book cars, pay a deposit, change or cancel bookings, and see their history. Administrators manage the fleet, rentals and reports.

**Stack:** Python 3 (Tkinter screens), MySQL 8, SQLAlchemy, Werkzeug password hashing.

## Team (Group 22)
| Member | Role |
| --- | --- |
| Dheeraj Bashal | Product Owner |
| Aryan Kainth | Scrum Master |
| Albina Qureshi | Backend Developer |
| Sadaf Faizi | Frontend Developer |

## Requirements
- Python 3.10 or newer **with Tkinter** (included with the python.org installers for Windows and macOS; on Ubuntu/Debian run `sudo apt install python3-tk`)
- MySQL Server 8.0 or newer (MySQL Workbench is the easiest way to run the SQL files)
- The Python packages in `requirements.txt`

## Quick start

**1. Install the packages**
```bash
pip install -r requirements.txt
```

**2. Create the database** (MySQL Workbench: open each file in a query tab and run it, or use the command line)
```bash
mysql -u root -p -e "CREATE DATABASE drivenow_db"
mysql -u root -p drivenow_db < drivenow_db_updated_data.sql
mysql -u root -p < test_accounts.sql
```
`drivenow_db_updated_data.sql` creates the tables, branch locations, 7 cars and sample bookings. `test_accounts.sql` sets the known test passwords listed below.

**3. Set your database password**
Copy `config.example.py` to `config.py` and replace `YOUR_PASSWORD` with your MySQL root password. Alternatively set the environment variable `DRIVENOW_DB_PASSWORD` and leave `config.py` as copied. (`config.py` is git-ignored, so passwords are never committed.)

**4. Run the app**
```bash
python app_ui.py
```

## Test accounts
| Role | Email | Password |
| --- | --- | --- |
| Customer | jane.doe@example.com | Customer@12345 |
| Administrator | admin@drivenow.com | Admin@12345 |

You can also register a new customer from the sign-in window. Administrator accounts are not created through public sign-up; the team creates them with `python create_admin.py`.

**Test payments:** payments run in test mode, so no real money moves. Enter card `4242 4242 4242 4242` (any future expiry and 3-digit code) to succeed, or `4000 0000 0000 0002` to see a declined payment. Card numbers are never stored.

**Test emails:** booking, change and cancellation emails are saved to an `outbox/` folder and shown in My Account > Emails. To send real email, uncomment the `EMAIL_*` lines in `config.py`.

## What you can do
- **Customer:** search cars by dates, type and price; view car photos; book; pay a 20% deposit and get a receipt; modify dates; cancel (full refund 2 or more days before pick-up, otherwise 50%); view rental history and emails; edit profile and change password; use the app with the keyboard.
- **Administrator:** add, edit and remove cars; view all rentals and mark them picked up or returned; run rental reports with a date range and chart.

## Running the tests
Run the tests on a freshly loaded database (step 2). Some tests create bookings and accounts of their own.
```bash
python test_backend.py
python test_albina_backend.py
python test_rent_cancel.py
python test_receipts.py
python test_modify_booking.py
python test_integration.py
```
`test_integration.py` runs 37 customer and administrator checks through the real services and MySQL; 36 pass. The failing check (INT-37) is listed under Known issues.

## Project layout
| Files | Purpose |
| --- | --- |
| `app_ui.py`, `browse_ui.py`, `booking_ui.py`, `modify_booking_ui.py`, `account_ui.py`, `admin_ui.py`, `accessibility.py` | Tkinter screens |
| `account_service.py`, `auth_service.py`, `profile_service.py`, `car_search.py`, `car_listing.py`, `car_admin.py`, `booking_service.py`, `booking_modify_service.py`, `payment_service.py`, `payment_gateway.py`, `receipt_service.py`, `rental_admin.py`, `report_service.py`, `notification_service.py` | Business logic and database access |
| `booking_rules.py`, `cancellation_rules.py`, `modify_rules.py`, `payment_rules.py`, `rental_status.py` | Rules shared by screens, services and reports |
| `models.py`, `drivenow_db_updated_data.sql`, `test_accounts.sql` | Database models, schema and seed data |
| `test_*.py` | Unit and integration tests |

## Known issues
- A future booking on a car whose status is "Rented" shows as Active instead of Upcoming (INT-37). The database has no "picked up" column, so the car's status is used.
- Screen reader labels are not finished (Tkinter has limited support). Keyboard use and text contrast are done.
- Car cards do not show the number of seats.
- Emails are tested in test mode only.
- `booking_service.py` and `rental_booking_service.py` both exist; the screens use the first.
