```markdown
<p align="center">
  <img src="datalens_icon.png" alt="DataLens icon" width="140">
</p>

<h1 align="center">DataLens</h1>

<p align="center">
  <strong>Look closer. Every dataset has a story worth finding.</strong>
</p>

<p align="center">
  <a href="https://datalens-studio.streamlit.app/">
    <img src="https://img.shields.io/badge/🚀_Live_Demo-Open_DataLens-008080?style=for-the-badge" alt="Live Demo">
  </a>
</p>

---

DataLens is an interactive data analytics dashboard built with Python and Streamlit. Upload a file, clean it, filter it and explore it visually, without writing any code.

## 🚀 Live Demo

**Try DataLens here:** [https://datalens-studio.streamlit.app/](https://datalens-studio.streamlit.app/)

Explore datasets, create visualizations and perform data analysis directly in your browser.

## ✨ Features

- **Accounts:** Register, log in, change your password and see your upload history.
- **File support:** CSV, XML, XLSX and JSON, with an upload limit of 2 GB.
- **Cleaning:** Drop duplicate rows and drop or fill missing values.
- **Filtering:** Sliders for numbers, multi-select for categories, and text search.
- **Overview:** Automatic charts for the loaded data.
- **14 chart types:** Bar, Line, Area, Scatter, Bubble, 3D Scatter, Histogram, Box, Violin, Density Heatmap, Pie, Treemap, Sunburst and Funnel.
- **Analysis:** Summary statistics, correlation heatmap and group-by.
- **Export:** Data as CSV or Excel, charts as HTML, and group-by results as CSV.
- **Themes:** White, Black, Red and Space.

## 🛠️ Tech Stack

- Python
- Streamlit
- pandas
- NumPy
- Plotly
- SQLite

## ⚙️ Getting Started

You need Python 3 installed.

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the application

**Windows:** Double-click `run.bat`.

**macOS or Linux:**

```bash
streamlit run app.py --server.maxUploadSize 2048 --server.maxMessageSize 500
```

### 3. Open DataLens

Open `http://localhost:8501`, create an account and log in.

To try it without a file, click **Sample** in the sidebar.

## 📁 Project Files

| File | Purpose |
|---|---|
| `app.py` | The whole application |
| `requirements.txt` | Python packages |
| `run.bat` | Windows launcher with the 2 GB limit |
| `datalens_icon.png` | Browser tab icon |
| `datalens_logo.png` | Logo for light backgrounds |
| `datalens_logo_for_dark.png` | Logo for dark backgrounds |
| `users.db` | Created on first run, stores accounts and upload history |

## 🔒 Security

Passwords are stored as salted PBKDF2-SHA256 hashes, never as plain text.

The app has no login attempt limit or password reset, so add those and use HTTPS before putting it online.

Do not upload `users.db` to a public repository.

## ⚠️ Limitations

- **Large files:** 2 GB is the upload limit, not a guarantee. A file that size can need 8–16 GB of RAM or more. CSV works best.
- **Excel:** One sheet holds about 1 million rows, and only the first sheet is read.
- **Big datasets:** The table shows the first 1,000 rows. Some charts use a random sample of 20,000 rows.
- **Themes:** The theme setting is shared by everyone using the same running server.

## 📄 License

This project is licensed under the MIT License.

---

<p align="center">
  <strong>DataLens — Turn raw data into visual insights.</strong>
</p>

<p align="center">
  <a href="https://datalens-studio.streamlit.app/">🚀 Launch DataLens</a>
</p>
```
