# No-Show Prediction System

This project is a complete Frontend to Backend machine learning application designed to predict hospital no-shows and optimize scheduling.

## 🚀 Structure
- **backend/**: FastAPI Python application serving the machine learning model.
- **frontend/**: React + Vite web application containing the visually premium dashboard.
- **docs/**: Project report and architecture document.

## 🛠️ Prerequisites
Since you might not have Node.js and Python installed yet, please install them first to run this application:
1. **Python**: Download and install from [python.org](https://www.python.org/downloads/). (Make sure to check "Add python.exe to PATH" during installation)
2. **Node.js**: Download and install from [nodejs.org](https://nodejs.org/en/download).

## 🏃 Getting Started

### 1. Setup Backend
Open a terminal in the `backend` folder:
```bash
pip install -r requirements.txt
python train.py
python app.py
```
This will train the model, save `model.pkl`, and start the backend on port 8000.

### 2. Setup Frontend
Open a new terminal in the `frontend` folder:
```bash
npm install
npm run dev
```
This will install all necessary packages and start the frontend React app (usually on port 5173).

You can also use the `run.bat` script at the root of the project to start both simultaneously once the required dependencies have been installed initially!
