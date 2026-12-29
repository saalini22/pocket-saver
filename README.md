# 🐼 Pocket Saver

Pocket Saver is a smart expense tracker web app built for college students with Python and Streamlit. It logs daily expenses, compares yesterday vs. today spending, triggers 15th-day savings target reminders (with an optional daily cut hint), and suggests category-based saving tips.
## Live Demo

https://pocket-saver-3dlierrfuoghggmt4zqocu.streamlit.app/

## Tech Stack
- **Python**
- **Streamlit** (interactive UI, sidebar controls, date-wise history & CSV backup)
- **Pandas** (date filtering, totals, category summaries & CSV export)
- **JSON (`pathlib`)** (local auto-save history in `pocket_saver_history.json`)

## Project Structure
- `app.py` — Streamlit app with expense form, summary metrics, 15-day reminder, smart tips, date-wise history & CSV backup
- `requirements.txt` — Python dependencies
- `README.md` — Project documentation
- `.streamlit/config.toml` — Streamlit theme configuration

## Storage & Data Notes
- **Local PC**: Auto-saves entries to `pocket_saver_history.json` across restarts (no login or Google Sheet required).
- **Streamlit Cloud**: Ephemeral containers can reset local files on restart, so use **Backup CSV** before updates.

## How to Run
```powershell
py -m pip install -r requirements.txt
py -m streamlit run app.py
