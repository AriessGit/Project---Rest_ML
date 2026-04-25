# RunML — REST API + ML Studio

A full-stack machine learning web application that predicts running times based on training hours, using **Polynomial Regression**. Built with FastAPI, JWT authentication, SQLite, and a modern dark-themed frontend with animated UI.

---

## Features

- User registration & login with **JWT authentication**
- **Polynomial Regression** model training per user
- Running time **predictions** with a credit system
- Model **accuracy reporting** (R² score)
- **Buy predictions** endpoint (simulated payment)
- Full **CRUD** user management
- Logging to console and `app.log`
- Animated particle background UI

---

## Project Structure

```
project_rest/
├── app_rest.py          # FastAPI app entry point
├── router_users.py      # User management endpoints
├── router_ml.py         # ML training & prediction endpoints
├── auth.py              # JWT token creation & validation
├── dal_users.py         # Database access layer (SQLite)
├── demo_main.py         # ML model logic (train & predict)
├── requirements.txt     # Python dependencies
├── index.html           # ML Studio frontend
├── users.html           # User management frontend
├── .env.example         # Environment variable template
└── README.md
```

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/AriessGit/Project---Rest_ML.git
cd Project---Rest_ML
```

### 2. Create a virtual environment (optional but recommended)

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
pip install scikit-learn joblib
```

### 4. Set up environment variables

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Edit `.env`:

```
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

> **Important:** Use a long, random string for `SECRET_KEY`. You can generate one with:
> ```bash
> python -c "import secrets; print(secrets.token_hex(32))"
> ```

### 5. Run the server

```bash
uvicorn app_rest:app --reload
```

The server will start at `http://127.0.0.1:8000`

---

## Using the Web Interface

Open your browser and navigate to:

| Page | URL |
|------|-----|
| ML Studio | http://127.0.0.1:8000/index.html |
| User Management | http://127.0.0.1:8000/users.html |

### Recommended flow:

1. Go to **Users** page → Register a new account
2. Log in with your credentials
3. Go to **ML Studio** → Log in
4. Enter X values (training hours) and Y values (running times)
5. Click **Train Model**
6. Enter a number of hours → Click **Calculate Prediction**
7. Check **Model Accuracy** to see the R² score

---

## API Endpoints

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/login` | Login and receive JWT token |

### Users
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/users` | Get all users |
| GET | `/users/{id}` | Get user by ID |
| POST | `/users` | Create new user (10 free predictions) |
| PUT | `/users/{id}` | Update user |
| DELETE | `/users/{id}` | Delete user |

### Machine Learning
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/train` | Train polynomial regression model | ✅ JWT |
| GET | `/predict/{hours}` | Predict running time | ✅ JWT |
| GET | `/model/accuracy` | Get model R² score | ✅ JWT |
| POST | `/buy-predictions` | Purchase 3 more predictions | ✅ JWT |

---

## API Usage Examples

### Register a user
```bash
curl -X POST http://127.0.0.1:8000/users \
  -H "Content-Type: application/json" \
  -d '{"user_name": "john", "email": "john@example.com", "password": "1234"}'
```

### Login
```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"user_name": "john", "password": "1234"}'
```

### Train a model
```bash
curl -X POST http://127.0.0.1:8000/train \
  -H "Authorization: Bearer <your_token>" \
  -H "Content-Type: application/json" \
  -d '{"x_values": [2,3,5,7,9,12,16,20,25,30], "y_values": [95,85,70,65,60,55,50,53,58,70], "degree": 3}'
```

### Get a prediction
```bash
curl http://127.0.0.1:8000/predict/15 \
  -H "Authorization: Bearer <your_token>"
```

---

## Notes

- Each new user receives **3 free predictions**
- When predictions run out, use `POST /buy-predictions` to add 3 more (simulated payment)
- The trained model is saved per user as `{username}_model.pkl`
- The database (`users.db`) is created automatically on first run
- Interactive API docs available at: `http://127.0.0.1:8000/docs`

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI, Python |
| ML | scikit-learn (Polynomial Regression) |
| Auth | JWT (PyJWT), bcrypt |
| Database | SQLite |
| Frontend | HTML, CSS, Vanilla JavaScript |
