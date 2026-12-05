# Author: Dheeraj Bashal (Student ID: 169057697) - Group 22, CP317A
"""Sprint 3 integration test: one customer journey and one administrator journey through the real services and MySQL.
Run:  python test_integration.py     (needs the drivenow_db database loaded and config.py set up)
Creates its own test accounts, so the sample accounts are not needed. Prints PASS or FAIL for every check."""
import json, os, sys
from datetime import date, timedelta
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
import config
from models import User, Payment, Reservation, Car
import auth_service
from auth_service import app_session
import account_service, profile_service, payment_rules, booking_rules
from booking_service import create_booking, cancel_booking, get_my_bookings, get_rental_history
from booking_modify_service import modify_booking, preview_change
from payment_service import make_payment, get_receipt
from car_search import search_cars
import rental_admin, report_service, notification_service
from security import register_user

engine = create_engine(config.DATABASE_URL)
s = sessionmaker(bind=engine)()
d = lambda n: date.today() + timedelta(days=n)
RESULTS = []


def check(test_id, area, what, passed, detail=""):
    RESULTS.append({"id": test_id, "area": area, "test": what, "result": "PASS" if passed else "FAIL", "detail": detail})
    print(("PASS " if passed else "FAIL ") + test_id + "  " + what + (("  -> " + detail) if detail else ""))


tag = date.today().strftime("%m%d%H%M%S")
email = f"integ{tag}@example.com"
admin_email = f"integadmin{tag}@example.com"

# ---------- Customer journey
ok, msg = account_service.register_customer(s, "Ines", "Garcia", email, "StartPass1", phone="519-555-0142")
check("INT-01", "Account", "Register a new customer", ok, msg)
ok, msg, home = auth_service.login(s, email, "StartPass1")
check("INT-02", "Account", "Customer signs in and is sent to the customer pages", ok and home is not None and app_session.user.role == "Customer", str(home))
uid = app_session.user.user_id
check("INT-03", "Account", "Password is stored hashed", s.get(User, uid).password_hash.startswith("scrypt:") or s.get(User, uid).password_hash.startswith("pbkdf2:"))

ok, msg, problems = profile_service.update_profile(s, uid, "Ines", "Garcia-Lopez", email, "519-555-0199", "G1234-56789-01234")
check("INT-04", "Profile (ACC-01)", "Edit profile details and save", ok and s.get(User, uid).last_name == "Garcia-Lopez", msg)
ok, msg, problems = profile_service.update_profile(s, uid, "Ines", "Garcia", "not-an-email", "519-555-0199", "")
check("INT-05", "Profile (ACC-01)", "Invalid email is rejected with a field message", (not ok) and "email" in problems, str(problems))
ok, msg, problems = profile_service.update_profile(s, uid, "Ines", "Garcia", "alex.morgan@example.com", "519-555-0199", "")
check("INT-06", "Profile (ACC-01)", "Email already used by another account is rejected", (not ok) and "email" in problems, str(problems))
ok, msg, problems = profile_service.change_password(s, uid, "StartPass1", "NewPass22", "NewPass22")
check("INT-07", "Profile (ACC-01)", "Change password", ok, msg)
ok, msg, problems = profile_service.change_password(s, uid, "WrongOld1", "NewPass33", "NewPass33")
check("INT-08", "Profile (ACC-01)", "Wrong current password is rejected", not ok, str(problems))
auth_service.logout()
ok, _, _ = auth_service.login(s, email, "StartPass1"); old_works = ok
ok, _, _ = auth_service.login(s, email, "NewPass22")
check("INT-09", "Account", "Old password stops working, new password works", (not old_works) and ok)
uid = app_session.user.user_id

CAR = 3
free = lambda a, b: any(c["id"] == CAR for c in search_cars(s, d(40), d(43)) ) if False else None
before = [c for c in search_cars(s, pickup_date=d(40), return_date=d(43))]
ids_before = [c["id"] if isinstance(c, dict) else c.car_id for c in before]
ok, msg, rid = create_booking(s, uid, CAR, d(40), d(43), 1)
check("INT-10", "Booking (RENT-01)", "Search, then book a car", CAR in ids_before and ok and s.get(Reservation, rid).status == "Pending", msg)
after = [c["id"] if isinstance(c, dict) else c.car_id for c in search_cars(s, pickup_date=d(40), return_date=d(43))]
check("INT-11", "Booking + Search", "Booked car no longer shows for those dates", CAR not in after)
total = float(s.get(Reservation, rid).total_cost)

