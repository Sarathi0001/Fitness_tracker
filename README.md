# Fitness Tracker

A Django web application to help users record and track their daily fitness activities.

## Features

- Login required to access the application
- Enter daily fitness details (name, age, date, weight, height, steps, water intake, exercise type, duration)
- Form validation on the backend
- Store records in SQLite database
- View all saved activity records in a table
- **Admin only:** Edit and delete activity records
- **Admin only:** Add users with profile details (name, age, weight, height)
- **Admin only:** View and edit user details
- **Reports page** with charts (daily steps, water intake) and pie chart (exercise %)
- **Monthly email reports** sent to users with activity data

## Setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Run migrations:

```bash
python manage.py migrate
```

3. Create the default admin user:

```bash
python manage.py create_admin
```

Default credentials: **admin** / **admin123**

4. Start the development server:

```bash
python manage.py runserver
```

5. Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) and log in.

## User Roles

| Role | Access |
|------|--------|
| **Regular user** | Login, add fitness records, view own records, monthly reports & charts |
| **Admin** | Everything above + view all records, edit/delete records, add/manage users |

### Add a new user (Admin)

1. Log in as admin
2. Click **Add User** in the navigation bar
3. Fill username, email, password (min 8 chars), age, weight, height
4. Leave **Admin access** unchecked for regular users
5. Click **Add User** — the user will appear in **Manage Users**

### Monthly email reports

Send reports manually:

```bash
python manage.py send_monthly_reports
```

Or send to one user:

```bash
python manage.py send_monthly_reports --user demo1
```

In development, emails print to the console. Configure `EMAIL_BACKEND` in `settings.py` for real email.

Admins can also click **Send Monthly Report Email** on a user's detail page.

## Project Structure

| Component | File | Purpose |
|-----------|------|---------|
| Model | `fitness/models.py` | Stores fitness activity data |
| Form | `fitness/forms.py` | Collects and validates user input |
| View | `fitness/views.py` | Handles requests and saves data |
| Template | `fitness/templates/fitness/` | Displays form and records table |

## Admin

Create a superuser to manage records via Django admin:

```bash
python manage.py createsuperuser
```

Then visit [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/).
