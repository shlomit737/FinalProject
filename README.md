# RoadAI — Road Accident Severity Prediction System

RoadAI is a full-stack web application for analyzing road accident data and predicting accident severity using Machine Learning.

The system combines a **FastAPI backend**, **MySQL database**, **CatBoost classification model**, and an interactive **HTML/CSS/JavaScript dashboard**.

The prediction model classifies accident severity into three categories:

* `קלה` - Slight
* `קשה` - Severe
* `קטלנית` - Fatal

---

## Project Goals

The main goals of the project are to:

* Analyze historical road accident data.
* Identify patterns related to accident severity.
* Train a Machine Learning model for accident severity prediction.
* Allow users to enter accident characteristics and receive a severity prediction.
* Display model performance and evaluation metrics.
* Visualize accident data through an interactive dashboard.
* Store predictions and compare predicted severity with actual severity.

---

## Technologies

### Backend

* Python
* FastAPI
* Uvicorn
* SQLAlchemy
* Pydantic
* MySQL
* PyMySQL

### Machine Learning

* CatBoost
* Scikit-learn
* Pandas
* NumPy
* PyProj

### Frontend

* HTML
* CSS
* Vanilla JavaScript
* Plotly
* Leaflet

---

## Project Architecture

```text
FinalProject/
│
├── main.py
├── app.py
├── config.ini
├── config.ini.example
├── requirements.txt
├── accident_model.cbm
│
├── app/
│   │
│   ├── api/
│   │   ├── health_routes.py
│   │   └── prediction_routes.py
│   │
│   ├── db/
│   │   ├── base.py
│   │   ├── engine.py
│   │   └── session.py
│   │
│   ├── exception/
│   │   ├── exceptions.py
│   │   └── validations_exceptions.py
│   │
│   ├── ml/
│   │   ├── model_store.py
│   │   ├── predictor.py
│   │   ├── preprocessing.py
│   │   └── trainer.py
│   │
│   ├── model/
│   │   ├── Accident.py
│   │   ├── Prediction.py
│   │   ├── object_accident.py
│   │   ├── pedestrian_accident.py
│   │   ├── accidents_types.py
│   │   ├── cities.py
│   │   └── hours.py
│   │
│   ├── repositories/
│   │   ├── accident_repository.py
│   │   ├── prediction_repository.py
│   │   ├── object_accident_repository.py
│   │   ├── pedestrian_accident_repository.py
│   │   ├── accidents_types_repository.py
│   │   ├── cities_repository.py
│   │   └── hours_repository.py
│   │
│   ├── schema/
│   │   ├── prediction_request.py
│   │   └── prediction_response.py
│   │
│   ├── services/
│   │   └── prediction_service.py
│   │
│   └── utils/
│       ├── coordinate.py
│       └── field_mapping.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   │
│   └── js/
│       ├── api.js
│       ├── app.js
│       └── charts.js
│
└── scripts/
    └── test_mysql.py
```

---

# Backend Architecture

The backend follows a layered architecture:

```text
API / Routes
      ↓
   Services
      ↓
Repositories
      ↓
SQLAlchemy Models
      ↓
    MySQL
```

### API Layer

Defines the HTTP endpoints used by the frontend.

### Service Layer

Contains the main business logic, including training, prediction, saving predictions, and preparing dashboard data.

### Repository Layer

Handles communication with the database.

### Model Layer

Contains SQLAlchemy ORM models representing the MySQL tables.

### Schema Layer

Uses Pydantic models to validate API request and response data.

---

# Machine Learning Pipeline

The project uses a **CatBoostClassifier** to predict accident severity.

The training process follows this pipeline:

```text
MySQL accident data
        ↓
Repositories
        ↓
Pandas DataFrames
        ↓
Data preprocessing
        ↓
Feature matrix X + target y
        ↓
80% Training / 20% Testing
        ↓
CatBoostClassifier
        ↓
Model evaluation
        ↓
accident_model.cbm
```

