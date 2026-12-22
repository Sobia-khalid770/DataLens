import hashlib
import hmac
import io
import os
import re
import sqlite3
from contextlib import closing
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="DataLens", page_icon="datalens_icon.png" if os.path.exists("datalens_icon.png") else "🔍", layout="wide", initial_sidebar_state="expanded")

DB_PATH = "users.db"
PREVIEW_ROWS = 1_000    # rows sent to the browser
CHART_POINTS = 20_000   # points drawn in a chart

px.defaults.color_discrete_sequence = ["#0F766E", "#3B5BA9", "#D99A2B", "#C2604F", "#6B8F71", "#7A6C9D"]
px.defaults.template = "plotly_white"
TAGLINE = "Look closer. Every dataset has a story worth finding."

# name: (base, background, sidebar/boxes, text, accent, text on accent, page image)
THEMES = {
    "⚪ White": ("light", "#FFFFFF", "#F0F3F7", "#14202E", "#0F6E68", "#FFFFFF", "none"),
    "⚫ Black": ("dark", "#000000", "#17181B", "#F2F2F2", "#E8E8E8", "#000000", "none"),
    "🔴 Red": ("dark", "#1F0A0D", "#35131A", "#FFF1F1", "#C62F3B", "#FFFFFF",
              "linear-gradient(160deg,#3A0E15,#1F0A0D 60%)"),
    "🌌 Space": ("dark", "#0B1026", "#171E3D", "#EDF0FF", "#8EA2FF", "#0B1026",
                "radial-gradient(1px 1px at 20px 30px,#fff,transparent),"
                "radial-gradient(1px 1px at 120px 90px,#cdd,transparent),"
                "radial-gradient(2px 2px at 70px 160px,#aab4ff,transparent)"),
}


def apply_theme():
    name = st.sidebar.radio("🎨 Theme", list(THEMES), key="theme", horizontal=True)
    base, bg, box, text, accent, on_accent, image = THEMES[name]
    px.defaults.template = "plotly_white" if base == "light" else "plotly_dark"

    # Streamlit's own theme (tables, charts, menus). It is shared by everyone using this server.
    wanted = {"base": base, "backgroundColor": bg, "secondaryBackgroundColor": box,
              "textColor": text, "primaryColor": accent}
    changed = False
    for option, value in wanted.items():
        if st._config.get_option(f"theme.{option}") != value:
            st._config.set_option(f"theme.{option}", value)
            changed = True
    if changed:
        st.rerun()

    size = "200px 200px" if "Space" in name else "cover"
    st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;600;800&display=swap');
.stApp {{background-color: {bg}; background-image: {image}; background-size: {size}; color: {text};}}
[data-testid="stHeader"] {{background: {bg}; color: {text};}}
[data-testid="stSidebar"] {{background: {box};}}
.stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label, [data-testid="stMetricValue"],
[data-testid="stHeader"] button, [data-testid="stSidebarCollapseButton"] button {{color: {text} !important;}}
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="select"] > div,
[data-testid="stFileUploaderDropzone"] {{background: {box} !important; color: {text} !important;
  border: 1px solid {accent} !important;}}
