"""
FinanceIQ — AI-Powered Personal Finance Tracker
=================================================
Features:
  - Blue/white fintech UI (like reference screenshots)
  - Bank statement auto-import (CSV, Excel, PDF — all Indian banks)
  - Rule-based AI Chatbot (no API key needed)
  - Spending Forecast (linear regression)
  - Heatmap Calendar (GitHub-style)
  - Sankey Flow Chart
  - Anomaly Detection
  - Savings Goals
  - Cashflow Timeline
  - Weekly/Monthly Report Card with score
  - Mobile-optimized layout
  - Budget system, auto-category detection, filters

Run:     streamlit run app.py
Install: pip install streamlit pandas plotly pdfplumber openpyxl numpy
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import os
import json
from datetime import datetime, date, timedelta

# ─────────────────────────────────────────────
# PAGE CONFIG — must be first Streamlit call
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="FinanceIQ",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────
CSV_FILE    = "finance_data.csv"
BUDGET_FILE = "budget.txt"
GOALS_FILE  = "goals.json"

CATEGORIES = [
    "Food", "Travel", "Shopping", "Entertainment",
    "Health", "Education", "Utilities", "Rent",
    "Investment", "EMI", "Other"
]

CATEGORY_COLORS = {
    "Food": "#2563EB", "Travel": "#0EA5E9", "Shopping": "#6366F1",
    "Entertainment": "#8B5CF6", "Health": "#10B981", "Education": "#F59E0B",
    "Utilities": "#EF4444", "Rent": "#EC4899", "Investment": "#14B8A6",
    "EMI": "#F97316", "Other": "#94A3B8",
}

# 150+ Indian merchant/keyword → Category map
KEYWORD_MAP = {
    "zomato":"Food","swiggy":"Food","mcdonalds":"Food","mcdonald":"Food",
    "dominos":"Food","pizza":"Food","cafe":"Food","restaurant":"Food",
    "dunzo":"Food","blinkit":"Food","zepto":"Food","bigbasket":"Food",
    "groceries":"Food","grocery":"Food","kfc":"Food","burger":"Food",
    "starbucks":"Food","dhaba":"Food","instamart":"Food","jiomart":"Food",
    "milkbasket":"Food","haldiram":"Food","subway":"Food",
    "uber":"Travel","ola":"Travel","rapido":"Travel","flight":"Travel",
    "train":"Travel","bus":"Travel","irctc":"Travel","metro":"Travel",
    "petrol":"Travel","fuel":"Travel","taxi":"Travel","cab":"Travel",
    "makemytrip":"Travel","goibibo":"Travel","redbus":"Travel",
    "indigo":"Travel","airindia":"Travel","spicejet":"Travel",
    "amazon":"Shopping","flipkart":"Shopping","myntra":"Shopping",
    "nykaa":"Shopping","ajio":"Shopping","clothes":"Shopping",
    "meesho":"Shopping","snapdeal":"Shopping","tatacliq":"Shopping",
    "reliance":"Shopping","dmart":"Shopping","westside":"Shopping",
    "netflix":"Entertainment","prime":"Entertainment","hotstar":"Entertainment",
    "spotify":"Entertainment","movie":"Entertainment","games":"Entertainment",
    "bookmyshow":"Entertainment","youtube":"Entertainment","jiocinema":"Entertainment",
    "zee5":"Entertainment","sonyliv":"Entertainment",
    "gym":"Health","pharmacy":"Health","hospital":"Health","doctor":"Health",
    "medicine":"Health","apollo":"Health","medplus":"Health","1mg":"Health",
    "practo":"Health","netmeds":"Health","pharmeasy":"Health",
    "udemy":"Education","coursera":"Education","books":"Education",
    "school":"Education","tuition":"Education","college":"Education",
    "byju":"Education","unacademy":"Education","vedantu":"Education",
    "electricity":"Utilities","water":"Utilities","wifi":"Utilities",
    "internet":"Utilities","phone":"Utilities","recharge":"Utilities",
    "gas":"Utilities","jio":"Utilities","airtel":"Utilities","bsnl":"Utilities",
    "broadband":"Utilities","postpaid":"Utilities",
    "rent":"Rent","pg":"Rent","hostel":"Rent","maintenance":"Rent",
    "zerodha":"Investment","groww":"Investment","mutual fund":"Investment",
    "sip":"Investment","nps":"Investment","ppf":"Investment","fd":"Investment",
    "stock":"Investment","shares":"Investment","lic":"Investment",
    "emi":"EMI","loan":"EMI","credit card":"EMI","bajaj":"EMI",
    
    # Street food / local
    "vada":"Food", "dosa":"Food", "chai":"Food", "pav":"Food", 
    "bhaji":"Food", "biryani":"Food", "thali":"Food", "sweets":"Food",
    "bakery":"Food", "juice":"Food", "lassi":"Food", "mithai":"Food",
    "fruit":"Food", "vegetable":"Food", "sabzi":"Food", "kirana":"Food",
    "provision":"Food", "dairy":"Food", "milk":"Food", "egg":"Food",

    # Travel  
    "parking":"Travel", "toll":"Travel", "auto":"Travel", "rickshaw":"Travel",
    "bike":"Travel", "scooter":"Travel", "service station":"Travel",

    # Health
    "clinic":"Health", "lab":"Health", "test":"Health", "diagnostic":"Health",
    "optical":"Health", "dental":"Health", "ayurved":"Health",

    # Shopping / local
    "mart":"Shopping", "store":"Shopping", "shop":"Shopping",
    "bazaar":"Shopping", "market":"Shopping", "emporium":"Shopping",
    "hardware":"Shopping", "electronics":"Shopping", "mobile":"Shopping",

    # Services
    "salon":"Other", "barber":"Other", "laundry":"Other", "tailor":"Other",
    "repair":"Other", "plumber":"Other", "electrician":"Other",

    # Finance / transfers
    "snapmint":"EMI", "insurance":"Other", "premium":"Other"
}

# ─────────────────────────────────────────────
# GLOBAL CSS — Blue/White Fintech Theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    background-color: #F8FAFF !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1B2A6B 0%, #1E3A8A 100%) !important;
    border-right: none !important;
}
section[data-testid="stSidebar"] * { color: #E2E8F0 !important; }
section[data-testid="stSidebar"] .stSelectbox > div > div,
section[data-testid="stSidebar"] .stNumberInput input,
section[data-testid="stSidebar"] .stTextInput input,
section[data-testid="stSidebar"] .stDateInput input {
    background: rgba(255,255,255,0.1) !important;
    border: 1px solid rgba(255,255,255,0.25) !important;
    border-radius: 8px !important;
    color: white !important;
}
section[data-testid="stSidebar"] .stButton > button {
    background: #2563EB !important; color: white !important;
    border: none !important; border-radius: 8px !important;
    font-weight: 600 !important; width: 100% !important; padding: 10px !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    background: #1D4ED8 !important;
}

/* Metric Cards */
div[data-testid="metric-container"] {
    background: white !important;
    border: 1px solid #DBEAFE !important;
    border-top: 3px solid #2563EB !important;
    border-radius: 12px !important;
    padding: 20px !important;
    box-shadow: 0 2px 8px rgba(37,99,235,0.08) !important;
}
div[data-testid="metric-container"] label {
    color: #64748B !important; font-size: 11px !important;
    font-weight: 700 !important; letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
}
div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
    color: #1E3A8A !important; font-size: 1.9rem !important; font-weight: 800 !important;
}

/* Tabs */
button[data-baseweb="tab"] {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 600 !important; font-size: 13px !important; color: #64748B !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: #2563EB !important;
}

/* Custom classes */
.fiq-card {
    background: white; border-radius: 12px; padding: 20px 24px;
    border: 1px solid #DBEAFE; box-shadow: 0 1px 8px rgba(37,99,235,0.06);
    margin-bottom: 16px;
}
.fiq-section {
    font-size: 18px; font-weight: 800; color: #1E3A8A; margin: 20px 0 2px 0;
}
.fiq-sub { font-size: 13px; color: #94A3B8; margin-bottom: 14px; }

.insight-good {
    background: #F0FDF4; border-left: 4px solid #10B981;
    border-radius: 8px; padding: 12px 16px; margin-bottom: 10px;
    font-size: 14px; color: #064E3B;
}
.insight-warn {
    background: #FFFBEB; border-left: 4px solid #F59E0B;
    border-radius: 8px; padding: 12px 16px; margin-bottom: 10px;
    font-size: 14px; color: #78350F;
}
.insight-bad {
    background: #FEF2F2; border-left: 4px solid #EF4444;
    border-radius: 8px; padding: 12px 16px; margin-bottom: 10px;
    font-size: 14px; color: #7F1D1D;
}
.insight-info {
    background: #EFF6FF; border-left: 4px solid #2563EB;
    border-radius: 8px; padding: 12px 16px; margin-bottom: 10px;
    font-size: 14px; color: #1E3A8A;
}
.anomaly-badge {
    background: #EF4444; color: white; border-radius: 20px;
    padding: 2px 10px; font-size: 12px; font-weight: 700; display: inline-block;
}
.chat-user {
    background: #2563EB; color: white;
    border-radius: 16px 16px 4px 16px;
    padding: 10px 16px; margin: 6px 0 6px auto;
    max-width: 75%; display: block; font-size: 14px;
    text-align: right; margin-left: auto;
}
.chat-bot {
    background: white; color: #1E3A8A;
    border: 1px solid #DBEAFE; border-radius: 16px 16px 16px 4px;
    padding: 10px 16px; margin: 6px auto 6px 0;
    max-width: 80%; display: block; font-size: 14px;
    box-shadow: 0 1px 4px rgba(37,99,235,0.08);
}
.goal-bar-bg { background: #DBEAFE; border-radius: 99px; height: 8px; margin: 8px 0; }
.goal-bar-fill {
    background: linear-gradient(90deg, #2563EB, #60A5FA);
    border-radius: 99px; height: 8px;
}

/* Hide Streamlit branding */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.5rem 2rem 2rem 2rem !important; max-width: 1400px !important; }

@media (max-width: 768px) {
    .block-container { padding: 0.8rem !important; }
    div[data-testid="stMetricValue"] { font-size: 1.3rem !important; }
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# DATA HELPERS
# ─────────────────────────────────────────────

def load_data() -> pd.DataFrame:
    if os.path.exists(CSV_FILE):
        try:
            return pd.read_csv(CSV_FILE, parse_dates=["Date"])
        except Exception:
            pass
    df = pd.DataFrame(columns=["Date","Description","Amount","Type","Category"])
    df["Date"] = pd.to_datetime(df["Date"])
    return df

def save_data(df: pd.DataFrame):
    df.to_csv(CSV_FILE, index=False)
    df.to_csv(f"backup_{datetime.now().strftime('%Y%m%d')}.csv", index=False)

def load_budget() -> float:
    try:
        return float(open(BUDGET_FILE).read().strip()) if os.path.exists(BUDGET_FILE) else 0.0
    except Exception:
        return 0.0

def save_budget(v: float): open(BUDGET_FILE, "w").write(str(v))

def load_goals() -> list:
    try:
        return json.load(open(GOALS_FILE)) if os.path.exists(GOALS_FILE) else []
    except Exception:
        return []

def save_goals(g: list): json.dump(g, open(GOALS_FILE, "w"), indent=2)

def extract_merchant(desc):
    # Remove common UPI prefixes
    prefixes = [
        "paid to ", "payment to ", "transfer to ", "upi-",
        "upi/ ", "imps/", "neft/", "received from ",
        "credited by ", "p2m-", "p2p-"
    ]
    cleaned = desc.lower().strip()
    for p in prefixes:
        if cleaned.startswith(p):
            cleaned = cleaned[len(p):]
    return cleaned.strip()

def auto_detect_category(desc: str) -> str:
    merchant = extract_merchant(desc)
    
    # First try exact keyword match
    for kw, cat in KEYWORD_MAP.items():
        if kw in merchant:
            return cat
    
    # Then try partial word match
    words = merchant.split()
    scores = {}
    for word in words:
        if len(word) > 3:  # skip short words
            for kw, cat in KEYWORD_MAP.items():
                if word in kw or kw in word:
                    scores[cat] = scores.get(cat, 0) + 1
    
    if scores:
        return max(scores, key=scores.get)
    
    return "Other"

# ─────────────────────────────────────────────
# ANALYTICS
# ─────────────────────────────────────────────

def get_totals(df):
    inc = df[df["Type"]=="Income"]["Amount"].sum()
    exp = df[df["Type"]=="Expense"]["Amount"].sum()
    return inc, exp

def get_monthly_exp(df):
    now = datetime.now()
    mask = (df["Type"]=="Expense") & (df["Date"].dt.month==now.month) & (df["Date"].dt.year==now.year)
    return df[mask]["Amount"].sum()

def get_cat_spend(df):
    return df[df["Type"]=="Expense"].groupby("Category")["Amount"].sum().sort_values(ascending=False)

def get_monthly_spend(df):
    exp = df[df["Type"]=="Expense"].copy()
    if exp.empty: return pd.Series(dtype=float)
    exp["Month"] = exp["Date"].dt.to_period("M")
    return exp.groupby("Month")["Amount"].sum().sort_index()

# ─────────────────────────────────────────────
# BANK STATEMENT PARSER (Universal)
# ─────────────────────────────────────────────

def detect_type_from_description(desc):
    desc_lower = str(desc).lower()
    income_keywords = [
        "received from", "credited by", "credit", "refund",
        "cashback", "reversal", "salary", "income", "payment received",
        "transfer from", "neft cr", "imps cr", "upi cr", "deposit"
    ]
    expense_keywords = [
        "paid to", "payment to", "debit", "purchase", "transfer to",
        "neft dr", "imps dr", "upi dr", "withdrawal", "charged"
    ]
    for kw in income_keywords:
        if kw in desc_lower: return "Income"
    for kw in expense_keywords:
        if kw in desc_lower: return "Expense"
    return None

def normalize_df(df: pd.DataFrame) -> pd.DataFrame:
    """Map any bank statement columns → Date, Description, Amount, Type, Category"""
    st.session_state.raw_df_preview = df.copy() # Store raw for preview (Fix 6)
    col_map = {}
    date_cols = []
    
    for c in df.columns:
        cl = str(c).lower().strip()
        if any(x in cl for x in ["date","dt","value date","txn date","transaction date"]):
            date_cols.append(c)
        elif any(x in cl for x in ["narration","description","particulars","remarks","details","merchant","transaction"]):
            if "Description" not in col_map.values(): col_map[c] = "Description"
        elif any(x in cl for x in ["debit","withdrawal","dr amount","amount","paid","dr"]):
            if "Debit" not in col_map.values(): col_map[c] = "Debit"
        elif any(x in cl for x in ["credit","deposit","cr amount","received","cr"]):
            if "Credit" not in col_map.values(): col_map[c] = "Credit"

    if date_cols:
        col_map[date_cols[0]] = "Date"
        
    df = df.rename(columns=col_map)
    original_rows = len(df)
    
    # 🔧 FIX 3: Type from Description
    if "Description" in df.columns:
        df["Type_from_desc"] = df["Description"].apply(detect_type_from_description)
    else:
        df["Type_from_desc"] = None

    # Merge Debit/Credit into Amount + Type
    if "Debit" in df.columns or "Credit" in df.columns:
        df["Debit"]  = pd.to_numeric(df.get("Debit",  pd.Series([0]*len(df))).astype(str).str.replace(r"[₹,\s]","",regex=True), errors="coerce").fillna(0)
        df["Credit"] = pd.to_numeric(df.get("Credit", pd.Series([0]*len(df))).astype(str).str.replace(r"[₹,\s]","",regex=True), errors="coerce").fillna(0)
        df["Amount"] = df["Debit"] + df["Credit"]
        df["Type"]   = df.apply(lambda r: "Income" if r["Credit"] > r["Debit"] else "Expense", axis=1)
    elif "Amount" in df.columns:
        df["Amount"] = df["Amount"].astype(str).str.replace(r"[₹,\s]","",regex=True)
        df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").abs()
        if "Type" not in df.columns: df["Type"] = df["Type_from_desc"].fillna("Expense")

    # Override Type if Description matches and Debit/Credit was not explicit
    if "Type" not in df.columns:
        df["Type"] = df["Type_from_desc"].fillna("Expense")

    # Clean Amount
    if "Amount" in df.columns:
        df = df[pd.to_numeric(df["Amount"], errors="coerce").fillna(0) > 0]
        df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
        
    if "Description" not in df.columns: df["Description"] = "Transaction"

    # 🔧 FIX 2 - Date Parsing
    if "Date" not in df.columns and date_cols:
        df["Date"] = df[date_cols[0]]
        
    if "Date" in df.columns:
        date_formats = ["%d/%m/%Y", "%d-%m-%Y", "%d %b %Y", "%Y-%m-%d", "%m/%d/%Y", "%d/%m/%y", "%d-%b-%Y", "%d-%b-%y"]
        parsed_dates = pd.Series(pd.NaT, index=df.index)
        
        # Try primary date column first
        for fmt in date_formats:
            parsed = pd.to_datetime(df["Date"], format=fmt, errors="coerce")
            parsed_dates = parsed_dates.fillna(parsed)
            
        # Try fallback infer
        parsed_dates = parsed_dates.fillna(pd.to_datetime(df["Date"], dayfirst=True, errors="coerce", infer_datetime_format=True))
        
        # Try alternate date columns
        for dc in date_cols[1:]:
            if parsed_dates.isna().any():
                alt_parsed = pd.to_datetime(df[dc], dayfirst=True, errors="coerce", infer_datetime_format=True)
                parsed_dates = parsed_dates.fillna(alt_parsed)
                
        df["Date"] = parsed_dates
        df = df.dropna(subset=["Date"])
        
    valid_rows = len(df)
    st.session_state.import_stats = {"total": original_rows, "valid": valid_rows}
    
    if "Type" not in df.columns: df["Type"] = "Expense"

    df["Category"] = df["Description"].apply(auto_detect_category)
    cols = [c for c in ["Date","Description","Amount","Type","Category"] if c in df.columns]
    return df[cols].reset_index(drop=True)


def parse_csv(file) -> pd.DataFrame:
    for enc in ["utf-8","latin-1","cp1252"]:
        for skip in range(0, 16):
            try:
                file.seek(0)
                df = pd.read_csv(file, encoding=enc, skiprows=skip)
                if len(df.columns) >= 3:
                    cols_lower = [c.lower() for c in df.columns]
                    if any(x in " ".join(cols_lower) for x in ["date","narration","amount","description"]):
                        return normalize_df(df)
            except Exception:
                continue
    return pd.DataFrame()


def parse_excel(file) -> pd.DataFrame:
    try:
        xl = pd.ExcelFile(file)
        for sheet in xl.sheet_names:
            for skip in range(0, 16):
                try:
                    df = pd.read_excel(file, sheet_name=sheet, skiprows=skip)
                    if len(df.columns) >= 3:
                        cols_lower = [str(c).lower() for c in df.columns]
                        if any(x in " ".join(cols_lower) for x in ["date","narration","amount","description"]):
                            return normalize_df(df)
                except Exception:
                    continue
    except Exception as e:
        st.error(f"Excel error: {e}")
    return pd.DataFrame()


def parse_pdf(file) -> pd.DataFrame:
    try:
        import pdfplumber
        rows = []
        with pdfplumber.open(file) as pdf:
            for page in pdf.pages:
                for table in (page.extract_tables() or []):
                    for row in table:
                        if row and any(c for c in row if c):
                            rows.append([str(c).strip() if c else "" for c in row])
        if not rows:
            st.warning("No tables found in PDF. Try CSV/Excel instead.")
            return pd.DataFrame()
        # Find header
        header_idx = 0
        for i, row in enumerate(rows[:20]):
            if any(x in " ".join(row).lower() for x in ["date","amount","narration","description"]):
                header_idx = i
                break
        df = pd.DataFrame(rows[header_idx+1:], columns=rows[header_idx])
        df.columns = [str(c).strip() for c in df.columns]
        df = df[df.apply(lambda r: any(str(v).strip() for v in r), axis=1)]
        return normalize_df(df)
    except ImportError:
        st.error("Install pdfplumber: `pip install pdfplumber`")
        return pd.DataFrame()
    except Exception as e:
        st.error(f"PDF error: {e}")
        return pd.DataFrame()

# ─────────────────────────────────────────────
# ANOMALY DETECTION
# ─────────────────────────────────────────────

def detect_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or len(df[df["Type"]=="Expense"]) < 3:
        return pd.DataFrame()
    anomalies = []
    exp = df[df["Type"]=="Expense"].copy()
    cat_avg = exp.groupby("Category")["Amount"].mean()
    for _, row in exp.iterrows():
        avg = cat_avg.get(row["Category"], 0)
        if avg > 0 and row["Amount"] > avg * 2.5:
            anomalies.append({**row, "Reason": f"₹{row['Amount']:,.0f} is {row['Amount']/avg:.1f}x avg for {row['Category']} (avg ₹{avg:,.0f})"})
    # Duplicate check
    exp_s = exp.sort_values("Date")
    for i in range(1, len(exp_s)):
        r1, r2 = exp_s.iloc[i-1], exp_s.iloc[i]
        if (r1["Amount"]==r2["Amount"] and
            str(r1["Description"])[:10].lower()==str(r2["Description"])[:10].lower() and
            abs((r2["Date"]-r1["Date"]).total_seconds()) < 86400):
            anomalies.append({**r2, "Reason": f"Possible duplicate: ₹{r2['Amount']:,.0f} within 24h"})
    if not anomalies: return pd.DataFrame()
    return pd.DataFrame(anomalies).drop_duplicates(subset=["Date","Description","Amount"])

# ─────────────────────────────────────────────
# FORECAST
# ─────────────────────────────────────────────

def forecast(df: pd.DataFrame) -> dict:
    monthly = get_monthly_spend(df)
    if len(monthly) < 2: return {}
    use = monthly.tail(6)
    x, y = np.arange(len(use)), use.values
    c = np.polyfit(x, y, 1)
    predicted = max(0, c[0]*len(use) + c[1])
    cat_fc = {}
    exp = df[df["Type"]=="Expense"].copy()
    if not exp.empty:
        exp["Month"] = exp["Date"].dt.to_period("M")
        for cat in exp["Category"].unique():
            cm = exp[exp["Category"]==cat].groupby("Month")["Amount"].sum()
            if len(cm) >= 2:
                cc = np.polyfit(np.arange(len(cm)), cm.values, 1)
                cat_fc[cat] = max(0, cc[0]*len(cm) + cc[1])
            else:
                cat_fc[cat] = cm.mean()
    return {"total": predicted, "history": monthly, "by_cat": cat_fc}

# ─────────────────────────────────────────────
# REPORT CARD
# ─────────────────────────────────────────────

def score(df: pd.DataFrame, budget: float) -> dict:
    if df.empty: return {"total":0,"grade":"N/A","color":"#94A3B8","dims":{},"dim_max":{}}
    inc, exp = get_totals(df)
    monthly_e = get_monthly_exp(df)
    monthly   = get_monthly_spend(df)

    # Savings (0-30)
    s1 = min(30, int(max(0, (inc-exp)/inc)*100)) if inc > 0 else 0
    # Budget (0-30)
    s2 = 15
    if budget > 0:
        u = monthly_e/budget
        s2 = 30 if u<=0.7 else 22 if u<=0.85 else 12 if u<=1 else 0
    # Consistency (0-20)
    s3 = 10
    if len(monthly) >= 2:
        cv = monthly.std()/monthly.mean() if monthly.mean()>0 else 1
        s3 = max(0, int(20*(1-min(cv,1))))
    # Income stability (0-20)
    s4 = 10
    inc_df = df[df["Type"]=="Income"].copy()
    if not inc_df.empty:
        inc_df["Month"] = inc_df["Date"].dt.to_period("M")
        im = inc_df.groupby("Month")["Amount"].sum()
        if len(im)>=2:
            iv = im.std()/im.mean() if im.mean()>0 else 1
            s4 = max(0, int(20*(1-min(iv,1))))

    total = s1+s2+s3+s4
    if   total>=85: grade,color = "A+","#10B981"
    elif total>=70: grade,color = "A", "#2563EB"
    elif total>=55: grade,color = "B", "#F59E0B"
    elif total>=40: grade,color = "C", "#F97316"
    else:           grade,color = "D", "#EF4444"

    return {
        "total": total, "grade": grade, "color": color,
        "dims": {"Savings Rate":s1,"Budget Discipline":s2,"Spending Consistency":s3,"Income Stability":s4},
        "dim_max": {"Savings Rate":30,"Budget Discipline":30,"Spending Consistency":20,"Income Stability":20}
    }

# ─────────────────────────────────────────────
# CHATBOT
# ─────────────────────────────────────────────

def chat(q: str, df: pd.DataFrame, budget: float) -> str:
    q = q.lower().strip()
    inc, exp = get_totals(df)
    sav = inc - exp
    me  = get_monthly_exp(df)
    cs  = get_cat_spend(df)

    if df.empty:
        return "No data yet! Add transactions or upload a bank statement first. 📊"

    if any(x in q for x in ["hi","hello","hey","namaste","hii"]):
        return "👋 Hello! I'm your FinanceIQ assistant. Ask me anything — spending, savings, budget, tips!"

    if any(x in q for x in ["total spend","total expense","how much spend","how much did i spend"]):
        for cat in CATEGORIES:
            if cat.lower() in q:
                a = cs.get(cat, 0)
                return f"You've spent **₹{a:,.0f}** on {cat} total. {'Top category! 🔴' if not cs.empty and cs.index[0]==cat else '📊'}"
        return f"Total expenses: **₹{exp:,.0f}**. This month: **₹{me:,.0f}**."

    if any(x in q for x in ["income","salary","earned","earn"]):
        return f"Total recorded income: **₹{inc:,.0f}** 💼"

    if any(x in q for x in ["saving","saved","how much save","net"]):
        e = "✅" if sav>=0 else "⚠️"
        return f"{e} Net savings: **₹{sav:,.0f}** (Income ₹{inc:,.0f} − Expenses ₹{exp:,.0f})"

    if any(x in q for x in ["budget","over budget","budget left","remaining"]):
        if budget==0: return "No budget set. Go to sidebar to set one! 🎯"
        rem = budget-me; pct = me/budget*100
        if rem<0: return f"🚨 **Over budget by ₹{abs(rem):,.0f}**! Used {pct:.0f}% of ₹{budget:,.0f}."
        return f"Used **{pct:.0f}%** of budget. **₹{rem:,.0f}** remaining from ₹{budget:,.0f}. {'⚠️ Almost there!' if pct>80 else '✅ Good!'}"

    if any(x in q for x in ["biggest","top","most","highest","where","category"]):
        if cs.empty: return "No expense categories found yet."
        tc,ta = cs.index[0], cs.iloc[0]
        return f"Biggest category: **{tc}** at **₹{ta:,.0f}** ({ta/exp*100:.0f}% of expenses) 🏆"

    if "food" in q:
        a = cs.get("Food",0)
        return f"Food spending: **₹{a:,.0f}**. {'High! Consider meal planning 🍱' if a>5000 else 'Looks reasonable 🥗'}"

    if any(x in q for x in ["travel","uber","ola","cab"]):
        a = cs.get("Travel",0)
        return f"Travel spending: **₹{a:,.0f}** 🚕"

    if any(x in q for x in ["this month","current month"]):
        return f"This month: **₹{me:,.0f}** spent. {'⚠️ Over budget!' if budget>0 and me>budget else '✅ Within budget!' if budget>0 else ''}"

    if any(x in q for x in ["tip","advice","suggest","save more","how to save","improve"]):
        tips = []
        if not cs.empty:
            tips.append(f"📌 Cut down on **{cs.index[0]}** — your biggest expense at ₹{cs.iloc[0]:,.0f}.")
        if budget>0 and me>budget*0.8:
            tips.append("⚠️ Near budget limit — pause discretionary spending.")
        if inc>0 and sav<inc*0.2:
            tips.append(f"💡 Save at least 20% of income. Currently at {sav/inc*100:.0f}%.")
        tips.append("📁 Upload bank statement monthly for accurate tracking.")
        tips.append("🎯 Set savings goals to stay motivated.")
        return "\n\n".join(tips)

    if any(x in q for x in ["how many","transactions","count","records"]):
        ec = len(df[df["Type"]=="Expense"]); ic = len(df[df["Type"]=="Income"])
        return f"**{len(df)} total transactions** — {ec} expenses, {ic} income entries 📋"

    return (
        f"**Your financial snapshot 📊**\n\n"
        f"• Income: ₹{inc:,.0f}\n• Expenses: ₹{exp:,.0f}\n• Savings: ₹{sav:,.0f}\n• This Month: ₹{me:,.0f}\n\n"
        f"Try: *'What's my biggest expense?'* or *'Am I over budget?'*"
    )

# ─────────────────────────────────────────────
# CHARTS
# ─────────────────────────────────────────────

PLOTLY_BASE = dict(
    paper_bgcolor="white", plot_bgcolor="white",
    font=dict(family="Plus Jakarta Sans", size=11, color="#64748B"),
    margin=dict(l=10,r=10,t=20,b=10)
)

def chart_sankey(df):
    inc, exp = get_totals(df)
    cs = get_cat_spend(df)
    if inc==0 and exp==0: return None
    sav = max(0, inc-exp)
    labels = ["Income"] + list(cs.index) + ["Savings"]
    src, tgt, val, clr = [], [], [], []
    for i,(cat,amt) in enumerate(cs.items()):
        src.append(0); tgt.append(i+1); val.append(amt)
        h = CATEGORY_COLORS.get(cat,"#94A3B8").lstrip('#')
        clr.append(f"rgba({int(h[0:2],16)}, {int(h[2:4],16)}, {int(h[4:6],16)}, 0.4)")
    if sav>0:
        src.append(0); tgt.append(len(cs)+1); val.append(sav); clr.append("rgba(16, 185, 129, 0.4)")
    node_colors = ["#1E3A8A"]+[CATEGORY_COLORS.get(c,"#94A3B8") for c in cs.index]+["#10B981"]
    fig = go.Figure(go.Sankey(
        node=dict(pad=15,thickness=20,label=labels,color=node_colors,line=dict(color="#DBEAFE",width=0.5)),
        link=dict(source=src,target=tgt,value=val,color=clr)
    ))
    fig.update_layout(**PLOTLY_BASE, height=280)
    return fig

def chart_cashflow(df):
    if df.empty: return None
    d = df.sort_values("Date").copy()
    d["Signed"] = d.apply(lambda r: r["Amount"] if r["Type"]=="Income" else -r["Amount"], axis=1)
    d["Balance"] = d["Signed"].cumsum()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=d["Date"],y=d["Balance"],mode="lines",name="Balance",
        line=dict(color="#2563EB",width=2.5),fill="tozeroy",fillcolor="rgba(37,99,235,0.08)"))
    for typ, sym, col in [("Income","triangle-up","#10B981"),("Expense","triangle-down","#EF4444")]:
        sub = d[d["Type"]==typ]
        if not sub.empty:
            fig.add_trace(go.Scatter(x=sub["Date"],y=sub["Balance"],mode="markers",name=typ,
                marker=dict(color=col,size=8,symbol=sym),
                text=sub["Description"],hovertemplate="<b>%{text}</b><br>₹%{y:,.0f}<extra></extra>"))
    fig.update_layout(**PLOTLY_BASE, height=250,
        xaxis=dict(showgrid=False,color="#94A3B8"),
        yaxis=dict(gridcolor="#F1F5F9",color="#94A3B8",tickprefix="₹"),
        legend=dict(orientation="h",y=1.1), hovermode="x unified")
    return fig

def chart_heatmap(df):
    exp = df[df["Type"]=="Expense"].copy()
    if exp.empty: return None
    exp["Day"] = exp["Date"].dt.date
    daily = exp.groupby("Day")["Amount"].sum().reset_index()
    daily["Day"] = pd.to_datetime(daily["Day"])
    daily["Week"] = daily["Day"].dt.isocalendar().week.astype(int)
    daily["DOW"]  = daily["Day"].dt.dayofweek
    
    # 🔧 FIX 1 - Heatmap
    z_data = np.zeros((7, 53))
    for _, row in daily.iterrows():
        week = min(row["Week"], 52)
        z_data[int(row["DOW"]), int(week)] = row["Amount"]
        
    fig = go.Figure(data=go.Heatmap(
        z=z_data,
        x=list(range(53)),
        y=["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],
        colorscale=[[0,"#EFF6FF"],[0.5,"#93C5FD"],[1,"#1E3A8A"]],
        hoverongaps=False
    ))
    # Month labels approx
    month_ticks = [2, 6, 10, 15, 19, 23, 28, 32, 36, 41, 45, 49]
    month_names = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    fig.update_xaxes(tickvals=month_ticks, ticktext=month_names)
    fig.update_layout(**PLOTLY_BASE, height=220)
    return fig

def chart_donut(cs):
    if cs.empty: return None
    fig = go.Figure(go.Pie(labels=cs.index,values=cs.values,hole=0.55,
        marker_colors=[CATEGORY_COLORS.get(c,"#94A3B8") for c in cs.index],
        textinfo="percent",textfont_size=11,
        hovertemplate="<b>%{label}</b><br>₹%{value:,.0f}<br>%{percent}<extra></extra>"))
    fig.update_layout(**PLOTLY_BASE, height=260, showlegend=True,
        legend=dict(orientation="v",font=dict(size=11)))
    return fig

def chart_monthly(monthly):
    if monthly.empty: return None
    fig = go.Figure(go.Bar(
        x=[str(m) for m in monthly.index], y=monthly.values,
        marker_color="#2563EB", marker_opacity=0.85,
        text=[f"₹{v:,.0f}" for v in monthly.values],
        textposition="outside", textfont=dict(size=10)
    ))
    fig.update_layout(**PLOTLY_BASE, height=240,
        xaxis=dict(showgrid=False,color="#94A3B8"),
        yaxis=dict(gridcolor="#F1F5F9",color="#94A3B8",tickprefix="₹"))
    return fig

def chart_forecast(fc, budget):
    if not fc: return None
    monthly = fc["history"]
    # 🔧 FIX 1: Convert Period to str correctly
    x_labels = [m.strftime('%b %Y') if hasattr(m, 'strftime') else str(m) for m in monthly.index] + ["Next Month ▶"]
    vals     = list(monthly.values) + [fc["total"]]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=x_labels[:-1],y=vals[:-1],marker_color="#2563EB",name="Actual",
        text=[f"₹{v:,.0f}" for v in vals[:-1]],textposition="outside",textfont_size=10))
    fig.add_trace(go.Bar(x=[x_labels[-1]],y=[vals[-1]],
        marker_color="#93C5FD",marker_line=dict(color="#2563EB",width=2),name="Forecast",
        text=[f"₹{vals[-1]:,.0f}"],textposition="outside",textfont_size=10))
    if budget>0:
        fig.add_hline(y=budget,line_dash="dot",line_color="#EF4444",
            annotation_text=f"Budget ₹{budget:,.0f}",annotation_position="top right")
    fig.update_layout(**PLOTLY_BASE, height=260, barmode="group",
        xaxis=dict(showgrid=False,color="#94A3B8"),
        yaxis=dict(gridcolor="#F1F5F9",color="#94A3B8",tickprefix="₹"),
        legend=dict(orientation="h",y=1.1))
    return fig

# ─────────────────────────────────────────────
# LOAD STATE
# ─────────────────────────────────────────────
df      = load_data()
budget  = load_budget()
goals   = load_goals()
anom    = detect_anomalies(df)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "import_preview" not in st.session_state:
    st.session_state.import_preview = None

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 💰 FinanceIQ")
    st.markdown("<div style='color:#93C5FD;font-size:10px;letter-spacing:0.12em;margin-bottom:18px'>INTELLIGENCE PLATFORM</div>", unsafe_allow_html=True)

    st.markdown("### ⚡ Quick Actions")

    with st.expander("➕ Add Transaction"):
        tx_type = st.selectbox("Type", ["Expense","Income"], key="tx_type")
        desc    = st.text_input("Description / Merchant", placeholder="e.g. Zomato, Salary", key="tx_desc")
        det_cat = auto_detect_category(desc) if desc else "Other"
        cat     = st.selectbox("Category", CATEGORIES,
            index=CATEGORIES.index(det_cat) if tx_type=="Expense" and det_cat in CATEGORIES else 0,
            key="tx_cat") if tx_type=="Expense" else "Income"
        if desc and det_cat!="Other" and tx_type=="Expense":
            st.caption(f"🤖 Auto-detected: **{det_cat}**")
        amt  = st.number_input("Amount (₹)", min_value=0.0, step=10.0, format="%.2f", key="tx_amt")
        tdate = st.date_input("Date", value=date.today(), key="tx_date")
        if st.button("✅ Add Transaction"):
            if not desc.strip(): st.warning("Enter a description.")
            elif amt<=0:          st.warning("Amount must be > 0.")
            else:
                new = pd.DataFrame([{"Date":pd.Timestamp(tdate),"Description":desc.strip(),
                    "Amount":round(amt,2),"Type":tx_type,"Category":cat}])
                df = pd.concat([df, new], ignore_index=True)
                save_data(df)
                st.success("Added! ✅")
                st.rerun()

    with st.expander("🎯 Set Budget"):
        nb = st.number_input("Monthly Budget (₹)", min_value=0.0, value=float(budget), step=500.0, format="%.0f")
        if st.button("💾 Save Budget"):
            save_budget(nb); budget = nb
            st.success("Saved!"); st.rerun()

    st.markdown("---")
    n_anom = len(anom)
    if n_anom:
        st.markdown(f"⚠️ **Anomalies Detected** <span class='anomaly-badge'>{n_anom}</span>", unsafe_allow_html=True)
    else:
        st.markdown("✅ **Anomalies** — None found")
    st.markdown("---")

    st.markdown("### 🔍 Filters")
    f_cat   = st.selectbox("Category", ["All"]+CATEGORIES, key="f_cat")
    months  = ["All"] + (sorted(df["Date"].dt.to_period("M").astype(str).unique().tolist(), reverse=True) if not df.empty else [])
    f_month = st.selectbox("Month", months, key="f_month")
    f_type  = st.selectbox("Type", ["All","Expense","Income"], key="f_type")

# ─────────────────────────────────────────────
# APPLY FILTERS
# ─────────────────────────────────────────────
fdf = df.copy()
if not fdf.empty:
    if f_cat   != "All": fdf = fdf[fdf["Category"]==f_cat]
    if f_month != "All": fdf = fdf[fdf["Date"].dt.to_period("M").astype(str)==f_month]
    if f_type  != "All": fdf = fdf[fdf["Type"]==f_type]

# ─────────────────────────────────────────────
# HEADER + METRICS
# ─────────────────────────────────────────────
st.markdown("""
<div style='display:flex;align-items:center;gap:12px;padding:8px 0 16px 0'>
    <span style='font-size:32px'>💰</span>
    <div>
        <div style='font-size:22px;font-weight:800;color:#1E3A8A;line-height:1'>FinanceIQ</div>
        <div style='font-size:10px;color:#94A3B8;letter-spacing:0.12em'>INTELLIGENCE PLATFORM</div>
    </div>
