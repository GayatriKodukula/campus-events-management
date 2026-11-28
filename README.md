<div align="center">

# 🎓 CampusEvents
### *AI/ML-Powered College Event Management & Intelligent Recommendation System*

[![Python](https://img.shields.io/badge/Python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-6.1-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![Scikit-Learn](https://img.shields.io/badge/scikit--learn-1.9-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)

<p align="center">
  <b>A modern, full-stack campus event platform with Machine Learning recommendation algorithms, attendance forecasting, institutional email authentication, and real-time student notification broadcasts.</b>
</p>

[Key Features](#-key-features) •
[ML Architecture](#-machine-learning-architecture) •
[Tech Stack](#-tech-stack) •
[Installation](#-quickstart--installation) •
[Demo Credentials](#-demo-credentials) •
[Project Structure](#-project-structure)

---

</div>

## 🌟 Key Features

### 🤖 1. Personalized ML Event Recommendations
- **Content-Based Filtering (TF-IDF + Cosine Similarity)**: Analyzes student interests, academic branch affinity, and past registration history to dynamically rank and populate the *"Recommended for You"* carousel.
- **Dynamic Category Filtering**: Instant filtering across categories: `AI_ML`, `HACKATHON`, `TECH_FEST`, `WORKSHOP`, `CULTURAL`, `SPORTS`, `SEMINAR`, `COMPETITION`.

### 📊 2. Admin Analytics & ML Attendance Prediction
- **Attendance Forecasting**: Uses a `RandomForestRegressor` trained on event category, capacity, stay requirements, and tags to forecast student turnout before events take place.
- **Visual Analytics**: Interactive Donut chart for Attendance Distribution and Grouped Bar charts for **Actual vs Predicted Attendance** using Chart.js.

### 🛡️ 3. Authorized Institutional Email Validation
- Restricts account creation strictly to authorized college email domains (e.g. `@hitam.org`).
- Unauthorized personal domains (such as `@gmail.com`) are automatically rejected with clear validation feedback.
- Admin registration is protected by an administrative authorization security code.

### 🔔 4. Real-time Student Notifications & Email Alerts
- Whenever an admin creates an event, the system **automatically broadcasts in-app notifications** to all active students.
- In-app notification bell with dynamic unread badge count (`[ 1 ]`), interactive notification drawer, and simulated SMTP email logging.

### 📝 5. Comprehensive Pre-Registration Workflow
- Displays event-specific **Pros** (🟩) and **Cons** (⚠️), overnight stay durations, and terms.
- Enforces mandatory agreement condition checkboxes before submitting registrations.
- Live seat decrementing and registration tracking.

---

## 🧠 Machine Learning Architecture

```mermaid
flowchart TD
    subgraph Student ML Pipeline
        A[Student Profile & Branch] --> C[Profile Vectorizer]
        B[Stated Interests & Tags] --> C
        D[Registration History] --> C
        C --> E[TF-IDF Feature Space]
        F[Event Metadata & Tags] --> E
        E --> G[Cosine Similarity Matrix]
        G --> H["🌟 Recommended for You Feed"]
    end

    subgraph Admin ML Pipeline
        I[Event Category & Tags] --> K[Random Forest Regressor]
        J[Capacity & Stay Duration] --> K
        K --> L["📊 Predicted Turnout vs Actual"]
    end
```

---

## 🛠️ Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python 3.14, Django 6.1, SQLite3 |
| **Machine Learning** | Scikit-Learn, NumPy, Pandas (TF-IDF, Cosine Similarity, Random Forest) |
| **Frontend** | HTML5, Modern CSS3 (CSS Grid & Flexbox), Vanilla JavaScript |
| **Data Visualization** | Chart.js 4.x |
| **Image Processing** | Pillow (PIL) |
| **Testing** | Django Test Framework (100% test coverage for ML, Auth, & CRUD) |

---

## 🚀 Quickstart & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/campus-events.git
cd campus-events
```

### 2. Set Up Virtual Environment
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install django scikit-learn numpy pandas pillow
```

### 4. Run Migrations & Load Demo Seed Data
```bash
python manage.py migrate
python manage.py seed_data
```
*(The seed command automatically populates 16 realistic events, 23 registrations, and student/admin accounts).*

### 5. Launch the Server
```bash
python manage.py runserver
```
Visit **http://127.0.0.1:8000/** in your browser!

---

## 🔑 Demo Credentials

| Role | Username | Email | Password | Access Level |
| :--- | :--- | :--- | :--- | :--- |
| **Student** | `23e51a6622` | `23e51a6622@hitam.org` | `studentpassword123` | Dashboard, ML Recommendations, Event Registration, Settings |
| **Admin** | `admin` | `admin@hitam.org` | `adminpassword123` | Analytics Dashboard, ML Attendance Prediction, Event CRUD |

*New admin account creation code: `ADMIN2025`*

---