[data-testid="stSidebar"] [data-baseweb="input"], [data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {{background: {bg} !important;}}
input {{color: {text} !important; -webkit-text-fill-color: {text} !important; caret-color: {text};}}
[data-testid="stFileUploaderDropzone"] *, [data-baseweb="input"] button {{color: {text} !important;}}
[data-baseweb="popover"] ul, [data-baseweb="popover"] li {{background: {box} !important; color: {text} !important;}}
.stApp [data-testid^="stBaseButton-secondary"], .stApp [data-testid^="stBaseButton-primary"],
.stApp .stButton button, .stApp .stDownloadButton button, .stApp .stFormSubmitButton button {{
  background: {accent} !important; border: 1px solid {accent} !important;}}
.stApp button[data-testid^="stBaseButton"] *, .stApp .stButton button *,
.stApp .stDownloadButton button *, .stApp .stFormSubmitButton button * {{color: {on_accent} !important;}}
.stApp button[data-testid^="stBaseButton"]:hover {{filter: brightness(1.15);}}
button[data-baseweb="tab"][aria-selected="true"] p {{color: {accent} !important; font-weight: 700;}}
h1, h2, h3, .brand, .tagline {{font-family: 'Sora', sans-serif;}}
.brand {{display: flex; justify-content: center; align-items: center; gap: .4em;
  font-size: clamp(2rem,5vw,3.2rem); font-weight: 800;}}
.lens {{width: .7em; height: .7em; border: .13em solid {accent}; border-radius: 50%; position: relative;}}
.lens::after {{content: ""; position: absolute; width: .13em; height: .38em; background: {accent};
  right: -.1em; bottom: -.27em; transform: rotate(-45deg); border-radius: 1em;}}
.tagline {{text-align: center; margin-bottom: 1.2em; animation: focus 1.6s ease-out;}}
@keyframes focus {{from {{filter: blur(8px); opacity: 0;}}}}
@media (prefers-reduced-motion: reduce) {{.tagline {{animation: none;}}}}
[data-testid="stMetric"] {{background: {box}; padding: 14px 16px; border-radius: 12px; border-top: 4px solid {accent};}}
.brand.start {{justify-content: flex-start;}}
.headline {{font-family: 'Sora', sans-serif; font-size: clamp(1.5rem,2.6vw,2.3rem); line-height: 1.3;
  font-weight: 600; margin: .6em 0; max-width: 18em; animation: focus 1.6s ease-out;}}
[data-testid="stForm"] {{background: {bg}; border: 1px solid {accent}; border-top: 5px solid {accent};
  border-radius: 16px; padding: 1.8rem; box-shadow: 0 18px 50px rgba(0,0,0,.18);}}
.features {{margin-top: 2rem; max-width: 34rem;}}
.feature {{display: flex; flex-direction: column; gap: .2rem; padding: 1rem 0 1rem 1.2rem;
  border-left: 3px solid {accent}; margin-bottom: .9rem;}}
.feature b {{font-family: 'Sora', sans-serif; font-weight: 600; font-size: 1.05rem;}}
.feature span {{opacity: .75;}}
[data-testid="stSidebarCollapseButton"] * {{color: {text} !important;}}
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&display=swap');
h1, h2, h3, .brand, .headline, .feature b {{font-family: 'Bricolage Grotesque', sans-serif !important;}}
.headline {{font-weight: 800; letter-spacing: -.02em; text-decoration: underline; text-decoration-color: {accent};
  text-decoration-thickness: .12em; text-underline-offset: .18em;}}
.feature {{background: {box}; border: 2px solid {text}; border-radius: 18px; box-shadow: 5px 5px 0 {accent};
  padding: .85rem 1.1rem;}}
[data-testid="stForm"] {{border: 2px solid {text}; border-radius: 24px; box-shadow: 9px 9px 0 {accent};}}
.stApp button[data-testid^="stBaseButton"] {{border-radius: 999px; font-weight: 700; transition: transform .15s;}}
.stApp button[data-testid^="stBaseButton"]:hover {{transform: translateY(-2px);}}
</style>""", unsafe_allow_html=True)


def hero():
    st.markdown(f"<div class='brand'><span class='lens'></span>DataLens</div><div class='tagline'>{TAGLINE}</div>",
                unsafe_allow_html=True)


# ---------------- Database and login ----------------
def run(sql, params=(), one=False):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        cur = conn.execute(sql, params)
        row = cur.fetchone() if one else None
        conn.commit()
        return row


def init_db():
    run("""CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT,
           username TEXT UNIQUE NOT NULL, email TEXT NOT NULL, salt BLOB NOT NULL,
           pw_hash BLOB NOT NULL, created TEXT NOT NULL)""")
    run("""CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY AUTOINCREMENT,
           username TEXT NOT NULL, filename TEXT NOT NULL, n_rows INTEGER, n_cols INTEGER,
           uploaded TEXT NOT NULL)""")


def now():
    return datetime.now().isoformat(timespec="seconds")


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)


def register_user(username, email, password, confirm):
    username, email = username.strip(), email.strip()
    if not re.fullmatch(r"[A-Za-z0-9_]{3,20}", username):
        return False, "Username must be 3-20 characters: letters, numbers or underscore."
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return False, "Please enter a valid email address."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    if password != confirm:
        return False, "Passwords do not match."
    salt = os.urandom(16)
    try:
        run("INSERT INTO users (username, email, salt, pw_hash, created) VALUES (?,?,?,?,?)",
            (username, email, salt, hash_password(password, salt), now()))
    except sqlite3.IntegrityError:
        return False, "That username is already taken."
    return True, "Account created! You can log in now."


def check_login(username, password):
    row = run("SELECT salt, pw_hash FROM users WHERE username = ?", (username.strip(),), one=True)
    return bool(row) and hmac.compare_digest(hash_password(password, row[0]), row[1])


def change_password(username, old, new, confirm):
    if not check_login(username, old):
        return False, "Current password is incorrect."
    if len(new) < 6:
        return False, "New password must be at least 6 characters."
    if new != confirm:
        return False, "New passwords do not match."
    salt = os.urandom(16)
    run("UPDATE users SET salt = ?, pw_hash = ? WHERE username = ?",
        (salt, hash_password(new, salt), username))
    return True, "Password updated."


def auth_page():
    left, _, right = st.columns([1.2, 0.15, 1], vertical_alignment="center")
    features = [
        ("📂 Drop your file", "CSV, XML, Excel or JSON. Up to 2 GB, no stress."),
        ("🧹 Clean up the mess", "Bye duplicates and blanks. Keep only the rows you care about."),
        ("✨ Get the tea", "14 chart types that show what your data is really saying."),
    ]
    rows = "".join(f"<div class='feature'><b>{title}</b><span>{text}</span></div>" for title, text in features)
    with left:
        st.markdown(f"<div class='brand start'><span class='lens'></span>DataLens</div>"
                    f"<div class='headline'>{TAGLINE}</div><div class='features'>{rows}</div>",
                    unsafe_allow_html=True)
    with right:
        login_tab, reg_tab = st.tabs(["🔑 Log in", "📝 Create account"])
        with login_tab, st.form("login_form"):
            st.subheader("Hey, welcome back 👋")
            u = st.text_input("Username")
            p = st.text_input("Password", type="password")
            if st.form_submit_button("Let’s go", width="stretch"):
                if check_login(u, p):
                    st.session_state.user = u.strip()
                    st.rerun()
                st.error("Invalid username or password.")
        with reg_tab, st.form("register_form"):
            st.subheader("New here? Join in ✨")
            ru = st.text_input("Choose a username")
            mail = st.text_input("Email")
            rp = st.text_input("Password (min 6 characters)", type="password")
            rc = st.text_input("Confirm password", type="password")
            if st.form_submit_button("Create account", width="stretch"):
                ok, msg = register_user(ru, mail, rp, rc)
                (st.success if ok else st.error)(msg)
                if ok:
                    st.balloons()


# ---------------- Data ----------------
@st.cache_resource(max_entries=1, show_spinner="Reading your file. Large files can take a few minutes...")
def load_file(file_id, name, _file):
    # Reads straight from the upload, so a huge file is not copied again
    _file.seek(0)
    name = name.lower()
    if name.endswith(".csv"):
        try:
            return pd.read_csv(_file, engine="pyarrow")  # much faster on big files
        except Exception:
            _file.seek(0)
            return pd.read_csv(_file, low_memory=False)
    if name.endswith(".xml"):
        try:
            return pd.read_xml(_file)
        except Exception:
            _file.seek(0)
            return pd.read_xml(_file, parser="etree")
    if name.endswith(".xlsx"):
        return pd.read_excel(_file)
    if name.endswith(".json"):
        return pd.read_json(_file)
    raise ValueError("Unsupported file type")


@st.cache_data
def sample_data():
    rng = np.random.default_rng(42)
    n = 300
    df = pd.DataFrame({
        "Date": pd.date_range("2025-01-01", periods=n),
        "Region": rng.choice(["North", "South", "East", "West"], n),
        "Product": rng.choice(["Laptop", "Phone", "Tablet", "Monitor", "Keyboard"], n),
        "Units": rng.integers(1, 50, n),
        "Price": rng.choice([9.99, 19.99, 49.99, 99.99], n),
    })
    df.loc[rng.choice(n, 10, replace=False), "Units"] = np.nan
    df["Revenue"] = (df["Units"] * df["Price"]).round(2)
    return df


def dashboard():
    user = st.session_state.user
    st.session_state.setdefault("flt_ver", 0)
    st.session_state.setdefault("use_sample", False)
    st.session_state.setdefault("logged", set())

    bar = st.sidebar
    bar.markdown(f"### 👋 Welcome, **{user}**")
    if bar.button("🚪 Logout", width="stretch"):
        theme = st.session_state.theme
        st.session_state.clear()
        st.session_state.theme = theme
        st.rerun()
    bar.header("1. Data")
    file = bar.file_uploader("Upload CSV, XML, XLSX or JSON (up to 2 GB)", type=["csv", "xml", "xlsx", "json"])
    b1, b2 = bar.columns(2)
    if b1.button("🧪 Sample", width="stretch"):
        st.session_state.use_sample = True
    if b2.button("🗑️ Clear", width="stretch"):
        st.session_state.use_sample = False
        st.session_state.flt_ver += 1
        st.rerun()

    df = source = None
    if file:
        try:
            df = load_file(file.file_id, file.name, file).copy(deep=False)
        except MemoryError:
            st.error("This computer ran out of memory. Try a smaller file or a machine with more RAM.")
            st.stop()
        except Exception as e:
            st.error(f"Could not read the file: {e}")
            st.stop()
        source = file.name
        if file.file_id not in st.session_state.logged:
            run("INSERT INTO history (username, filename, n_rows, n_cols, uploaded) VALUES (?,?,?,?,?)",
                (user, file.name, len(df), df.shape[1], now()))
            st.session_state.logged.add(file.file_id)
            st.toast(f"Loaded {len(df):,} rows", icon="🎉")
    elif st.session_state.use_sample:
        df, source = sample_data().copy(), "sample_data"

    hero()
    tab_dash, tab_account = st.tabs(["📊 Dashboard", "👤 My Account"])
    with tab_account:
        account_tab(user)
    with tab_dash:
        if df is None:
            st.info("👈 Upload a file or click **Sample** in the sidebar to get started.")
        else:
            dashboard_body(df, source)


def dashboard_body(df, source):
    ver = st.session_state.flt_ver
    bar = st.sidebar

    bar.header("2. Clean")
    if bar.checkbox("Drop duplicate rows", key=f"dup_{ver}"):
        df = df.drop_duplicates()
    missing = bar.selectbox("Missing values", ["Keep as is", "Drop rows with missing", "Fill numeric with mean",
                            "Fill numeric with median", "Fill text with 'Unknown'"], key=f"miss_{ver}")
    nums = df.select_dtypes("number").columns
    texts = df.select_dtypes(include=["object", "string"]).columns
    if missing == "Drop rows with missing":
        df = df.dropna()
    elif missing == "Fill numeric with mean":
        df[nums] = df[nums].fillna(df[nums].mean())
    elif missing == "Fill numeric with median":
        df[nums] = df[nums].fillna(df[nums].median())
    elif missing == "Fill text with 'Unknown'":
        df[texts] = df[texts].fillna("Unknown")

    bar.header("3. Filter")
    if bar.button("🔄 Reset all filters", width="stretch"):
        st.session_state.flt_ver += 1
        st.rerun()
    base = df
    for col in base.columns:
        s = base[col]
        if pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s) and s.notna().any():
            lo, hi = float(s.min()), float(s.max())
            if lo < hi:
                sel = bar.slider(str(col), lo, hi, (lo, hi), key=f"s_{col}_{ver}")
                if sel != (lo, hi):
                    df = df[df[col].isna() | df[col].between(*sel)]
        elif not pd.api.types.is_datetime64_any_dtype(s) and s.nunique() <= 30:
            sel = bar.multiselect(str(col), sorted(s.dropna().astype(str).unique()), key=f"m_{col}_{ver}")
            if sel:
                df = df[df[col].astype(str).isin(sel)]

    numeric_cols = df.select_dtypes("number").columns.tolist()
    all_cols = df.columns.tolist()
    st.caption(f"Source: **{source}**")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rows", f"{len(df):,}")
    c2.metric("Columns", len(all_cols))
    c3.metric("Missing cells", f"{int(df.isnull().sum().sum()):,}")
    c4.metric("Numeric columns", len(numeric_cols))
    if df.empty:
        st.warning("No rows match the current filters. Try **Reset all filters**.")
        return

    t_over, t_data, t_sum, t_chart, t_corr, t_group = st.tabs(
        ["✨ Overview", "📄 Data", "📈 Summary", "🎨 Charts", "🔥 Correlation", "🧮 Group-by"])

    with t_over:
        overview(df, numeric_cols)

    with t_data:
        search = st.text_input("🔍 Search in table", placeholder="Type to filter rows by any text...")
        view = df
        if search:
            mask = np.zeros(len(df), dtype=bool)
            for col in all_cols:  # one column at a time to save memory
                mask |= df[col].astype(str).str.contains(search, case=False, na=False, regex=False).to_numpy(dtype=bool)
            view = df[mask]
            st.caption(f"{len(view):,} matching rows")
        st.dataframe(view.head(PREVIEW_ROWS), width="stretch")
        if len(view) > PREVIEW_ROWS:
            st.caption(f"Showing the first {PREVIEW_ROWS:,} of {len(view):,} rows. Downloads include all of them.")
        fmts = ["CSV", "Excel"] if len(view) < 1_048_576 else ["CSV"]
        fmt = st.radio("Download format", fmts, horizontal=True)
        if st.button("📦 Prepare download"):
            out_buf = io.BytesIO()
            if fmt == "CSV":
                view.to_csv(out_buf, index=False)
            else:
                view.to_excel(out_buf, index=False)
            ext = "csv" if fmt == "CSV" else "xlsx"
            st.download_button(f"⬇️ Download {fmt}", out_buf.getvalue(), f"cleaned_data.{ext}")

    with t_sum:
        left, right = st.columns(2)
        left.subheader("Column types")
        left.dataframe(df.dtypes.astype(str).rename("type"), width="stretch")
        right.subheader("Missing values per column")
        right.bar_chart(df.isnull().sum(), color="#0F766E")
        if numeric_cols:
            st.subheader("Descriptive statistics")
            st.dataframe(df[numeric_cols].describe().T, width="stretch")
        with st.expander("Show unique value counts"):
            pick = st.selectbox("Column", all_cols, key="vc_col")
            st.dataframe(df[pick].value_counts(dropna=False).head(PREVIEW_ROWS), width="stretch")

    with t_chart:
        chart_studio(df, numeric_cols, all_cols)

    with t_corr:
        if len(numeric_cols) >= 2:
            st.plotly_chart(px.imshow(df[numeric_cols].corr(), text_auto=".2f", color_continuous_scale="RdBu_r",
                                      zmin=-1, zmax=1), width="stretch")
        else:
            st.info("Need at least two numeric columns.")

    with t_group:
        if not numeric_cols:
            st.info("Need a numeric column to aggregate.")
            return
        g1, g2, g3 = st.columns(3)
        by = g1.selectbox("Group by", all_cols, key="gb")
        val = g2.selectbox("Value column", numeric_cols, key="gv")
        agg = g3.selectbox("Function", ["sum", "mean", "count", "min", "max", "median"])
        result = f"{agg} of {val}"
        grouped = df.groupby(by, dropna=False)[val]
        out = (grouped.sum(min_count=1) if agg == "sum" else grouped.agg(agg)).reset_index(name=result)
        st.dataframe(out.head(PREVIEW_ROWS), width="stretch")
        st.caption("The chart shows up to 50 of the largest groups.")
        st.plotly_chart(px.bar(out.nlargest(50, result), x=by, y=result, color=result,
                               color_continuous_scale="Teal"), width="stretch")
        st.download_button("⬇️ Download result (CSV)", out.to_csv(index=False).encode(),
                           "groupby_result.csv", "text/csv")


def overview(df, numeric_cols):
    """Charts built automatically from whatever data is loaded, following the filters."""
    data = df if len(df) <= CHART_POINTS else df.sample(CHART_POINTS, random_state=1)
    if len(df) > CHART_POINTS:
        st.caption(f"Based on a random sample of {CHART_POINTS:,} rows.")
    cats = [c for c in df.columns if c not in numeric_cols
            and not pd.api.types.is_datetime64_any_dtype(df[c]) and 1 < data[c].nunique() <= 30]
    dates = [c for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c])]
    left, right = st.columns(2)
    if numeric_cols:
        num = left.selectbox("Measure", numeric_cols, index=len(numeric_cols) - 1, key="ov_num")
        fig = px.histogram(data, x=num, marginal="box", title=f"How {num} is spread")
        left.plotly_chart(fig, width="stretch")
    if cats:
        cat = right.selectbox("Category", cats, key="ov_cat")
        counts = df[cat].astype(str).value_counts().reset_index()
        counts.columns = ["Value", "Rows"]
        right.plotly_chart(px.pie(counts, names="Value", values="Rows", hole=0.55, title=f"Share of rows by {cat}"),
                           width="stretch")
    if dates and numeric_cols:
        months = df[dates[0]].dt.strftime("%Y-%m")
        trend = df.groupby(months)[num].sum(min_count=1).reset_index()
        st.plotly_chart(px.area(trend, x=dates[0], y=num, markers=True, title=f"Monthly total of {num}"),
                        width="stretch")
    if not numeric_cols and not cats:
        st.info("No columns suit an automatic chart. Try the Charts tab.")


def chart_studio(df, numeric_cols, all_cols):
    kinds = ["Bar", "Line", "Area", "Scatter", "Bubble", "3D scatter", "Histogram", "Box", "Violin",
             "Density heatmap", "Pie", "Treemap", "Sunburst", "Funnel"]
    kind = st.selectbox("Chart type", kinds)
    if not numeric_cols and kind != "Histogram":
        st.warning("This chart needs a numeric column. Try Histogram.")
        return
    a, b, c = st.columns(3)
    x = a.selectbox("X axis / category", all_cols)
    y = b.selectbox("Y axis / value", numeric_cols) if numeric_cols else None
    color = c.selectbox("Color / second level", [None] + all_cols)
    title = f"{kind}: {x}" if kind == "Histogram" else f"{kind}: {y} by {x}"
    totals = kind in ("Bar", "Line", "Area", "Pie", "Treemap", "Sunburst", "Funnel")
    try:
        if totals:
            parts = kind in ("Area", "Pie", "Treemap", "Sunburst")  # parts of a whole must add up
            how = st.radio("Combine values by", ["sum", "count"] if parts else ["sum", "mean", "count", "max"],
                           horizontal=True)
            keys = list(dict.fromkeys(k for k in (x, color) if k is not None))
            if kind in ("Pie", "Funnel"):
                keys = [x]
            val = f"{how} of {y}"
            grouped = df.groupby(keys, dropna=False)[y]
            data = (grouped.sum(min_count=1) if how == "sum" else grouped.agg(how)).reset_index(name=val)
            data = data.dropna(subset=[val])
            if parts and kind != "Area" and (data[val] < 0).any():
                st.warning(f"Negative totals can't be shown in a {kind} chart, so they are left out. Use Bar to see them.")
                data = data[data[val] > 0]
            if len(data) > CHART_POINTS:
                data = data.nlargest(CHART_POINTS, val)
                st.caption("Showing the largest groups only.")
            hue = color if color in keys else None
            if kind == "Bar":
                mode = st.radio("Bar style", ["stack", "group"] if how in ("sum", "count") else ["group"], horizontal=True)
                fig = px.bar(data, x=x, y=val, color=hue, barmode=mode)
            elif kind == "Line":
                fig = px.line(data.sort_values(x), x=x, y=val, color=hue, markers=len(data) <= 100)
            elif kind == "Area":
                fig = px.area(data.sort_values(x), x=x, y=val, color=hue)
            elif kind == "Pie":
                data = data.sort_values(val, ascending=False).astype({x: str})
                data[x] = data[x].str.replace(" 00:00:00", "", regex=False).str.split("T00:00").str[0]
                if len(data) > 8:
                    rest = data.iloc[8:]
                    other = pd.DataFrame({x: [f"Other ({len(rest)} values)"], val: [rest[val].sum()]})
                    data = pd.concat([data.head(8), other], ignore_index=True)
                    st.info(f"{x} has many values, so the smaller ones are grouped as Other.")
                fig = px.pie(data, names=x, values=val, hole=0.45)
                fig.update_traces(textposition="inside", textinfo="percent+label" if len(data) <= 6 else "percent",
                                  textfont_size=15, sort=False)
                fig.update_layout(height=600, margin=dict(t=60, b=20, l=20, r=20))
            elif kind == "Funnel":
                fig = px.funnel(data.nlargest(20, val), x=val, y=x)
            else:
                data = data[data[val] > 0].astype({k: str for k in keys})
                draw = px.treemap if kind == "Treemap" else px.sunburst
                fig = draw(data, path=keys, values=val)
        else:
            data = df
            if len(df) > CHART_POINTS:
                data = df.sample(CHART_POINTS, random_state=1)
                st.caption(f"Drawn from a random sample of {CHART_POINTS:,} rows.")
            if kind == "Scatter":
                fig = px.scatter(data, x=x, y=y, color=color)
            elif kind == "Bubble":
                size = st.selectbox("Bubble size", numeric_cols)
                data = data[data[size] >= 0]
                fig = px.scatter(data, x=x, y=y, size=size, color=color)
            elif kind == "3D scatter":
                z = st.selectbox("Z axis", numeric_cols, index=len(numeric_cols) - 1)
                fig = px.scatter_3d(data, x=x, y=y, z=z, color=color)
            elif kind == "Histogram":
                bins = st.slider("Number of bins", 5, 100, 30)
                fig = px.histogram(data, x=x, color=color, nbins=bins)
            elif kind == "Box":
                fig = px.box(data, x=x, y=y, color=color)
            elif kind == "Violin":
                fig = px.violin(data, x=x, y=y, color=color, box=True)
            else:
                fig = px.density_heatmap(data, x=x, y=y, color_continuous_scale="Teal")
        fig.update_layout(title=title)
        st.plotly_chart(fig, width="stretch")
        st.download_button("⬇️ Download chart (HTML)", fig.to_html().encode(), "chart.html", "text/html")
    except Exception as e:
        st.warning(f"These columns don't work for a {kind} chart. Pick different ones. Details: {e}")


def account_tab(user):
    email, created = run("SELECT email, created FROM users WHERE username = ?", (user,), one=True)
    st.subheader("Profile")
    p1, p2, p3 = st.columns(3)
    p1.metric("Username", user)
    p2.metric("Email", email)
    p3.metric("Member since", created[:10])

    st.subheader("Upload history")
    with closing(sqlite3.connect(DB_PATH)) as conn:
        hist = pd.read_sql_query(
            "SELECT filename AS File, n_rows AS Rows, n_cols AS Columns, uploaded AS Uploaded "
            "FROM history WHERE username = ? ORDER BY id DESC", conn, params=(user,))
    if hist.empty:
        st.caption("No uploads yet.")
    else:
        st.dataframe(hist, width="stretch")
        if st.button("🧹 Clear my history"):
            run("DELETE FROM history WHERE username = ?", (user,))
            st.rerun()

    st.subheader("Change password")
    with st.form("pw_form", clear_on_submit=True):
        old = st.text_input("Current password", type="password")
        new = st.text_input("New password", type="password")
        conf = st.text_input("Confirm new password", type="password")
        if st.form_submit_button("Update password"):
            ok, msg = change_password(user, old, new, conf)
            (st.success if ok else st.error)(msg)


init_db()
apply_theme()
if "user" not in st.session_state:
    auth_page()
else:
    dashboard()