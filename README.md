# SecureAuth OTP System - Setup Guide

A production-ready full-stack authentication system with OTP verification.

## 🚀 Tech Stack
- **Frontend**: Next.js 15, TypeScript, Tailwind CSS, Axios, React Hook Form, Zod, Sonner.
- **Backend**: FastAPI, SQLAlchemy, PostgreSQL, JWT, Passlib, Resend API.

---

## 🛠️ Backend Setup

1. **Prerequisites**: 
   - Python 3.10+
   - PostgreSQL installed and running.

2. **Database**: 
   - Create a database named `auth_db` in PostgreSQL.

3. **Environment Variables**:
   Create a `.env` file in `backend/` directory:
   ```env
   DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/auth_db
   JWT_SECRET=your_super_secret_key
   RESEND_API_KEY=re_your_resend_api_key
   MAIL_FROM=onboarding@resend.dev
   ```

4. **Install Dependencies**:
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # Windows: .\venv\Scripts\activate
   pip install -r requirements.txt
   ```

5. **Run Server**:
   ```bash
   uvicorn app.main:app --reload
   ```

---

## 💻 Frontend Setup

1. **Environment Variables**:
   Create a `.env.local` file in `frontend/` directory:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

2. **Install Dependencies**:
   ```bash
   cd frontend
   npm install
   ```

3. **Run Dev Server**:
   ```bash
   npm run dev
   ```

---

## 🔐 Authentication Flow
1. **Register**: User provides email, username, and password.
2. **OTP**: System generates a 6-digit OTP and sends it via Resend.
3. **Verify**: User enters the code from their email.
4. **Login**: User logs in and receives a JWT token.
5. **Protect**: The dashboard checks for the JWT in `localStorage`.

---

## 📁 Key Files
- `backend/app/models/auth.py`: DB Models for User and OTP.
- `backend/app/routes/auth.py`: API endpoints.
- `frontend/components/auth/`: Reusable auth forms.
- `frontend/lib/api.ts`: Axios configuration.
