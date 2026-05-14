# EventManager – College Event Portal

A full-stack web application where students register for college events and teachers manage everything.

---

## Project Structure

```
event_manager/
├── backend/               ← Django REST API (Python)
│   ├── core/              ← Settings, main URLs
│   ├── users/             ← Login, register, profile, teacher management
│   ├── events/            ← Events, registrations, schedules, results
│   ├── requirements.txt
│   └── manage.py
│
└── frontend/              ← Pure HTML + CSS + Bootstrap + JS
    ├── index.html          ← Landing page (Home)
    ├── events.html         ← Public events listing
    ├── css/style.css       ← Global styles
    ├── js/api.js           ← All API calls live here
    └── pages/
        ├── student-login.html      ← Login + Register (with username check)
        ├── teacher-login.html      ← Teacher login
        ├── student-dashboard.html  ← Student dashboard
        └── teacher-dashboard.html  ← Teacher dashboard
```

---

## Quick Start

### Step 1 – Create the MySQL Database

Open MySQL (via terminal or MySQL Workbench) and run:

```sql
CREATE DATABASE event_manager_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Then open `backend/core/settings.py` and update your credentials:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'event_manager_db',   # the database you just created
        'USER': 'root',               # your MySQL username
        'PASSWORD': 'your_password',  # your MySQL password
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

---

### Step 2 – Set up the Backend

```bash
cd backend

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

# Install dependencies (includes mysqlclient)
pip install -r requirements.txt

# Set up the database tables
python manage.py makemigrations
python manage.py migrate

# Seed initial teacher + sample events
python manage.py seed

# Run the backend server
python manage.py runserver
```

Backend runs at: **http://127.0.0.1:8000**

Default teacher login:
- Username: `teacher1`
- Password: `teacher123`

> **Note on mysqlclient (Windows):** If `pip install mysqlclient` fails on Windows,
> install it via: `pip install mysqlclient‑<version>‑cp3x‑win_amd64.whl`
> from https://www.lfd.uci.edu/~gohlke/pythonlibs/#mysqlclient
> Or use `PyMySQL` as an alternative (see bottom of this README).

---

### Step 2 – Open the Frontend

Just open `frontend/index.html` in any browser.  
No build step needed – it's plain HTML/JS.

> **Important:** The backend must be running at `http://127.0.0.1:8000` for the frontend to work.

---

## How It Works (for a presentation)

### The Big Picture

```
[Browser: HTML/CSS/JS]  ←──REST API──→  [Django Backend]  ←──→  [SQLite Database]
```

The frontend and backend are completely separate:
- Frontend sends HTTP requests (GET, POST, PUT, DELETE)
- Backend processes them and returns JSON
- Django uses Sessions to keep users logged in (the browser sends a cookie automatically)

---

### User Roles

| Feature                        | Student | Teacher |
|-------------------------------|---------|---------|
| View events                    | ✅      | ✅      |
| Register for an event          | ✅      | ❌      |
| Check registration status      | ✅      | ✅      |
| View results                   | ✅      | ✅      |
| Edit own profile               | ✅      | ✅      |
| Change password                | ✅      | ✅      |
| Add / Edit / Delete events     | ❌      | ✅      |
| Approve / Reject registrations | ❌      | ✅      |
| Publish results                | ❌      | ✅      |
| Block / Unblock students       | ❌      | ✅      |
| Add another teacher            | ❌      | ✅      |
| Manage event schedule          | ❌      | ✅      |

---

### Student Flow

1. Go to `Student Login`
2. Type username → click **Check Username**
   - If found → enter password and login
   - If NOT found → option to **Register** appears
3. After login → **Student Dashboard**:
   - Browse events and register (enter leader name + phone)
   - Check registration status (Pending / Approved / Rejected)
   - View results when published
   - Edit profile / change password

### Teacher Flow

1. Go to `Teacher Login` (account pre-created)
2. Default: `teacher1` / `teacher123`
3. After login → **Teacher Dashboard**:
   - Add, edit, delete events
   - Add schedule items to events
   - View all student registrations
   - Approve or reject registrations (with optional note)
   - Publish results for approved students
   - Block / unblock students
   - Add new teacher accounts

---

## API Endpoints

### Auth
| Method | Endpoint                          | Description                    |
|--------|-----------------------------------|--------------------------------|
| POST   | /api/auth/login/                  | Login                          |
| POST   | /api/auth/logout/                 | Logout                         |
| POST   | /api/auth/register/               | Student self-register          |
| GET    | /api/auth/check-username/?username=x | Check if username exists    |
| GET    | /api/auth/me/                     | Get my profile                 |
| PUT    | /api/auth/me/                     | Update my profile              |
| POST   | /api/auth/change-password/        | Change password                |
| POST   | /api/auth/teachers/               | Add new teacher [teacher only] |
| GET    | /api/auth/students/               | List all students [teacher]    |
| POST   | /api/auth/students/<id>/block/    | Block student [teacher]        |
| POST   | /api/auth/students/<id>/unblock/  | Unblock student [teacher]      |

### Events
| Method | Endpoint                                   | Description              |
|--------|--------------------------------------------|--------------------------|
| GET    | /api/events/                               | List all events          |
| POST   | /api/events/                               | Create event [teacher]   |
| GET    | /api/events/<id>/                          | Get event detail         |
| PUT    | /api/events/<id>/                          | Update event [teacher]   |
| DELETE | /api/events/<id>/                          | Delete event [teacher]   |
| POST   | /api/events/<id>/schedules/                | Add schedule [teacher]   |
| POST   | /api/events/<id>/register/                 | Student registers        |
| GET    | /api/events/my-registrations/              | My registrations         |
| GET    | /api/events/registrations/                 | All registrations [teacher] |
| POST   | /api/events/registrations/<id>/approve/    | Approve [teacher]        |
| POST   | /api/events/registrations/<id>/reject/     | Reject [teacher]         |
| POST   | /api/events/registrations/<id>/result/     | Publish result [teacher] |

---

## Database Models

```
User          → username, password, role (student/teacher), phone, department, is_blocked
Event         → title, description, date, time, venue, max_students, status
Registration  → student → event, leader_name, phone, status (pending/approved/rejected), note
Schedule      → event → title, start_time, end_time, description
Result        → registration → position, score, remarks
```

---

## Technology Stack

| Layer      | Technology                          |
|------------|-------------------------------------|
| Frontend   | HTML5, CSS3, Bootstrap 5, Vanilla JS |
| Backend    | Python, Django 4.2, Django REST Framework |
| Database   | Mysql (easy to switch to PostgreSQL) |
| Auth       | Django Sessions + Cookies+JWT           |
| CORS       | django-cors-headers                 |

---

## Django Admin

Access at: **http://127.0.0.1:8000/admin/**

Create a superuser:
```bash
python manage.py createsuperuser
```

---

## PyMySQL Alternative (if mysqlclient won't install)

Some systems (especially Windows without C++ build tools) struggle with `mysqlclient`.
Use `PyMySQL` instead:

```bash
pip install PyMySQL
```

Then add these two lines at the **top** of `backend/core/settings.py`:

```python
import pymysql
pymysql.install_as_MySQLdb()
```

And in `requirements.txt`, replace `mysqlclient==2.2.4` with `PyMySQL==1.1.0`.
