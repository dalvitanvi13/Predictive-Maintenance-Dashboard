# Predictive Maintenance Dashboard with Real-Time Alerts

A complete academic prototype that simulates industrial sensor readings, predicts equipment failure risk with a Random Forest classifier, stores readings and alerts in SQLite, and displays trends in a Flask web dashboard.

## Features

- Simulated temperature, vibration and pressure sensor stream (new reading every 4 seconds).
- Scikit-learn Random Forest model that estimates failure risk.
- Equipment health score and Healthy / Warning / Critical status.
- SQLite storage for readings and alerts.
- Live dashboard metrics and Chart.js trend graph.
- Alert history and acknowledge action.
- JSON API endpoints for readings, history, summary and alerts.

## Requirements

- Python 3.10 or newer
- Internet connection the first time the dashboard is opened if Chart.js is loaded from its CDN.

## Setup on Windows

1. Extract the ZIP file.
2. Open the extracted `Predictive-Maintenance-Dashboard` folder.
3. Open Command Prompt or VS Code terminal in that folder.
4. Create a virtual environment:

   ```bash
   python -m venv venv
   ```

5. Activate it:

   ```bash
   venv\Scripts\activate
   ```

6. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

7. Train the demo model:

   ```bash
   python train_model.py
   ```

8. Start the dashboard:

   ```bash
   python app.py
   ```

9. Open this address in your browser:

   `http://127.0.0.1:5000`

## Setup on macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python train_model.py
python app.py
```

Then open `http://127.0.0.1:5000`.

## Project architecture

1. **Data generation:** `generate_sensor_reading()` simulates incoming equipment measurements.
2. **Prediction:** `train_model.py` trains a Random Forest classifier using generated example labels.
3. **Processing:** `app.py` evaluates the new sensor values, calculates a health score and assigns a status.
4. **Storage:** SQLite stores every reading and generated alert.
5. **Visualization:** `dashboard.html`, `style.css` and `dashboard.js` display metrics, trends and alerts.
6. **Notification workflow:** Warning or Critical readings create alert records. A user can acknowledge an alert.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/reading` | Generate, evaluate and store a new sensor reading |
| GET | `/api/history` | Return the latest 20 readings |
| GET | `/api/alerts` | Return the latest 30 alerts |
| GET | `/api/summary` | Return dashboard KPI counts |
| POST | `/api/alerts/<id>/acknowledge` | Acknowledge an alert |

## Dataset and machine-learning note

The model is trained on synthetic sensor data because no real equipment dataset was supplied. Its labels are generated from demonstration thresholds. Therefore, the reported model performance is only a software demonstration and must not be interpreted as real-world predictive accuracy. A production solution needs representative historical sensor data, verified failure labels, time-aware validation, model monitoring, and domain-expert-approved alert thresholds.

## Suggested future improvements

- Connect a real sensor gateway using MQTT or an industrial protocol.
- Use a streaming platform such as Kafka for high-volume data.
- Add user authentication and role-based access.
- Send email/SMS notifications through an approved service.
- Add equipment selection, maintenance logs and downloadable reports.
- Evaluate false alarms, missed failures, precision, recall and lead time on real labelled data.

## GitHub upload instructions

1. Sign in at https://github.com and select **New repository**.
2. Enter a repository name such as `predictive-maintenance-dashboard`.
3. Choose Public or Private, then create the repository.
4. On the repository page, select **Add file → Upload files**.
5. Extract this ZIP on your computer. Open the project folder and select the project files and folders (not the outer ZIP file).
6. Drag them into GitHub's upload area.
7. Add a commit message such as `Add predictive maintenance dashboard project`.
8. Select **Commit changes**.
9. Copy the repository URL from your browser address bar to share your project.

### Optional Git commands

Run these from the extracted project folder after creating an empty GitHub repository:

```bash
git init
git add .
git commit -m "Add predictive maintenance dashboard"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/predictive-maintenance-dashboard.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.

## Files to avoid uploading

The `.gitignore` file excludes the virtual environment, generated database, model binary and Python cache. GitHub should contain the source code and dataset, not your local runtime environment.