</div>
""", unsafe_allow_html=True)

inc_t, exp_t = get_totals(df)
sav_t = inc_t - exp_t
me    = get_monthly_exp(df)
bpct  = me/budget*100 if budget>0 else 0

c1,c2,c3,c4 = st.columns(4)
with c1: st.metric("TOTAL INCOME",   f"₹{inc_t/1000:.1f}K" if inc_t>=1000 else f"₹{inc_t:.0f}")
with c2: st.metric("TOTAL EXPENSES", f"₹{exp_t/1000:.1f}K" if exp_t>=1000 else f"₹{exp_t:.0f}")
with c3: st.metric("NET SAVINGS",    f"₹{sav_t/1000:.1f}K" if abs(sav_t)>=1000 else f"₹{sav_t:.0f}",
                   delta="Surplus ✅" if sav_t>=0 else "Deficit ⚠️")
with c4: st.metric("BUDGET UTILITY", f"{bpct:.1f}%" if budget>0 else "Not Set",
                   delta=f"₹{budget-me:,.0f} left" if budget>0 else None)

if budget>0:
    if me>budget:
        st.error(f"🚨 Budget exceeded by ₹{me-budget:,.0f}! Spent ₹{me:,.0f} vs ₹{budget:,.0f} budget.")
    elif me>budget*0.85:
        st.warning(f"⚠️ {bpct:.0f}% of budget used — slow down spending.")

st.markdown("---")

# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────
tabs = st.tabs(["📊 Overview","📈 Analytics","📋 Transactions",
                "📁 Import","🔮 Forecast","🎯 Goals","📄 Reports","🤖 AI Chat"])
t_ov, t_an, t_tr, t_im, t_fc, t_gl, t_rp, t_ch = tabs

# ══ OVERVIEW ══════════════════════════════════
with t_ov:
    st.markdown('<div class="fiq-section">Cash Flow Breakdown</div>', unsafe_allow_html=True)
    st.markdown('<div class="fiq-sub">Where your money flows</div>', unsafe_allow_html=True)
    fig = chart_sankey(fdf)
    if fig: st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True})
    else:   st.info("Add income and expenses to see your cash flow.")

    st.markdown('<div class="fiq-section">Liquidity Timeline</div>', unsafe_allow_html=True)
    st.markdown('<div class="fiq-sub">Running balance over time</div>', unsafe_allow_html=True)
    fig = chart_cashflow(fdf)
    if fig: st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True})
    else:   st.info("Add transactions to see balance timeline.")

    st.markdown('<div class="fiq-section">AI Insights</div>', unsafe_allow_html=True)
    insights = []
    if not df.empty:
        cs = get_cat_spend(df); monthly = get_monthly_spend(df)
        if budget>0:
            if me>budget:   insights.append(("bad", f"🚨 Budget exceeded by ₹{me-budget:,.0f} this month."))
            elif me>budget*0.8: insights.append(("warn", f"⚠️ {bpct:.0f}% budget used — slow down."))
            else:           insights.append(("good", f"✅ Budget healthy — {bpct:.0f}% used this month."))
        if not cs.empty:
            tc,ta = cs.index[0],cs.iloc[0]
            # 🔧 FIX 7: Top spend "Other"
            if tc == "Other" and (ta/exp_t*100) > 60:
                insights.append(("warn", "⚠️ 60%+ transactions are uncategorized. Consider reviewing and recategorizing them in the Transactions tab."))
            else:
                insights.append(("info", f"📊 Top spend: **{tc}** ₹{ta:,.0f} ({ta/exp_t*100:.0f}% of expenses)."))
        if len(monthly)>=2:
            diff = monthly.iloc[-1]-monthly.iloc[-2]
            pct_c = abs(diff)/monthly.iloc[-2]*100 if monthly.iloc[-2]>0 else 0
            insights.append(("good" if diff<0 else "warn",
                f"{'📉 Spending down' if diff<0 else '📈 Spending up'} {pct_c:.0f}% vs last month."))
        if inc_t>0:
            sr = sav_t/inc_t*100
            insights.append(("good" if sr>=20 else "warn",
                f"💰 Savings rate: {sr:.0f}%. {'Great!' if sr>=20 else 'Target 20%+.'}"))

    if insights:
        ci = st.columns(2)
        for i,(k,t) in enumerate(insights):
            with ci[i%2]: st.markdown(f'<div class="insight-{k}">{t}</div>', unsafe_allow_html=True)
    else:
        st.info("Add transactions to see personalized insights.")

# ══ ANALYTICS ══════════════════════════════════
with t_an:
    cs = get_cat_spend(fdf); monthly = get_monthly_spend(fdf)
    if fdf.empty or cs.empty:
        st.info("No data for selected filters.")
    else:
        ca,cb = st.columns(2)
        with ca:
            st.markdown('<div class="fiq-section">Category Breakdown</div>', unsafe_allow_html=True)
            fig = chart_donut(cs)
            if fig: st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True})
        with cb:
            st.markdown('<div class="fiq-section">Monthly Trend</div>', unsafe_allow_html=True)
            fig = chart_monthly(monthly)
            if fig: st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True})

        st.markdown('<div class="fiq-section">Daily Spending Heatmap</div>', unsafe_allow_html=True)
        st.markdown('<div class="fiq-sub">Darker = higher daily spend</div>', unsafe_allow_html=True)
        fig = chart_heatmap(fdf)
        if fig: st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True})
        else:   st.info("Need more daily data for heatmap.")

        st.markdown('<div class="fiq-section">Category Summary</div>', unsafe_allow_html=True)
        te = fdf[fdf["Type"]=="Expense"]["Amount"].sum()
        cdf = cs.reset_index(); cdf.columns = ["Category","Amount"]
        cdf["% Share"] = (cdf["Amount"]/te*100).round(1).astype(str)+"%"
        cdf["Amount"]  = cdf["Amount"].apply(lambda x: f"₹{x:,.2f}")
        st.dataframe(cdf, use_container_width=True, hide_index=True)

# ══ TRANSACTIONS ════════════════════════════════
with t_tr:
    st.markdown('<div class="fiq-section">All Transactions</div>', unsafe_allow_html=True)
    if not anom.empty:
        st.markdown(f'<div class="insight-bad">⚠️ <b>{len(anom)} anomalies detected</b> — review below.</div>', unsafe_allow_html=True)
        with st.expander("🔍 Anomaly Details"):
            for _,row in anom.iterrows():
                st.markdown(f'<div class="insight-warn">📍 <b>{row["Description"]}</b> — {row["Reason"]}</div>', unsafe_allow_html=True)

    if fdf.empty:
        st.info("No transactions. Add some or adjust filters.")
    else:
        disp = fdf.sort_values("Date",ascending=False).copy()
        disp["Date"]   = disp["Date"].dt.strftime("%d %b %Y")
        disp["Amount"] = disp["Amount"].apply(lambda x: f"₹{x:,.2f}")
        st.dataframe(disp[["Date","Description","Type","Category","Amount"]],
                     use_container_width=True, hide_index=True)
        dc1,dc2,_ = st.columns([1,1,5])
        with dc1:
            if st.button("🗑️ Delete Last"):
                if not df.empty:
                    df = df.iloc[:-1]; save_data(df); st.success("Deleted!"); st.rerun()
        with dc2:
            st.download_button("⬇️ Download CSV",
                fdf.to_csv(index=False).encode(), "transactions.csv","text/csv")
        # 🔧 FIX 7
        if st.button("🔄 Recategorize 'Other'"):
            mask = df["Category"] == "Other"
            if mask.any():
                df.loc[mask, "Category"] = df.loc[mask, "Description"].apply(auto_detect_category)
                save_data(df)
                st.success("Recategorized!")
                st.rerun()

# ══ IMPORT ════════════════════════════════════
with t_im:
    st.markdown('<div class="fiq-section">Import Bank Statement</div>', unsafe_allow_html=True)
    st.markdown('<div class="fiq-sub">CSV · Excel · PDF — works with HDFC, ICICI, SBI, Axis, Kotak, PhonePe & more</div>', unsafe_allow_html=True)

    up = st.file_uploader("Upload statement", type=["csv","xlsx","xls","pdf"])
    if up:
        with st.spinner("🔍 Parsing..."):
            ext = up.name.split(".")[-1].lower()
            if ext=="csv":         raw = parse_csv(up)
            elif ext in ["xlsx","xls"]: raw = parse_excel(up)
            elif ext=="pdf":       raw = parse_pdf(up)
            else:                  raw = pd.DataFrame()
            if not raw.empty:
                st.session_state.import_preview = raw

    if st.session_state.import_preview is not None:
        prev = st.session_state.import_preview
        na   = len(prev[prev["Category"]!="Other"])
        
        # 🔧 FIX 6
        if "import_stats" in st.session_state:
            stats = st.session_state.import_stats
            st.info(f"📊 **Total rows found:** {stats['total']} | **Valid dates:** {stats['valid']} | **Date range:** {prev['Date'].min().strftime('%d %b %Y')} to {prev['Date'].max().strftime('%d %b %Y')}")
            if stats["total"] > 0 and stats["valid"] / stats["total"] < 0.5:
                st.warning("⚠️ Date parsing may have failed — check your file format.")
            
        with st.expander("Show Raw Data Before Normalization"):
            if "raw_df_preview" in st.session_state:
                st.dataframe(st.session_state.raw_df_preview.head(50))
                # Add manual date column selector
                cols = st.session_state.raw_df_preview.columns.tolist()
                sel_col = st.selectbox("Select Date Column Manually", ["Auto"] + cols)
                if sel_col != "Auto":
                    st.info(f"You selected {sel_col} as date. Please implement custom mapping logic if required.")

        st.success(f"✅ **{len(prev)} transactions** — {na} auto-categorized, {len(prev)-na} marked 'Other'")
        st.markdown("#### 👀 Preview — fix categories before importing")
        edited = st.data_editor(prev.head(100),
            column_config={
                "Category": st.column_config.SelectboxColumn("Category", options=CATEGORIES),
                "Type":     st.column_config.SelectboxColumn("Type", options=["Expense","Income"]),
            }, use_container_width=True, hide_index=True, num_rows="fixed")

        i1,i2,_ = st.columns([1,1,5])
        with i1:
            if st.button("✅ Confirm Import", type="primary"):
                df = pd.concat([df, edited], ignore_index=True)
                df = df.drop_duplicates(subset=["Date","Description","Amount"])
                save_data(df); st.session_state.import_preview = None
                st.success(f"🎉 Imported {len(edited)} transactions!"); st.rerun()
        with i2:
            if st.button("❌ Cancel"):
                st.session_state.import_preview = None; st.rerun()

    with st.expander("📖 Which format to download from your bank?"):
        st.markdown("""
