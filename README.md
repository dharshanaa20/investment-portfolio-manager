# Investment Portfolio Manager

**Internship Project:** Remote Python Full Stack Internship  
**Company:** Data Alcott Systems  
**Task ID:** PY-FN-003  
**Student Code:** DAS-FN-003

## Project Overview

Investment Portfolio Manager is a web-based application designed to help users manage investment portfolios, monitor stock prices, track transactions, analyze portfolio performance, and set price alerts.

## Technologies Used

- Python 3
- FastAPI
- SQLAlchemy
- MySQL 8
- Alembic
- HTML, CSS, JavaScript
- Bootstrap 5
- Chart.js
- Pandas and NumPy
- yfinance
- JWT Authentication

## Features

- User registration and login
- JWT-based authentication
- Portfolio creation and management
- Stock information and market data
- Historical stock price tracking
- Investment holdings management
- Buy, sell, deposit, and withdrawal transactions
- Portfolio performance analytics
- Portfolio risk assessment
- Investment reports
- Portfolio optimization suggestions
- Stock price alerts
- Responsive desktop and mobile dashboard

## Project Structure

```text
investment_portfolio/
├── app/
│   ├── routers/
│   ├── services/
│   ├── templates/
│   ├── static/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   └── schemas.py
├── alembic/
├── screenshots/
├── TESTING.md
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/dharshanaa20/investment-portfolio-manager.git
cd investment_portfolio
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and configure your MySQL database connection and a strong JWT secret.

Do not upload `.env` or any passwords, tokens, or other secrets to GitHub.

### 5. Run database migrations

```bash
alembic upgrade head
```

### 6. Start the application

```bash
uvicorn app.main:app --reload
```

## Access the Application

- Dashboard: http://127.0.0.1:8000/
- API Documentation: http://127.0.0.1:8000/docs

## Screenshots

Project screenshots are available in the `screenshots/` folder.

## Testing

See [TESTING.md](TESTING.md) for the manual testing checklist.

## Project Status

Core application features and the responsive dashboard have been implemented and manually tested. Further automated testing, deployment, and documentation improvements are planned.

## Internship Information

- **Company:** Data Alcott Systems
- **Internship:** Remote Python Full Stack Internship
- **Task ID:** PY-FN-003
- **Student Code:** DAS-FN-003

## License

This project was developed for educational and internship purposes.