ok, msg, pid = make_payment(s, uid, rid, "Deposit", "4242 4242 4242 4242", "12/29", "123")
res = s.get(Reservation, rid)
check("INT-12", "Payment (PAY-02)", "Pay the deposit: booking becomes Confirmed", ok and res.status == "Confirmed", msg)
dep = payment_rules.deposit_amount(total)
rc = get_receipt(s, uid, payment_id=pid)
check("INT-13", "Receipt (PAY-03)", "Receipt shows the deposit and the balance", rc is not None and rc["amount"] == dep and rc["balance"] == round(total - dep, 2), f"deposit {dep}, balance {rc['balance'] if rc else None}")
ok, msg, _ = make_payment(s, uid, rid, "Full Payment", "4000 0000 0000 0002", "12/29", "123")
check("INT-14", "Payment (PAY-01)", "Declined test card is refused and nothing is charged", (not ok) and payment_rules.amount_paid([(p.payment_type, p.amount, p.payment_status) for p in s.get(Reservation, rid).payments]) == dep, msg)
check("INT-15", "Payment (PAY-01)", "No card number is stored in the payments table",
      all("4242" not in (p.transaction_token or "") for p in s.query(Payment).filter_by(reservation_id=rid)))

# ---------- Modify booking (RENT-03)
ok, msg, info = preview_change(s, uid, rid, d(40), d(45))
check("INT-16", "Modify (RENT-03)", "Preview shows the new total before saving", ok and info["new_total"] == round(total / 3 * 5, 2) and s.get(Reservation, rid).end_date == d(43), str(info and info["new_total"]))
ok, msg = modify_booking(s, uid, rid, d(40), d(45))
check("INT-17", "Modify (RENT-03)", "Extend the booking: new dates and total saved", ok and s.get(Reservation, rid).end_date == d(45), msg)
other = s.query(User).filter_by(email="jane.doe@example.com").first().user_id
ok2, msg2, rid2 = create_booking(s, other, CAR, d(50), d(52), 1)
ok, msg = modify_booking(s, uid, rid, d(40), d(51))
check("INT-18", "Modify (RENT-03)", "Change that runs into another customer's booking is refused", (not ok) and "already booked" in msg and s.get(Reservation, rid).end_date == d(45), msg)
ok, msg = modify_booking(s, uid, rid, d(41), d(43))
check("INT-19", "Modify (RENT-03)", "Shorten the booking: new total saved", ok and s.get(Reservation, rid).end_date == d(43), msg)

# ---------- Emails (NOTIF-01)
sent, note = notification_service.send_booking_email(s, rid, "changed")
mails = notification_service.get_my_emails(email)
check("INT-20", "Email (NOTIF-01)", "Change email is sent with car, dates and total", sent and any("was changed" in m["subject"] and "Total cost" in m["body"] for m in mails), note)
sent, note = notification_service.send_booking_email(s, rid, "created")

# ---------- Cancel and history (ACC-03)
ok, msg = cancel_booking(s, uid, rid2) if False else (True, "")
ok, msg = cancel_booking(s, uid, rid)
check("INT-21", "Cancel (RENT-02)", "Cancel the booking: status Cancelled, refund saved", ok and s.get(Reservation, rid).status == "Cancelled" and any(p.payment_type == "Refund" for p in s.get(Reservation, rid).payments), msg)
sent, note = notification_service.send_booking_email(s, rid, "cancelled", 0.0)
check("INT-22", "Email (NOTIF-01)", "Cancellation email is sent", sent and any("cancelled" in m["subject"] for m in notification_service.get_my_emails(email)), note)
free_again = [c["id"] if isinstance(c, dict) else c.car_id for c in search_cars(s, pickup_date=d(40), return_date=d(43))]
check("INT-23", "Cancel + Search", "Cancelled dates are open again in search", CAR in free_again)
ok, msg, rid3 = create_booking(s, uid, 4, d(60), d(62), 1)
hist = get_rental_history(s, uid)
statuses = {h["id"]: h["status"] for h in hist}
check("INT-24", "History (ACC-03)", "Rental history lists past and upcoming bookings with status", statuses.get(rid) == "Cancelled" and statuses.get(rid3) == "Upcoming" and len(hist) == 2, str(statuses))

check("INT-25", "History (ACC-03)", "History shows every payment on a booking", len([h for h in hist if h["id"] == rid][0]["payments"]) >= 3)
check("INT-26", "History (ACC-03)", "A customer sees only their own bookings", all(h["id"] in (rid, rid3) for h in hist) and rid2 not in statuses)