## Train/Test Split

The dataset is divided into:

* **80% training data**
* **20% testing data**

The split uses:

```python
test_size=0.2
random_state=42
stratify=y
```

`stratify=y` helps preserve the distribution of accident severity classes in both datasets.

---

## CatBoost Configuration

The classifier is trained using:

```python
CatBoostClassifier(
    random_state=42,
    verbose=0,
    depth=8,
    learning_rate=0.01,
    iterations=500,
    allow_writing_files=False
)
```

Categorical features are detected automatically from DataFrame columns whose data type is `object` and are passed to CatBoost through `cat_features`.

---

## Model Evaluation

The system evaluates the trained model using:

* Accuracy
* Precision
* Recall
* F1 Score
* Multiclass ROC AUC
* Classification Report
* Confusion Matrix
* ROC Curves
* Precision-Recall Curves
* Feature Importance

The model uses weighted metrics where appropriate to account for the different accident severity classes.

---

# Model Storage

After training, the CatBoost model is saved as:

```text
accident_model.cbm
```

The application also maintains an in-memory model store containing:

* Trained model
* Evaluation metrics
* Feature importance
* Model information

When FastAPI starts, the application attempts to load the existing `.cbm` model from disk.

This allows predictions to be performed without retraining the model every time the server restarts.

---

# API Endpoints

| Method | Endpoint              | Description                                                    |
| ------ | --------------------- | -------------------------------------------------------------- |
| GET    | `/health`             | Checks whether the API is running                              |
| POST   | `/train`              | Trains the CatBoost model                                      |
| POST   | `/predict`            | Predicts accident severity                                     |
| POST   | `/save`               | Saves an accident and its prediction                           |
| GET    | `/history`            | Returns prediction history                                     |
| GET    | `/dashboard`          | Returns accident datasets for the dashboard                    |
| GET    | `/lookup-data`        | Returns lookup tables such as accident types, cities and hours |
| GET    | `/metrics`            | Returns model evaluation metrics                               |
| GET    | `/feature-importance` | Returns feature importance values                              |
| GET    | `/confusion-matrix`   | Returns the model confusion matrix                             |
| GET    | `/model-info`         | Returns information about the currently loaded model           |

---

# Prediction Flow

The prediction process follows this flow:

```text
User enters accident information
              ↓
Frontend sends POST /predict
              ↓
Pydantic validates the request
              ↓
Prediction Service
              ↓
Data preprocessing
              ↓
Loaded CatBoost model
              ↓
Severity prediction + confidence
              ↓
Frontend displays the result
```

The predicted severity is one of:

```text
קלה
קשה
קטלנית
```

The system also calculates a confidence value based on the model's predicted class probabilities.

---

# Saving Predictions

The system allows the predicted result to be stored together with the actual accident severity.

Saved prediction information includes:

* Prediction ID
* Accident ID
* Predicted severity
* Prediction probability
* Actual severity
* Prediction date

This information is later used in the prediction history and model analysis.

---

# Frontend

The frontend is implemented using **Vanilla HTML, CSS and JavaScript**.

The JavaScript communicates with FastAPI through REST API requests using `fetch()`.

The main frontend files are:

### `api.js`

Contains the `ApiClient` responsible for communication with the backend.

### `app.js`

Contains the main user-interface logic, navigation, prediction workflow and page behavior.

### `charts.js`

Contains dashboard and visualization logic.

---

# Application Pages

## Home

Introduces the RoadAI system and provides navigation to the main application features.

## Model

Allows the user to train the Machine Learning model and view its performance.

## Prediction

Allows the user to enter accident characteristics and receive:

* Predicted accident severity
* Prediction confidence

The available form values are populated using data retrieved from the backend.

## Statistics

Displays prediction history and statistical information about previous predictions.

## Visualizations

Displays model evaluation visualizations, including:

* Confusion Matrix
* ROC Curves
* Precision-Recall Curves
* Feature Importance

## About / Accidents Dashboard