| Bank | Format | Location |
|---|---|---|
| **HDFC** | CSV | NetBanking → Accounts → Statements |
| **ICICI** | Excel | iMobile / NetBanking → Download Statement |
| **SBI** | CSV / PDF | OnlineSBI → Account Statement |
| **Axis** | Excel | NetBanking → Account Summary |
| **Kotak** | CSV | NetBanking → Statement Download |
| **PhonePe** | PDF | App → History → Download |
| **GPay** | CSV | Google Pay → Download transactions |
| **Any other** | CSV | Usually under Statements / Reports |
        """)

# ══ FORECAST ═══════════════════════════════════
with t_fc:
    st.markdown('<div class="fiq-section">Spending Forecast</div>', unsafe_allow_html=True)
    st.markdown('<div class="fiq-sub">AI prediction based on last 6 months of data</div>', unsafe_allow_html=True)
    fc = forecast(df)
    if not fc:
        st.info("Need at least 2 months of data for a forecast. Keep adding transactions!")
    else:
        pr = fc["total"]
        f1,f2,f3 = st.columns(3)
        with f1: st.metric("Predicted Next Month", f"₹{pr:,.0f}")
        with f2:
            if budget>0:
                diff = pr-budget
                st.metric("vs Budget", f"₹{abs(diff):,.0f}",
                    delta="Over ⚠️" if diff>0 else "Within ✅",
                    delta_color="inverse" if diff>0 else "normal")
        with f3:
            avg = fc["history"].mean()
            st.metric("Historical Average", f"₹{avg:,.0f}")
        fig = chart_forecast(fc, budget)
        if fig: st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True})
        if fc["by_cat"]:
            st.markdown("#### Category Forecast (Next Month)")
            cfc = pd.DataFrame([(k,f"₹{v:,.0f}") for k,v in
                sorted(fc["by_cat"].items(),key=lambda x:-x[1])],
                columns=["Category","Predicted"])
            st.dataframe(cfc, use_container_width=True, hide_index=True)

# ══ GOALS ══════════════════════════════════════
with t_gl:
    st.markdown('<div class="fiq-section">Savings Goals</div>', unsafe_allow_html=True)
    st.markdown('<div class="fiq-sub">Set targets and track progress</div>', unsafe_allow_html=True)

    with st.expander("➕ Add Goal"):
        gn = st.text_input("Goal Name", placeholder="e.g. iPhone, Vacation, Emergency Fund")
        gt = st.number_input("Target (₹)", min_value=100.0, step=500.0)
        gs = st.number_input("Already Saved (₹)", min_value=0.0, step=100.0)
        gd = st.date_input("Target Date", value=date.today()+timedelta(days=90))
        if st.button("🎯 Add Goal"):
            if gn.strip():
                goals.append({"name":gn.strip(),"target":float(gt),"saved":float(gs),"deadline":str(gd)})
                save_goals(goals); st.success("Goal added!"); st.rerun()

    if not goals:
        st.info("No goals yet. Add your first savings goal above!")
    else:
        for i,g in enumerate(goals):
            pct = min(100, g["saved"]/g["target"]*100) if g["target"]>0 else 0
            rem = g["target"]-g["saved"]
            dl  = datetime.strptime(g["deadline"],"%Y-%m-%d").date()
            days= (dl-date.today()).days
            mneed = rem/max(1,days/30) if days>0 else rem
            status = "🎉 Achieved!" if pct>=100 else ("⚠️ Behind" if days<30 and pct<80 else "✅ On Track")
            bc = "#10B981" if pct>=100 else "#2563EB" if pct>=50 else "#F59E0B"
            st.markdown(f"""
            <div class="fiq-card">
                <div style='display:flex;justify-content:space-between;align-items:center'>
                    <div style='font-weight:700;color:#1E3A8A;font-size:16px'>{g['name']}</div>
                    <div style='font-size:12px;color:#64748B'>{status}</div>
                </div>
                <div style='color:#64748B;font-size:13px;margin:4px 0'>
                    ₹{g['saved']:,.0f} of ₹{g['target']:,.0f} &nbsp;·&nbsp; {days} days left
                    &nbsp;·&nbsp; Need ₹{mneed:,.0f}/month
                </div>
                <div class="goal-bar-bg">
                    <div class="goal-bar-fill" style="width:{pct:.0f}%;background:{bc}"></div>
                </div>
                <div style='font-size:12px;color:{bc};font-weight:700'>{pct:.0f}% complete</div>
            </div>
            """, unsafe_allow_html=True)
            ga1,ga2,_ = st.columns([1,1,5])
            with ga1:
                add_s = st.number_input(f"Add savings", min_value=0.0, step=100.0, key=f"add_{i}", label_visibility="collapsed")
                if st.button("+ Add", key=f"ab_{i}"):
                    goals[i]["saved"] += add_s; save_goals(goals); st.rerun()
            with ga2:
                if st.button("🗑️ Delete", key=f"db_{i}"):
                    goals.pop(i); save_goals(goals); st.rerun()

# ══ REPORTS ════════════════════════════════════
with t_rp:
    st.markdown('<div class="fiq-section">Finance Report Card</div>', unsafe_allow_html=True)
    st.markdown('<div class="fiq-sub">Auto-generated financial health score</div>', unsafe_allow_html=True)

    sd = score(df, budget)
    if sd["total"]==0 and df.empty:
        st.info("Add transactions to generate your report card.")
    else:
        rc1,rc2 = st.columns([1,2])
        with rc1:
            c = sd["color"]; g = sd["grade"]; tot = sd["total"]
            st.markdown(f"""
            <div class="fiq-card" style="text-align:center;padding:32px 20px">
                <div style='font-size:11px;font-weight:700;letter-spacing:0.1em;color:#94A3B8;
                    text-transform:uppercase;margin-bottom:12px'>Finance Score</div>
                <div style='font-size:72px;font-weight:800;color:#1E3A8A;line-height:1'>{tot}</div>
                <div style='font-size:12px;color:#94A3B8;margin:4px 0'>out of 100</div>
                <div style='margin-top:14px'>
                    <span style='background:{c}22;color:{c};font-size:22px;font-weight:700;
                        padding:4px 24px;border-radius:99px'>{g}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with rc2:
            st.markdown("#### Score Breakdown")
            for dim,val in sd["dims"].items():
                mx  = sd["dim_max"].get(dim,25)
                pct = int(val/mx*100)
                bc  = "#10B981" if pct>=70 else "#F59E0B" if pct>=40 else "#EF4444"
                st.markdown(f"""
                <div style='margin-bottom:14px'>
                    <div style='display:flex;justify-content:space-between;font-size:13px;
                        color:#1E3A8A;font-weight:600;margin-bottom:4px'>
                        <span>{dim}</span><span>{val}/{mx}</span>
                    </div>
                    <div style='background:#DBEAFE;border-radius:99px;height:8px'>
                        <div style='width:{pct}%;background:{bc};border-radius:99px;height:8px'></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("#### 📝 Written Summary")
        lines = [f"Financial score: **{tot}/100** — Grade **{sd['grade']}**."]
        if tot>=70:   lines.append("Excellent financial discipline. Keep it up!")
        elif tot>=50: lines.append("Average performance. Small improvements will make a big difference.")
        else:         lines.append("Needs attention. Focus on reducing expenses and building savings.")

        cs_r = get_cat_spend(df)
        if not cs_r.empty: lines.append(f"Biggest expense: **{cs_r.index[0]}** — consider reducing it.")
        if inc_t>0:
            sr = sav_t/inc_t*100
            lines.append(f"Savings rate: **{sr:.0f}%**. {'Great!' if sr>=20 else 'Target 20%+ for security.'}")
        if budget>0: lines.append(f"Monthly budget utilization: **{bpct:.0f}%** of ₹{budget:,.0f}.")

        for l in lines: st.markdown(f"• {l}")

        report = "\n".join([
            "FinanceIQ Report Card", "="*40,
            f"Score: {tot}/100 | Grade: {sd['grade']}",
            f"Date: {datetime.now().strftime('%d %b %Y')}", "",
            "BREAKDOWN", *[f"  {k}: {v}/{sd['dim_max'].get(k,25)}" for k,v in sd["dims"].items()], "",
            "SUMMARY", *[f"  {l}" for l in lines], "",
            "FINANCIALS",
            f"  Income:   ₹{inc_t:,.2f}",
            f"  Expenses: ₹{exp_t:,.2f}",
            f"  Savings:  ₹{sav_t:,.2f}",
        ])
        st.download_button("⬇️ Download Report", report.encode(), "finance_report.txt","text/plain")

# ══ AI CHAT ═══════════════════════════════════
with t_ch:
    st.markdown('<div class="fiq-section">🤖 AI Finance Assistant</div>', unsafe_allow_html=True)
    st.markdown('<div class="fiq-sub">Ask anything about your money — works offline, no API key needed</div>', unsafe_allow_html=True)

    st.markdown("**Quick questions:**")
    suggestions = [
        "How much did I spend on food?", "What's my biggest expense?",
        "Am I over budget?",             "Give me saving tips",
        "What's my savings rate?",       "How many transactions do I have?",
    ]
    sc = st.columns(3)
    for idx,sug in enumerate(suggestions):
        with sc[idx%3]:
            if st.button(sug, key=f"s_{idx}", use_container_width=True):
                st.session_state.chat_history.append({"role":"user","content":sug})
                st.session_state.chat_history.append({"role":"bot","content":chat(sug,df,budget)})
                st.rerun()

    st.markdown("---")

    if not st.session_state.chat_history:
        st.markdown('<div class="insight-info">👋 Hi! Ask me anything — spending, savings, budget advice, or tips!</div>', unsafe_allow_html=True)
    else:
        for msg in st.session_state.chat_history:
            cls = "chat-user" if msg["role"]=="user" else "chat-bot"
            st.markdown(f'<div class="{cls}">{msg["content"]}</div>', unsafe_allow_html=True)

    inp_c, send_c = st.columns([5,1])
    with inp_c:
        user_q = st.text_input("Ask anything...", key="chat_inp", label_visibility="collapsed",
            placeholder="e.g. How much did I spend this month?")
    with send_c:
        if st.button("Send 🚀", use_container_width=True):
            if user_q.strip():
                st.session_state.chat_history.append({"role":"user","content":user_q.strip()})
                st.session_state.chat_history.append({"role":"bot","content":chat(user_q.strip(),df,budget)})
                st.rerun()

    if st.session_state.chat_history:
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []; st.rerun()

# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<center><small style='color:#CBD5E1'>FinanceIQ Intelligence Platform &nbsp;·&nbsp; "
    "Streamlit · Plotly · Pandas · Python</small></center>",
    unsafe_allow_html=True
)
