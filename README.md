
# AI Hotel Concierge — Full-Stack Hospitality Platform

A complete, production-ready **AI Hotel Concierge** web application built with **Django 5**, **MySQL 8**, **Google Agent Development Kit (Google ADK)**, and pure **HTML5 / CSS3 / Vanilla JavaScript**, packaged with **Docker**, **Docker Compose**, **Jenkins CI/CD**, and an **AWS Free Tier deployment architecture**.

---

## 1. Architecture Overview

```
+-----------------------+        Fetch API (JSON + CSRF)        +------------------------------+
|  Pure HTML5/CSS3/JS   | <-----------------------------------> |     Django 5 Web Server      |
|  Django Templates     |                                       |  (Accounts, Rooms, Bookings, |
+-----------------------+                                       |   Requests, Hotel Info)      |
                                                                +--------------+---------------+
                                                                               |
                                            +----------------------------------+----------------------------------+
                                            |                                                                     |
                                            v                                                                     v
                           +--------------------------------+                                    +--------------------------------+
                           |   Google ADK Agent & Runner    |                                    |        MySQL 8 Database        |
                           |   (Gemini + 8 Function Tools)  | <--------------------------------> |  Rooms, Bookings, Requests,    |
                           +--------------------------------+      Django ORM + Transactions     |  HotelInfo, Recommendations    |
                                                                                                 +--------------------------------+
```

---

## 2. Features

- **Guest Authentication & Profile Management**: Registration, login, logout, password validation, session-based auth, and guest stay preferences.
- **Transactional Room Booking System**: Standard, Deluxe, and Premium room categories, real-time date overlap checks using `select_for_update()`, dynamic night pricing, unique `HC-YYYY-XXXX` references, and booking cancellation.
- **Google ADK AI Concierge Agent**: 24/7 natural-language receptionist powered by Gemini through `google-adk` with 8 real database-backed tools:
  1. `check_room_availability`
  2. `book_room` (requires explicit guest confirmation)
  3. `get_booking_details` (strict user ownership verification)
  4. `cancel_booking` (requires explicit guest confirmation)
  5. `create_guest_request` (unique `REQ-YYYY-XXXX` IDs)
  6. `get_guest_request_status`
  7. `get_hotel_information`
  8. `get_local_recommendations` (editable Nashik, Maharashtra sample guide)
- **Guest Service Request Portal & Staff Admin**: Track requests through *Pending*, *Accepted*, *In Progress*, *Completed*, and *Cancelled* in Django Admin.
- **DevOps Ready**: Dockerfile, Docker Compose (Django + MySQL 8), Jenkinsfile CI/CD, and AWS EC2 + RDS deployment instructions.

---

## 3. Project Structure

```
hotel-concierge/
├── manage.py
├── requirements.txt
├── Dockerfile
├── docker-entrypoint.sh
├── docker-compose.yml
├── Jenkinsfile
├── .env.example
├── .gitignore
├── README.md
├── hotel_project/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── api_urls.py
│   ├── wsgi.py
│   └── asgi.py
├── accounts/
├── rooms/
├── bookings/
├── guest_requests/
├── hotel_info/
├── concierge/
│   ├── agent.py
│   ├── tools.py
│   ├── services.py
│   ├── views.py
│   └── urls.py
├── templates/
└── static/
```

---

## 4. Local Setup (Python + MySQL)

1. **Create MySQL Database & User**:
   ```sql
   CREATE DATABASE hotel_concierge CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   CREATE USER 'hotel_user'@'localhost' IDENTIFIED BY 'strong_password_here';
   GRANT ALL PRIVILEGES ON hotel_concierge.* TO 'hotel_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

2. **Create Virtual Environment & Install Packages**:
   ```bash
   cd hotel-concierge
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**:
   ```bash
   cp .env.example .env
   # Edit .env and fill in DJANGO_SECRET_KEY, MYSQL_PASSWORD, and GOOGLE_API_KEY
   ```

4. **Run Migrations, Seed Sample Data, and Create Admin User**:
   ```bash
   python manage.py migrate
   python manage.py seed_hotel_data
   python manage.py createsuperuser
   ```

5. **Start Django Development Server**:
   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```

---

## 5. Docker & Docker Compose Setup

```bash
cd hotel-concierge
cp .env.example .env
# Update .env values (set MYSQL_HOST=db for Docker Compose)
docker compose up --build -d
docker compose exec web python manage.py createsuperuser
```

Visit `http://localhost:8000/` for the hotel app and `http://localhost:8000/admin/` for staff management.

---

## 6. Running Automated Tests

Tests mock external Gemini API calls so they run quickly without consuming AI quota:

```bash
python manage.py test
```

---

## 7. API Endpoints Reference

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/health/` | Public | Container & load balancer health check |
| `GET` | `/api/rooms/availability/` | Public | Query open rooms by dates, guests, and category |
| `GET` | `/api/bookings/` | Login | List authenticated guest's reservations |
| `POST` | `/api/bookings/` | Login | Create a validated reservation in MySQL |
| `POST` | `/api/bookings/cancel/` | Login | Cancel an owned reservation |
| `GET` | `/api/guest-requests/` | Login | List authenticated guest's service requests |
| `POST` | `/api/guest-requests/` | Login | Create a new service request |
| `GET` | `/api/guest-requests/status/` | Login | Check live status by `request_id` |
| `POST` | `/api/concierge/chat/` | Public/Login | Send message to Google ADK agent |
| `DELETE` | `/api/concierge/history/` | Public/Login | Clear conversation and reset ADK session |
| `GET` | `/api/hotel-information/` | Public | Retrieve hotel timings, policies, and amenities |
| `GET` | `/api/recommendations/` | Public | Retrieve Nashik local guide recommendations |

---

## 8. Jenkins CI/CD & AWS Deployment Guide

1. **AWS Infrastructure (Free Tier Friendly)**:
   - **Amazon RDS (MySQL 8.0, `db.t3.micro` / `db.t4g.micro`)** in a private subnet or restricted security group allowing port `3306` only from the EC2 security group.
   - **Amazon EC2 (`t3.micro` or `t3.small`, Amazon Linux / Ubuntu 22.04)** with Docker and Docker Compose installed. Security group allows inbound `80`/`443` (or `8000` behind Nginx) and SSH `22` from your IP / Jenkins controller.
   - Copy `.env` (pointing `MYSQL_HOST` to your RDS endpoint and `DEBUG=False`) and `docker-compose.yml` onto `/opt/hotel-concierge` on the EC2 host.

2. **Jenkins Credentials**:
   Configure the following credentials in **Manage Jenkins -> Credentials**:
   - `aws-ec2-host`, `aws-ec2-user`, `aws-ec2-ssh-key`
   - `docker-registry-url`, `docker-registry-creds`
   - `ci-mysql-host`, `ci-mysql-db`, `ci-mysql-user`, `ci-mysql-password`

3. **GitHub Webhook**:
   Add `https://<your-jenkins-host>/github-webhook/` in your GitHub repository settings to trigger the `Jenkinsfile` pipeline automatically on every push.
=======
# hotel--AI--Concierge
