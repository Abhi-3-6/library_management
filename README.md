# 📚 Library Management System

A web-based **Library Management System** built using Python and Django with Class-Based Views (CBVs). This application helps manage books, users, rentals, returns, overdue tracking, and fine payments through an easy-to-use interface.

## 🚀 Project Overview

The Library Management System provides separate functionalities for administrators and regular users.

Administrators can manage books, monitor rentals, track overdue books, and manage fine payments. Regular users can browse books, rent available books, return books, and view their rental history.

## ✨ Features

### 🔐 User Authentication
- User registration.
- Secure login and logout.
- Authentication-based access control.
- Separate permissions for administrators and regular users.

### 📖 Book Management
- Add new books.
- Update existing book details.
- Delete books.
- View book details.
- Manage book categories.
- Track total and available copies.
- Restrict book management to administrators.

### 📅 Book Rental Management
- Rent available books.
- Automatic 7-day rental period.
- Track rental dates and due dates.
- Prevent duplicate active rentals of the same book by a user.
- Automatically update available book copies.
- Return rented books.
- View current rentals and rental history.

### ⏰ Overdue Management
- Automatically identify overdue rentals.
- Display remaining rental time.
- Calculate overdue days.
- Administrator overdue management dashboard.

### 💰 Fine Management
- Fine calculation at ₹10 per overdue day.
- Track pending and paid fines.
- Mark fine payments as paid.
- Record payment dates.
- View payment statistics.
- Display total outstanding and paid amounts.

### 📊 Dashboard
- Total books.
- Available books.
- Total book copies.
- Available copies.
- Active rentals.
- Returned rentals.
- Overdue rentals.
- Recent rental activity.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django 6.0 | Web framework |
| Django Class-Based Views | Application logic |
| HTML5 | Page structure |
| CSS3 | Styling |
| Bootstrap | Responsive UI |
| JavaScript | Rental countdown |
| SQLite | Database (default Django configuration) |

## 📂 Project Structure

```text
LibraryManagement/
│
├── accounts/
│   ├── migrations/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   └── urls.py
│
├── books/
│   ├── migrations/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   └── urls.py
│
├── rentals/
│   ├── migrations/
│   ├── models.py
│   ├── views.py
│   ├── services.py
│   └── urls.py
│
├── library_management/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── templates/
│   ├── accounts/
│   ├── books/
│   ├── dashboard/
│   ├── rentals/
│   └── base.html
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── media/
│   └── books/
│
├── manage.py
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Navigate into the project:

```bash
cd LibraryManagement
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install Django

```bash
pip install django==6.0.10
```

### 4. Apply Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create an Administrator Account

```bash
python manage.py createsuperuser
```

Follow the instructions to create your admin credentials.

### 6. Run the Development Server

```bash
python manage.py runserver
```

Open your browser:

**Application:** http://127.0.0.1:8000/

**Django Admin:** http://127.0.0.1:8000/admin/

## 👥 User Roles

| Feature | Regular User | Administrator |
|---|:---:|:---:|
| Register and Login | ✅ | ✅ |
| Browse Books | ✅ | ✅ |
| Rent Books | ✅ | ✅ |
| Return Books | ✅ | ✅ |
| View Rental History | ✅ | ✅ |
| Add Books | ❌ | ✅ |
| Update Books | ❌ | ✅ |
| Delete Books | ❌ | ✅ |
| Overdue Management | ❌ | ✅ |
| Fine Payment Management | ❌ | ✅ |

## 💵 Fine Calculation

The system charges a fine of ₹10 per overdue day.

**Formula:**

```text