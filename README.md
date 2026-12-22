<p align="center"><img src="datalens_icon.png" alt="DataLens icon" width="140"></p>

<h1 align="center">DataLens</h1>

> **Look closer. Every dataset has a story worth finding.**

DataLens is a data dashboard built with Python and Streamlit. Upload a file, clean it, filter it and explore it visually, without writing any code.

## Features

- **Accounts:** register, log in, change your password and see your upload history
- **File support:** CSV, XML, XLSX and JSON, with an upload limit of 2 GB
- **Cleaning:** drop duplicate rows and drop or fill missing values
- **Filtering:** sliders for numbers, multi-select for categories, and text search
- **Overview:** automatic charts for the loaded data
- **14 chart types:** Bar, Line, Area, Scatter, Bubble, 3D scatter, Histogram, Box, Violin, Density heatmap, Pie, Treemap, Sunburst, Funnel
- **Analysis:** summary statistics, correlation heatmap and group-by
- **Export:** data as CSV or Excel, charts as HTML, group-by results as CSV
- **Themes:** White, Black, Red and Space

## Getting started

You need Python 3 installed.

```bash
pip install -r requirements.txt
```

**Windows:** double-click `run.bat`.

**macOS or Linux:**

```bash
streamlit run app.py --server.maxUploadSize 2048 --server.maxMessageSize 500
```

Then open `http://localhost:8501`, create an account and log in. To try it without a file, click **Sample** in the sidebar.

## Project files

| File | Purpose |
|---|---|
| `app.py` | The whole application |
| `requirements.txt` | Python packages |
| `run.bat` | Windows launcher with the 2 GB limit |
| `datalens_icon.png` | Browser tab icon |
| `datalens_logo.png` | Logo for light backgrounds |
| `datalens_logo_for_dark.png` | Logo for dark backgrounds |
| `users.db` | Created on first run, stores accounts and upload history |

## Tech stack

Streamlit, pandas, NumPy, Plotly and SQLite.

## Security

Passwords are stored as salted PBKDF2-SHA256 hashes, never as plain text. The app has no login attempt limit or password reset, so add those and use HTTPS before putting it online. Do not upload `users.db` to a public repository.

## Limitations

- **Large files:** 2 GB is the upload limit, not a guarantee. A file that size can need 8–16 GB of RAM or more. CSV works best.
- **Excel:** one sheet holds about 1 million rows, and only the first sheet is read.
- **Big datasets:** the table shows the first 1,000 rows. Some charts use a random sample of 20,000 rows.
- **Themes:** the theme setting is shared by everyone using the same running server.