Provides an interactive analysis of the road accident dataset.

The dashboard includes:

### KPI Cards

* Total Accidents
* Accidents with Pedestrians
* Accidents with Objects

### Accident Heatmap

Displays accident frequency according to:

* Day of the week
* Time of day

Cell color intensity represents the number of accidents.

### Accidents by Type

Displays the distribution of accidents according to accident type.

Lookup data is used to convert database codes into readable accident type names.

### Accident Severity by Speed Limit

Compares accident severity levels across different speed-limit categories.

### Accident Map

Displays accidents geographically according to their coordinates.

### Dashboard Filters

The dashboard supports filtering the displayed accident information using lookup data retrieved from the backend.

---

# Dashboard Data Flow

The frontend loads the main accident dataset and lookup tables in parallel:

```text
loadDashboardData()
        ↓
Promise.all()
   ↙           ↘
/dashboard   /lookup-data
   ↘           ↙
 Accident data + lookup data
              ↓
       Lookup mappings
              ↓
     KPI calculations
              ↓
 Heatmap / Charts / Map
              ↓
          Filters
```

Lookup tables are used to translate stored database codes into human-readable values, such as accident types and accident times.

---

# Database

The application uses a **MySQL** database accessed through SQLAlchemy.

The main accident-related data includes:

* General accident information
* Object-related accidents
* Pedestrian-related accidents
* Prediction history
* Accident type lookup data
* City lookup data
* Accident hour lookup data

SQLAlchemy provides the ORM layer between Python classes and MySQL tables.

---

# Database Configuration

Create a local `config.ini` based on:

```text
config.ini.example
```

Configure the MySQL connection information:

```ini
[mysql]
host=localhost
user=YOUR_USERNAME
password=YOUR_PASSWORD
database=YOUR_DATABASE
```

Do not commit real database credentials to a public repository.

---

# Installation

Clone the repository and enter the project directory:

```bash
git clone <repository-url>
cd FinalProject
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Install the required packages:

```bash
pip install -r requirements.txt
```

---

# Running the Application

Start the FastAPI backend:

```bash
python main.py
```

The backend runs by default at:

```text
http://127.0.0.1:8000
```

FastAPI Swagger documentation is available at:

```text
http://127.0.0.1:8000/docs
```

The frontend is also served directly by FastAPI at:

```text
http://127.0.0.1:8000/ui/
```

---

# CORS

The backend uses FastAPI's `CORSMiddleware` to allow the frontend to communicate with the API when the frontend and backend are served from different origins during development.

---

# Model Startup

FastAPI uses a lifespan function during application startup.

If:

```text
accident_model.cbm
```

already exists, the model is loaded into memory when the server starts.

```text
FastAPI startup
      ↓
load_model_from_disk()
      ↓
accident_model.cbm
      ↓
Model Store
      ↓
Model ready for prediction
```

---

# Requirements

Main Python dependencies:

```text
fastapi
uvicorn[standard]
sqlalchemy
pymysql
pandas
numpy
scikit-learn
catboost
pyproj
pydantic
```

Install them using:

```bash
pip install -r requirements.txt
```

---

# Summary

RoadAI combines data analysis, Machine Learning and web development into a single road accident analysis system.

The project provides:

* MySQL-based accident data management
* REST API built with FastAPI
* SQLAlchemy ORM architecture
* CatBoost accident severity prediction
* Model evaluation and visualization
* Prediction history
* Interactive road accident dashboard
* Geographic accident visualization
* Dynamic lookup-based filters
* Persistent CatBoost model storage

The system demonstrates the complete flow from historical accident data to preprocessing, Machine Learning training, prediction, evaluation and interactive visualization.

## Notes

- Severity labels must be exactly: `קלה`, `קשה`, `קטלנית`.  
- Latitude/Longitude fields expect **ITM-style** values.  
- Train once (Model page) before predicting if no `.cbm` file exists.  
- Frontend talks to FastAPI over REST only — no React build step.
