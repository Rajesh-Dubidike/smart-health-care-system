# Smart Health Care System

Smart Health Care System is a role-based healthcare web application for patients, doctors, and administrators. It provides appointments, digital records, prescriptions, reminders, in-app notifications, and an informational symptom-risk feature.

## Architecture and stack

- Frontend: React, Vite, React Router, Axios, Vitest, React Testing Library.
- Backend: Flask application factory, SQLAlchemy, Flask-Migrate, Flask-JWT-Extended, Flask-CORS.
- Database: MySQL in normal development and production; isolated tests use in-memory SQLite.
- ML: scikit-learn and joblib behind a replaceable service boundary.

The frontend calls Flask through `VITE_API_BASE_URL`; Flask remains the authorization boundary.

## Setup

Create a MySQL database, then copy `backend/.env.example` to `backend/.env`. Configure `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, strong `SECRET_KEY`, strong `JWT_SECRET_KEY`, `CORS_ORIGINS`, `UPLOAD_FOLDER`, and `MAX_UPLOAD_BYTES`. Alternatively, use a MySQL `DATABASE_URL`.

```bash
cd backend
python -m pip install -r requirements.txt
flask --app run.py db upgrade
python run.py
```

For the frontend:

```bash
cd frontend
copy .env.example .env
npm install
npm run dev
```

Only public browser configuration belongs in `frontend/.env`; do not add credentials or backend secrets to `VITE_*` variables.

## Features and API areas

- JWT login, refresh, `/api/auth/me`, and PATIENT/DOCTOR/ADMIN role authorization.
- Patient and doctor dashboards, appointments, medical records, prescriptions, reminders, and AI symptom analysis.
- Admin management endpoints under `/api/admin`.
- Private in-app notifications under `/api/notifications`.
- Secure record-file APIs: `POST`, `GET`, and `DELETE /api/medical-records/<id>/file`.

Patients can access only their own resources. Doctor access to a patient's protected information requires an appointment-based care relationship. Admin routes require the ADMIN role.

## Files and uploads

Medical attachments support PDF, JPG/JPEG, and PNG only. The default limit is 10 MB. Uploaded files are stored outside source control with safe generated storage names; APIs return metadata rather than physical paths. For cloud deployment, replace local file storage with persistent/object storage.

## AI/ML safety

The AI model is a development-only informational model using synthetic scenarios. It is not clinically validated and must not be used for diagnosis or treatment decisions. All output is labeled for professional review.

## Testing

```bash
cd backend
python -m pytest -q

cd ../frontend
npm test
npm run build
```

## Production and deployment preparation

Set `FLASK_ENV=production`; production startup rejects the known development secret defaults. Run migrations before release, use Gunicorn on a compatible Linux host, configure CORS to the actual frontend origin, enable HTTPS, and use persistent MySQL/file storage. The backend `Procfile` provides the production server command; `frontend/dist` is the static production bundle.

Deployment checklist: Python runtime, MySQL credentials, environment variables, Gunicorn, HTTPS, explicit CORS origin, persistent uploads/object storage, frontend `VITE_API_BASE_URL`, static hosting, and migration execution. Do not commit `.env`, uploads, or credentials.

## Known limitations

Email/SMS/push delivery, browser notifications, cloud object storage, and a validated clinical ML model are intentionally out of scope.
