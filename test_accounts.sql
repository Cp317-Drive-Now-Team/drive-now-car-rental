-- DriveNow test accounts (CP317A Group 22).
-- Run this AFTER drivenow_db_updated_data.sql. It gives two existing accounts a known password
-- so the evaluator can sign in. Passwords are stored hashed (scrypt), like every other account.
--   Administrator:  admin@drivenow.com     /  Admin@12345
--   Customer:       jane.doe@example.com   /  Customer@12345
-- Safe to run more than once.
USE drivenow_db;
UPDATE users SET password_hash = 'scrypt:32768:8:1$VwoJ1iyD545m7L6N$f48e9889fd15791fd23ff625797ef652165cd661ccb845063bd2c3f44f728222e5cd52b0fe82e5dcc9b0374a8c886f84ded02922012fc5d135625e155694fbb8' WHERE email = 'admin@drivenow.com' AND role = 'Administrator';
UPDATE users SET password_hash = 'scrypt:32768:8:1$YlKDI239yptN0A6R$13479d10ea876d227973ce230b678813f28a28bcd5a6732a3f0bd61be5a80eeb9157ab83c8b67644a93f728b8d2a0f5ba974a2a03c0bb630d38c4fa93763b32d' WHERE email = 'jane.doe@example.com' AND role = 'Customer';
