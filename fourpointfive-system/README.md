# Tech stack

- Backend: Django + MySQL + Django REST Framework
- Frontend: React + TypeScript + Vite
- UI: MUI (Material UI)
- API client: Orval-generated TypeScript client from `docs/openapi.yaml`

# Developer guide

## Database

Download and install MySQL (with legacy authentication method).

Open a MySQL terminal / MySQL Workbench and run this to set up the database locally:

```
CREATE DATABASE fourpointfive CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER 'fp_user'@'localhost' IDENTIFIED BY 'fp_pass';
GRANT ALL PRIVILEGES ON fourpointfive.* TO 'fp_user'@'localhost';
FLUSH PRIVILEGES;
```

## Backend

Set up the virtual environment:
```
cd backend
python -m venv .venv
```

Windows (CMD):
```
.venv\Scripts\activate
```

Windows (Powershell):
```
.venv\Scripts\Activate.ps1
```

Linux / macOS:
```
source .venv/bin/activate
```

Install packages:
```
cd ..
pip install -r requirements.txt
```

Run migrations and dev server:
```
cd backend
python manage.py migrate
python manage.py runserver
```

Check if Django is running on `http://127.0.0.1:8000/` in the browser.

## Frontend

Open a **new terminal** and setup the frontend:
```
cd frontend
npm install
npm run generate:api
npm run dev
```

Check if Vite React runs on `http://localhost:5173/` in the browser.
