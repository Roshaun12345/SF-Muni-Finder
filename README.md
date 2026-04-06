# MuniNow

**Live demo:** https://sf-muni-finder.onrender.com

A real-time bus arrival tracker for the San Francisco Muni transit system. Search for any stop by name and see live arrival times, route info, and wait times for all upcoming buses.

## Features

- Live arrival times pulled from the [511 SF Bay API](https://511.org/open-data/transit)
- Stop name autocomplete search
- Auto-refreshing arrival display (no page reloads)
- Browsable directory of all Muni stops with client-side search
- Timezone-aware wait time calculation (SF local time)

## Tech Stack

- **Backend:** Python, Flask
- **Frontend:** HTML, CSS, Bootstrap 5, vanilla JavaScript
- **API:** 511.org Transit API
- **Other:** pytz for timezone handling, python-dotenv for config

## Getting Started

**1. Clone the repo**
```bash
git clone https://github.com/Roshaun12345/SF-Muni-Finder.git
cd SF-Muni-Finder
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Set up environment variables**

Create a `.env` file in the project root:
```
API_KEY=your_511_api_key
SECRET_KEY=your_flask_secret_key
```

You can get a free 511 API key at [511.org](https://511.org/open-data/token).

**4. Run the app**
```bash
python main.py
```

Then open `http://localhost:5000` in your browser.
