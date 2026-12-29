import calendar
from datetime import date, timedelta
import json
from pathlib import Path
import pandas as pd
import streamlit as st

CATEGORIES = [
    "Bus / Pass",
    "Food",
    "Snacks",
    "Outing",
    "Printouts & Books",
    "Recharge",
    "Other",
]

TIPS = {
    "Food": "Canteen/outside food-ah konjam koraichu, home-cooked lunch or snacks kondu ponal weekly ₹300–₹500 save aagum.",
    "Snacks": "Tea/coffee/snacks-ku daily oru chinna cap (e.g., ₹20–₹30) set pannunga.",
    "Outing": "Outings-ah weekends-ku mattum plan panni, per-outing budget fix pannunga.",
    "Bus / Pass": "Daily ticket edukkama monthly bus pass or student pass use pannina nalla save aagum.",
    "Printouts & Books": "PDF notes use pannunga, compulsory printouts mattum edunga, friends kooda books share pannunga.",
    "Recharge": "28-day plans-ku badhila 84-day / value plans potaa monthly cost kammi aagum.",
    "Other": "Small impulse buys-ah 24 hours wait panni vaangunga — thevai illadha selavu automatic-aa kuraiyum.",
}

DATA_FILE = Path(__file__).resolve().parent / "pocket_saver_history.json"
COLUMNS = ["Date", "Year", "Month", "Day", "Category", "Amount", "Note"]

st.set_page_config(page_title="Pocket Saver", page_icon="🐼", layout="wide")

