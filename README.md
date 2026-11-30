# SmartReco AI – Hybrid Product Recommendation System

A runnable MCA-level full-stack project demonstrating a recommendation engine built by you:
- **Content-based filtering:** TF-IDF vectorization and cosine similarity over product text.
- **Collaborative signal:** user-user similarity from recorded product interactions.
- **Hybrid ranking:** combines content, collaborative and popularity signals.
- **Web application:** Flask + SQLite + HTML/CSS/JavaScript.

This is a practical educational recommender, not a pre-trained commercial AI service. It trains its content model from the local product catalogue when the app starts and refreshes after interactions.

## Requirements
- Python 3.10 or newer
- Internet connection for the first installation (to install Flask and scikit-learn)
- Windows, macOS or Linux

## Run on Windows
1. Extract `SmartReco_AI.zip`.
2. Open the extracted `SmartReco_AI` folder.
3. Double-click `run_windows.bat`.
4. Wait for dependencies to install and Flask to start.
5. Open **http://127.0.0.1:5000** in your browser.

Or run manually in PowerShell:
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```
If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again.

## Run on macOS/Linux
```bash
chmod +x run_mac_linux.sh
./run_mac_linux.sh
```

## How to use
1. Click **Set username** and enter a username (no password/authentication in this demo).
2. Browse products and open a product.
3. Click **View**, **Like**, or **Buy (demo)** to record interactions.
4. Return to Home: recommendations update from your activity.
5. Visit **/admin** for catalogue and interaction statistics.
6. Click **Train model** on the admin page to retrain the local model.

## Project structure
```text
SmartReco_AI/
├── app.py
├── database.py
├── recommender.py
├── requirements.txt
├── run_windows.bat
├── run_mac_linux.sh
├── templates/
├── static/
└── smartreco.db   # created automatically on first run
```

## Model details
- Product documents are built from name + category + description.
- TF-IDF converts product text into numerical vectors.
- Cosine similarity measures product-to-product similarity.
- Collaborative scoring finds other users with overlapping interactions.
- Hybrid score = 0.65 content + 0.25 collaborative + 0.10 popularity (normalized).
- Interaction weights: view=1, like=3, buy=5.

## Important academic note
The demo uses a small seeded catalogue so it runs immediately. For a research-quality evaluation, add a larger public dataset (for example MovieLens for movie recommendations or an e-commerce interaction dataset), split interactions into train/test sets, and report Precision@K, Recall@K, MAP@K and NDCG@K. Do not describe the demo as a production recommender or claim a measured accuracy without running a proper evaluation.

## Troubleshooting
- `python` not found: install Python 3.10+ and select **Add Python to PATH**, then reopen the terminal.
- Port 5000 busy: change `port=5000` at the bottom of `app.py` to `port=5001`.
- Install errors: update pip using `python -m pip install --upgrade pip`.
