# AI Debugging Partner

An AI-powered debugging assistant that provides real-time error explanations and automated code fixes.

![React](https://img.shields.io/badge/React-19-61DAFB?logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi)
![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-47A248?logo=mongodb)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python)

## Features

- **Multi-Language Support** — Python, JavaScript, TypeScript, Java, C++, Go, Rust, C#
- **AI Error Analysis** — Pattern-based error detection with detailed explanations
- **Automated Code Fixes** — Intelligent fix suggestions with confidence scores
- **Session History** — MongoDB-backed history of past debugging sessions
- **Dark Theme UI** — Premium developer-focused interface with Monaco Editor
- **Real-time Feedback** — Instant analysis with toast notifications

## Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend  | React 19, Vite, Monaco Editor |
| Backend   | Python, FastAPI |
| Database  | MongoDB (Motor async driver) |
| Testing   | Vitest + Jest DOM, Cypress E2E |
| Styling   | Vanilla CSS with design tokens |

## Project Structure

```
Debugging-Partner/
├── frontend/
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── hooks/           # Custom React hooks
│   │   ├── services/        # API client
│   │   ├── __tests__/       # Vitest unit tests
│   │   └── test/            # Test setup
│   ├── cypress/             # Cypress E2E tests
│   ├── vite.config.js
│   └── cypress.config.js
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI entry point
│   │   ├── routes.py        # API endpoints
│   │   ├── ai_engine.py     # AI analysis engine
│   │   ├── models.py        # Pydantic models
│   │   └── database.py      # MongoDB connection
│   └── tests/               # Pytest tests
└── README.md
```

## Getting Started

### Prerequisites

- **Node.js** 18+ and npm
- **Python** 3.10+
- **MongoDB** (local or Atlas)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your MongoDB URI

# Run the server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run the dev server
npm run dev
```

The app will be available at `http://localhost:5173`.

## Testing

### Backend Tests (Pytest)

```bash
cd backend
pytest tests/ -v
```

### Frontend Unit Tests (Vitest)

```bash
cd frontend
npm test              # Run once
npm run test:watch    # Watch mode
npm run test:coverage # With coverage
```

### E2E Tests (Cypress)

```bash
cd frontend
npm run cy:open   # Interactive mode
npm run cy:run    # Headless mode
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/debug` | Submit code + error for AI analysis |
| GET | `/api/history` | List debugging sessions |
| GET | `/api/history/:id` | Get session details |
| DELETE | `/api/history/:id` | Delete a session |
| GET | `/api/health` | Health check |

## Supported Error Types

### Python
NameError, TypeError, SyntaxError, IndexError, KeyError, AttributeError, ZeroDivisionError, ImportError, ValueError, RecursionError, FileNotFoundError, IndentationError

### JavaScript/TypeScript
TypeError (null/undefined), ReferenceError, SyntaxError, RangeError, UnhandledPromiseRejection

### Java
NullPointerException, ArrayIndexOutOfBoundsException, ClassCastException, StackOverflowError

### C++
Segmentation Fault, Linker Errors

### Go
CompileError, TypeError, Runtime Panic (nil pointer)

### Created By
Nishant (https://github.com/NishAnt0804)
