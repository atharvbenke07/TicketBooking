# TicketBooking – Django REST Framework starter

This is a runnable Django backend starter for a movie ticket booking application.
It includes separate Django apps, database models, Django Admin, and REST API routes.

## 1. Requirements
- Python 3.10 or newer
- pip

## 2. Open the project folder
Open the `TicketBooking` folder in VS Code.

## 3. Create and activate a virtual environment

### Windows PowerShell
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Windows CMD
```cmd
python -m venv venv
venv\Scripts\activate
```

## 4. Install packages
```bash
pip install -r requirements.txt
```

## 5. Create database tables
```bash
python manage.py makemigrations accounts movies theatres shows bookings payments reviews
python manage.py migrate
```

## 6. Create admin account
```bash
python manage.py createsuperuser
```

## 7. Run server
```bash
python manage.py runserver
```

Open:
- API root: http://127.0.0.1:8000/api/
- Admin: http://127.0.0.1:8000/admin/

## API endpoints
- `/api/movies/`
- `/api/genres/`
- `/api/languages/`
- `/api/cities/`
- `/api/theatres/`
- `/api/screens/`
- `/api/seats/`
- `/api/shows/`
- `/api/show-seats/`
- `/api/pricing/`
- `/api/bookings/`
- `/api/booking-seats/`
- `/api/tickets/`
- `/api/payments/`
- `/api/coupons/`
- `/api/profiles/`
- `/api/notifications/`

## Important development note
This is the initial runnable backend scaffold, not a production-ready booking/payment system.
Before real use, add authentication and role permissions, secure seat-locking with database
transactions, payment gateway verification, booking validation, and tests. The API currently
uses open permissions for local learning only.

SQLite is configured by default so you can run it immediately. MySQL can be configured later
in `ticketbooking/settings.py`.