# Known issue check: the database has no "picked up" column, so a car whose status is Rented (like the sample Ford Escape)
# makes its next open booking show as Active even when the pick-up date is weeks away.
ok, msg, rid5 = create_booking(s, uid, 5, d(80), d(82), 1)
st5 = {h["id"]: h["status"] for h in get_rental_history(s, uid)}.get(rid5)
check("INT-37", "History (ACC-03)", "Future booking on a car marked Rented still shows Upcoming", st5 == "Upcoming", f"shows {st5}")

# ---------- Customer cannot use admin functions
try:
    report_service.rental_report(s); blocked = False
except PermissionError:
    blocked = True
ok, msg = rental_admin.mark_picked_up(s, rid3)
check("INT-27", "Access control", "Customer is blocked from reports and rental management", blocked and not ok, msg)
auth_service.logout()

# ---------- Administrator journey
register_user(s, "Integ", "Admin", admin_email, "AdminPass9", role="Administrator")
ok, msg, home = auth_service.login(s, admin_email, "AdminPass9")
check("INT-28", "Account", "Administrator signs in and is sent to the admin page", ok and app_session.user.role == "Administrator", str(home))
rows = rental_admin.list_rentals(s)
check("INT-29", "Manage Rentals (ADMIN-02)", "Admin sees every customer's bookings", {rid, rid2, rid3} <= {r["id"] for r in rows}, f"{len(rows)} rentals")
check("INT-30", "Manage Rentals (ADMIN-02)", "Status filter works", all(r["status"] == "Cancelled" for r in rental_admin.list_rentals(s, "Cancelled")))
# a paid booking to pick up and return (starts today so the rental can be handed over)
ok, msg, rid4 = create_booking(s, other, 6, d(1), d(3), 1) if False else (False, "", None)
ok, msg, rid4 = create_booking(s, uid if False else other, 6, d(70), d(72), 1)
auth_service.logout(); auth_service.login(s, "jane.doe@example.com", "x") if False else None
app_session.login(s.get(User, other))
make_payment(s, other, rid4, "Full Payment", "4242 4242 4242 4242", "12/29", "123")
auth_service.logout(); auth_service.login(s, admin_email, "AdminPass9")
ok, msg = rental_admin.mark_picked_up(s, rid4)
check("INT-31", "Manage Rentals (ADMIN-02)", "Mark a paid rental as picked up (Active)", ok and s.get(Car, 6).status == "Rented", msg)
ok, msg = rental_admin.mark_returned(s, rid4)
check("INT-32", "Manage Rentals (ADMIN-02)", "Mark it returned (Completed, car available again)", ok and s.get(Reservation, rid4).status == "Completed" and s.get(Car, 6).status == "Available", msg)
ok, msg = rental_admin.mark_picked_up(s, rid3)
check("INT-33", "Manage Rentals (ADMIN-02)", "Unpaid booking cannot be picked up", not ok, msg)

rep_rows, totals = report_service.rental_report(s)
db_paid = 0.0
for b in s.query(Reservation).all():
    db_paid += payment_rules.amount_paid([(p.payment_type, p.amount, p.payment_status) for p in b.payments])
check("INT-34", "Reports (ADMIN-03)", "Report revenue equals payments minus refunds in the database", abs(totals["revenue"] - round(db_paid, 2)) < 0.01, f"report {totals['revenue']}, database {round(db_paid, 2)}")
check("INT-35", "Reports (ADMIN-03)", "Report counts bookings and cancellations", totals["bookings"] >= 3 and totals["cancelled"] >= 1 and totals["most_booked"] != "-", f"{totals['bookings']} bookings, {totals['cancelled']} cancelled, most booked {totals['most_booked']}")
rows2, totals2 = report_service.rental_report(s, d(65), d(75))
check("INT-36", "Reports (ADMIN-03)", "Date range filter narrows the report", totals2["bookings"] == 1 and totals2["bookings"] < totals["bookings"], f"{totals2['bookings']} in range")
auth_service.logout()

passed = sum(r["result"] == "PASS" for r in RESULTS)
print(f"\n{passed} of {len(RESULTS)} integration checks passed")
json.dump(RESULTS, open(os.environ.get("INTEG_JSON", "integration_results.json"), "w"), indent=1)
sys.exit(0 if passed == len(RESULTS) else 1)