st.markdown(
    """
    <style>
        .stApp, .stApp p, .stApp label, .stApp span, .stApp div {
            color: #14171a;
        }
        div[data-baseweb="input"] input,
        div[data-baseweb="base-input"] input {
            background-color: #ffffff !important;
            color: #14171a !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def load_entries() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    try:
        raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        return raw if isinstance(raw, list) else []
    except Exception:
        return []


def save_entries(entries: list[dict]) -> None:
    DATA_FILE.write_text(
        json.dumps(entries, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


if "entries" not in st.session_state:
    st.session_state.entries = load_entries()

st.title("🐼 Pocket Saver")
st.caption("College students-kaga smart expense tracker — auto-saved history, yesterday comparison & 15-day reminders.")

with st.sidebar:
    st.header("Allowance & Target")
    mode = st.radio("Allowance Mode", ["Monthly Pocket Money", "Daily Allowance"], index=0)
    ref_date = st.date_input("Today's / Reference Date", value=date.today())
    year, month = ref_date.year, ref_date.month
    days_in_month = calendar.monthrange(year, month)[1]

    allowance_input = st.number_input(
        "Monthly Pocket Money (₹)" if mode == "Monthly Pocket Money" else "Daily Allowance (₹)",
        min_value=0.0,
        value=None,
        step=50.0 if mode == "Monthly Pocket Money" else 10.0,
        placeholder="Enter amount or 0",
    )
    target_savings_input = st.number_input(
        "Monthly Savings Target (₹)",
        min_value=0.0,
        value=None,
        step=100.0,
        placeholder="e.g., 500",
    )
    show_daily_cut = st.checkbox("Optional: Show daily cut hint", value=False)

    allowance_val = float(allowance_input) if allowance_input is not None else 0.0
    target_savings = float(target_savings_input) if target_savings_input is not None else 0.0
    monthly_budget = allowance_val if mode == "Monthly Pocket Money" else allowance_val * days_in_month

    st.divider()
    st.caption(f"Auto-saved file: `{DATA_FILE.name}`")
    if st.button("Reset All History", width="stretch"):
        st.session_state.entries = []
        save_entries([])
        st.rerun()

left_col, right_col = st.columns([1.45, 1], gap="large")

df = pd.DataFrame(st.session_state.entries)
if df.empty:
    df = pd.DataFrame(columns=COLUMNS)

with left_col:
    st.subheader("Add Today's Expense")
    with st.form("expense_form", clear_on_submit=True):
        c1, c2, c3 = st.columns([1.5, 1.8, 1.2])
        with c1:
            entry_date = st.date_input("Date", value=ref_date)
        with c2:
            category = st.selectbox("Category", CATEGORIES)
        with c3:
            amount_input = st.number_input("Amount (₹)", min_value=0.0, value=None, step=10.0, placeholder="0 ok")
        note = st.text_input("Note (optional)", placeholder="e.g., bus, canteen, tea")
        submitted = st.form_submit_button("Save Expense", width="stretch")

        if submitted:
            amount_val = float(amount_input) if amount_input is not None else 0.0
            st.session_state.entries.append(
                {
                    "Date": entry_date.isoformat(),
                    "Year": entry_date.year,
                    "Month": entry_date.month,
                    "Day": entry_date.day,
                    "Category": category,
                    "Amount": amount_val,
                    "Note": note.strip(),
                }
            )
            save_entries(st.session_state.entries)
            st.success(f"Saved ₹{amount_val:.2f} under {category}!")
            st.rerun()

    month_df = df[(df["Year"] == year) & (df["Month"] == month)] if not df.empty else df
    total_spent = float(month_df["Amount"].sum()) if not month_df.empty else 0.0
    remaining = monthly_budget - total_spent

    st.subheader(f"Summary — {calendar.month_name[month]} {year}")
    m1, m2, m3 = st.columns(3)
    m1.metric("Budget", f"₹{monthly_budget:.2f}")
    m2.metric("Total Spent", f"₹{total_spent:.2f}")
    m3.metric("Remaining", f"₹{remaining:.2f}")

    today_str = ref_date.isoformat()
    yest_str = (ref_date - timedelta(days=1)).isoformat()
    today_spent = float(df[df["Date"] == today_str]["Amount"].sum()) if not df.empty else 0.0
    yest_spent = float(df[df["Date"] == yest_str]["Amount"].sum()) if not df.empty else 0.0
    diff = yest_spent - today_spent

    st.subheader("Yesterday vs Today")
    y1, y2 = st.columns(2)
    y1.metric(f"Yesterday ({yest_str})", f"₹{yest_spent:.2f}")
    if diff > 0:
        y2.metric(f"Today ({today_str})", f"₹{today_spent:.2f}", delta=f"₹{diff:.2f} less spent", delta_color="normal")
    elif diff < 0:
        y2.metric(f"Today ({today_str})", f"₹{today_spent:.2f}", delta=f"₹{abs(diff):.2f} more spent", delta_color="inverse")
    else:
        y2.metric(f"Today ({today_str})", f"₹{today_spent:.2f}", delta="Same as yesterday", delta_color="off")

    st.subheader("15-Day Reminder & Savings Target")
    mid_df = month_df[month_df["Day"] <= 15] if not month_df.empty else month_df
    mid_spent = float(mid_df["Amount"].sum()) if not mid_df.empty else 0.0
    mid_budget = monthly_budget * 0.5
    gap_to_target = max(0.0, target_savings - remaining)
    remaining_days = max(1, days_in_month - ref_date.day)

    if ref_date.day >= 15:
        mid_status = (
            f"First-15-days spent: ₹{mid_spent:.2f} / ₹{mid_budget:.2f} half-budget."
            if monthly_budget > 0
            else f"First-15-days spent: ₹{mid_spent:.2f}."
        )
        if target_savings > 0 and gap_to_target > 0:
            msg = (
                f"⏰ **15-Day Reminder:** ₹{target_savings:.2f} savings target reach panna innum **₹{gap_to_target:.2f}** "
                f"shortfall/save gap irukku. ({mid_status})"
            )
            if show_daily_cut:
                max_safe_daily = max(0.0, (remaining - target_savings) / remaining_days)
                msg += f" Optional daily pace: next {remaining_days} days-la daily avg ₹{max_safe_daily:.2f}-kulla vachikkanum."
            st.warning(msg)
        elif target_savings > 0:
            st.success(
                f"🎉 **15-Day Check:** Ippo irukkura ₹{remaining:.2f} balance vachu ₹{target_savings:.2f} target on track-la irukku. ({mid_status})"
            )
        else:
            st.info(f"📅 **15-Day Check:** {mid_status} (Savings target set panna innum exact gap kaattum.)")
    else:
        st.info(
            f"📅 Day {ref_date.day} of {days_in_month} — 15th-day checkpoint varumbodhu target reminder inga kaattum. "
            f"(First 15 days spent: ₹{mid_spent:.2f} / ₹{mid_budget:.2f})"
        )

    st.subheader("Smart Saving Suggestions")
    if not month_df.empty and total_spent > 0:
        cat_sums = month_df.groupby("Category")["Amount"].sum().sort_values(ascending=False)
        top_cat = cat_sums.index[0]
        top_amt = float(cat_sums.iloc[0])
        st.info(f"**Top Expense: {top_cat} (₹{top_amt:.2f})**\n\n{TIPS.get(top_cat, '')}")
    else:
        st.write("Expenses add pannunga — endha category-la athigama selavu aagudhu nu paathu saving tips kaaturen.")

with right_col:
    st.subheader("📅 Saved History (Date-wise)")
    st.caption("Indha list auto-save aagum — nalaiku open pannumbodhu pazhaya dates inga irukkum.")

    if df.empty:
        st.info("Innum edhuvum save aagala. Left side-la expense add pannunga!")
    else:
        sorted_dates = sorted(df["Date"].unique(), reverse=True)
        for d_str in sorted_dates:
            day_df = df[df["Date"] == d_str]
            day_total = float(day_df["Amount"].sum())
            label = f"{d_str}  —  Total: ₹{day_total:.2f}"
            with st.expander(label, expanded=(d_str == today_str)):
                for _, row in day_df.iterrows():
                    note_txt = f" ({row['Note']})" if row["Note"] else ""
                    st.write(f"• **{row['Category']}**: ₹{float(row['Amount']):.2f}{note_txt}")

    st.divider()
    year_df = df[df["Year"] == year] if not df.empty else df
    csv_bytes = year_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label=f"Backup CSV (pocket_saver_{year}.csv)",
        data=csv_bytes,
        file_name=f"pocket_saver_{year}.csv",
        mime="text/csv",
        width="stretch",
    )