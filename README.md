# DriveNow Car Rental Management System

## Overview
DriveNow is a comprehensive car rental management application designed to streamline vehicle browsing, customer account registration, secure reservations, and administrative fleet control. Developed as part of CP317 Software Engineering (Group 22), this project utilizes a Python-based interface, a secure MySQL relational database backend, and strict role-based access control.

---

## Team & Roles (Group 22)
* **Aryan Kainth** – Scrum Master & Dataset Designer / Backend Integration
* **Albina Qureshi** – Backend Developer
* **Sadaf Faizi** – Frontend Developer
* **Dheeraj Bashal** – Product Owner & Requirements Analyst

---

## Tech Stack & Architecture
* **Database Management System:** MySQL (v8.0+) accessed via MySQL Workbench.
* **Backend & Logic:** Python (utilizing secure password hashing tools for user authentication and database connectors).
* **Security & Compliance:** 
  * Cryptographic password hashing preventing plaintext credential storage.
  * Tokenized payment records (`transaction_token`) ensuring PII and financial security compliance.
  *
