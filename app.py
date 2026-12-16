import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
from datetime import date, datetime
import calendar

# -------------------- PAGE CONFIG --------------------
st.set_page_config(
    page_title="FINMATE | Personal Finance",
    page_icon="💙",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB = "finmate.db"

# -------------------- CUSTOM DESIGN --------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --navy: #173b67;
    --blue: #3478c8;
    --blue-dark: #245fa8;
    --blue-soft: #eaf3ff;
    --sky: #d8eaff;
    --ink: #20344d;
    --muted: #71839a;
    --line: #e2ebf5;
    --white: #ffffff;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    color: var(--ink);
}
.stApp {
    background: linear-gradient(135deg, #f5f9ff 0%, #edf5ff 52%, #f8fbff 100%);
}
[data-testid="stHeader"] {
    background: rgba(245,249,255,0.88);
}
.block-container {
    padding-top: 1.8rem;
    padding-bottom: 2.5rem;
    max-width: 1500px;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #ffffff 0%, #edf5ff 100%);
    border-right: 1px solid var(--line);
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: var(--ink);
}
[data-testid="stMetric"] {
    background: var(--white);
    border: 1px solid var(--line);
    padding: 20px 21px;
    border-radius: 22px;
    box-shadow: 0 7px 22px rgba(37, 86, 140, .07);
    transition: transform .2s ease, box-shadow .2s ease;
}
[data-testid="stMetric"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 11px 26px rgba(37, 86, 140, .11);
}
[data-testid="stMetricLabel"] {
    color: var(--muted);
    font-weight: 600;
}
[data-testid="stMetricValue"] {
    color: var(--navy);
    font-weight: 800;
}
div.stButton > button, div.stFormSubmitButton > button,
[data-testid="stDownloadButton"] > button {
    background: linear-gradient(135deg, #438bd8, #2868b5);
    color: white;
    border: 0;
    border-radius: 14px;
    min-height: 43px;
    font-weight: 700;
    box-shadow: 0 5px 13px rgba(42, 105, 180, .16);
    transition: all .2s ease;
}
div.stButton > button:hover, div.stFormSubmitButton > button:hover,
[data-testid="stDownloadButton"] > button:hover {
    background: linear-gradient(135deg, #3478c8, #1e579c);
    color: white;
    border: 0;
    transform: translateY(-1px);
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,.96);
    border: 1px solid var(--line);
    border-radius: 22px;
    padding: 16px;
    box-shadow: 0 6px 20px rgba(37, 86, 140, .055);
}
div[data-testid="stDataFrame"] {
    border: 1px solid var(--line);
    border-radius: 15px;
    overflow: hidden;
}
.stTextInput input, .stNumberInput input, .stDateInput input,
.stSelectbox [data-baseweb="select"] > div {
    border-radius: 12px !important;
    border-color: #d8e5f3 !important;
}
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #76b7f2, #3478c8);
    border-radius: 20px;
}
.stProgress > div > div {
    background: #e7f0fa;
    border-radius: 20px;
}
div[role="radiogroup"] label {
    border-radius: 12px;
}
h1, h2, h3 {
    color: var(--navy);
    letter-spacing: -.35px;
}
.small-muted {
    color: var(--muted);
    font-size: 13px;
}
.brand {
    font-size: 26px;
    font-weight: 800;
    color: var(--navy);
    letter-spacing: -1px;
}
.hero-title {
    font-size: 32px;
    font-weight: 800;
    color: var(--navy);
    letter-spacing: -1px;
}
.hero-sub {
    color: var(--muted);
    margin-top: -10px;
    font-size: 14px;
}
.purple-chip {
    display: inline-block;
    background: #e3f0ff;
    color: #2868b5;
    border-radius: 20px;
    padding: 6px 11px;
    font-size: 12px;
    font-weight: 700;
}
[data-testid="stAlert"] {
    border-radius: 15px;
}
hr {
    border-color: var(--line);
}
</style>
""", unsafe_allow_html=True)

# -------------------- DATABASE --------------------
def db():
    return sqlite3.connect(DB, check_same_thread=False)

def init_db():
    with db() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            trans_date TEXT NOT NULL,
            trans_type TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            note TEXT
        )
        """)
        conn.execute("""
        CREATE TABLE IF NOT EXISTS goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            target REAL NOT NULL,
            saved REAL NOT NULL DEFAULT 0
        )
        """)
        conn.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value REAL NOT NULL
        )
        """)
        conn.execute(
            "INSERT OR IGNORE INTO settings(key, value) VALUES('monthly_budget', 3000000)"
        )

def get_transactions():
    with db() as conn:
        df = pd.read_sql_query(
            "SELECT * FROM transactions ORDER BY trans_date DESC, id DESC",
            conn
        )
    if not df.empty:
        df["trans_date"] = pd.to_datetime(df["trans_date"])
    return df

def add_transaction(d, t, c, amount, note):
    with db() as conn:
        conn.execute(
            """INSERT INTO transactions
            (trans_date, trans_type, category, amount, note)
            VALUES (?, ?, ?, ?, ?)""",
            (str(d), t, c, float(amount), note)
        )

def remove_transaction(tid):
    with db() as conn:
        conn.execute("DELETE FROM transactions WHERE id = ?", (int(tid),))

def get_budget():
    with db() as conn:
        row = conn.execute(
            "SELECT value FROM settings WHERE key='monthly_budget'"
        ).fetchone()
    return float(row[0]) if row else 3000000.0

def set_budget(value):
    with db() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO settings(key, value) VALUES('monthly_budget', ?)",
            (float(value),)
        )

def get_goals():
    with db() as conn:
        return pd.read_sql_query("SELECT * FROM goals ORDER BY id DESC", conn)

def add_goal(name, target, saved):
    with db() as conn:
        conn.execute(
            "INSERT INTO goals(name, target, saved) VALUES (?, ?, ?)",
            (name, float(target), float(saved))
        )

def update_goal(gid, saved):
    with db() as conn:
        conn.execute("UPDATE goals SET saved=? WHERE id=?", (float(saved), int(gid)))

def delete_goal(gid):
    with db() as conn:
        conn.execute("DELETE FROM goals WHERE id=?", (int(gid),))

init_db()
df = get_transactions()
goals = get_goals()

# -------------------- SIDEBAR --------------------
with st.sidebar:
    st.markdown('<div class="brand">◉ FINMATE</div>', unsafe_allow_html=True)
    st.caption("PERSONAL FINANCE")
    st.divider()

    page = st.radio(
        "MENU",
        ["Dashboard", "Transactions", "Wallet", "Goals", "Budget", "Analytics", "Settings"],
        label_visibility="visible"
    )

    st.divider()
    st.caption("Smart money. Better future.")
    st.markdown('<span class="purple-chip">STEAM PROJECT · 2026</span>', unsafe_allow_html=True)

# -------------------- HELPERS --------------------
def money(x):
    return f"{x:,.0f} đ".replace(",", ".")

def month_data(data, chosen):
    if data.empty:
        return data.copy()
    return data[
        (data["trans_date"].dt.month == chosen.month) &
        (data["trans_date"].dt.year == chosen.year)
    ].copy()

def card_title(title, subtitle=None):
    st.markdown(f"### {title}")
    if subtitle:
        st.markdown(f'<div class="small-muted">{subtitle}</div>', unsafe_allow_html=True)

# -------------------- DASHBOARD --------------------
if page == "Dashboard":
    st.markdown('<div class="hero-title">Welcome back!</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-sub">Đây là thời điểm tốt để quản lý tài chính của bạn.</div>',
        unsafe_allow_html=True
    )
    st.write("")

    selected = st.date_input("📅 Chọn tháng thống kê", value=date.today(), key="dash_month")
    mdf = month_data(df, selected)

    income = mdf.loc[mdf["trans_type"] == "Thu nhập", "amount"].sum() if not mdf.empty else 0
    expense = mdf.loc[mdf["trans_type"] == "Chi tiêu", "amount"].sum() if not mdf.empty else 0
    balance = income - expense
    all_saved = goals["saved"].sum() if not goals.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total balance · Số dư", money(balance))
    c2.metric("Income · Thu nhập", money(income))
    c3.metric("Expense · Chi tiêu", money(expense))
    c4.metric("Total savings · Tiết kiệm mục tiêu", money(all_saved))

    st.write("")
    left, right = st.columns([2.1, 1])

    with left:
        with st.container(border=True):
            card_title("Money flow · Dòng tiền", "So sánh thu nhập và chi tiêu theo tháng")
            if not df.empty:
                temp = df.copy()
                temp["month"] = temp["trans_date"].dt.to_period("M").astype(str)
                chart_data = temp.pivot_table(
                    index="month", columns="trans_type", values="amount",
                    aggfunc="sum", fill_value=0
                ).reset_index()
                for col in ["Thu nhập", "Chi tiêu"]:
                    if col not in chart_data.columns:
                        chart_data[col] = 0
                chart_data = chart_data.tail(7)
                fig = px.bar(
                    chart_data, x="month", y=["Thu nhập", "Chi tiêu"],
                    barmode="group",
                    color_discrete_sequence=["#3478c8", "#a9d2f7"]
                )
                fig.update_layout(
                    height=290, margin=dict(l=5, r=5, t=15, b=5),
                    paper_bgcolor="rgba(255,255,255,0)", plot_bgcolor="rgba(255,255,255,0)",
                    legend_title_text="", font_color="#71839a",
                    xaxis_title="", yaxis_title="VNĐ"
                )
                fig.update_xaxes(showgrid=False)
                fig.update_yaxes(gridcolor="#f0eef5", zeroline=False)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Thêm giao dịch để xem biểu đồ dòng tiền.")

    with right:
        with st.container(border=True):
            card_title("Budget · Ngân sách", "Mức sử dụng trong tháng")
            budget = get_budget()
            ratio = min(expense / budget, 1) if budget > 0 else 0
            fig = px.pie(
                names=["Đã chi", "Còn lại"],
                values=[min(expense, budget), max(budget-expense, 0)],
                hole=0.72,
                color_discrete_sequence=["#3478c8", "#e4f1ff"]
            )
            fig.update_layout(
                height=205, margin=dict(l=0, r=0, t=0, b=0),
                showlegend=False, paper_bgcolor="white",
                annotations=[dict(
                    text=f"{ratio*100:.0f}%",
                    x=0.5, y=0.5, font_size=25,
                    font_color="#30264e", showarrow=False
                )]
            )
            st.plotly_chart(fig, use_container_width=True)
            st.caption(f"Đã sử dụng {money(expense)} / {money(budget)}")

    lower_left, lower_right = st.columns([2.1, 1])

    with lower_left:
        with st.container(border=True):
            card_title("Recent transactions · Giao dịch gần đây")
            if not mdf.empty:
                show = mdf[["trans_date", "trans_type", "category", "amount", "note"]].head(5).copy()
                show["trans_date"] = show["trans_date"].dt.strftime("%d/%m/%Y")
                show["amount"] = show.apply(
                    lambda r: ("+" if r["trans_type"] == "Thu nhập" else "-") + money(r["amount"]),
                    axis=1
                )
                show.columns = ["Ngày", "Loại", "Danh mục", "Số tiền", "Ghi chú"]
                st.dataframe(show, use_container_width=True, hide_index=True)
            else:
                st.info("Chưa có giao dịch trong tháng này.")

    with lower_right:
        with st.container(border=True):
            card_title("Saving goals · Mục tiêu tiết kiệm")
            if not goals.empty:
                for _, g in goals.head(4).iterrows():
                    pct = min(g["saved"] / g["target"], 1) if g["target"] > 0 else 0
                    st.markdown(f"**{g['name']}**")
                    st.progress(pct)
                    st.caption(f"{money(g['saved'])} / {money(g['target'])} · {pct*100:.0f}%")
            else:
                st.info("Thêm mục tiêu tiết kiệm tại mục Goals.")

# -------------------- TRANSACTIONS --------------------
elif page == "Transactions":
    st.markdown('<div class="hero-title">Transactions</div>', unsafe_allow_html=True)
    st.caption("Quản lý toàn bộ khoản thu và chi của bạn.")

    with st.container(border=True):
        card_title("Add new transaction · Thêm giao dịch")
        with st.form("add_transaction", clear_on_submit=True):
            a, b = st.columns(2)
            d = a.date_input("Ngày giao dịch", value=date.today())
            t = b.selectbox("Loại giao dịch", ["Chi tiêu", "Thu nhập"])
            c = a.selectbox(
                "Danh mục",
                ["Ăn uống", "Học tập", "Đi lại", "Nhà ở", "Y tế",
                 "Giải trí", "Mua sắm", "Lương", "Thưởng", "Khác"]
            )
            amount = b.number_input("Số tiền (VNĐ)", min_value=0, step=10000)
            note = st.text_input("Ghi chú")
            submitted = st.form_submit_button("＋ Lưu giao dịch")
            if submitted:
                if amount > 0:
                    add_transaction(d, t, c, amount, note)
                    st.success("Đã lưu giao dịch!")
                    st.rerun()
                else:
                    st.error("Số tiền phải lớn hơn 0.")

    with st.container(border=True):
        card_title("Transaction history · Lịch sử giao dịch")
        if not df.empty:
            st.dataframe(df, use_container_width=True, hide_index=True)
            ids = df["id"].tolist()
            selected_id = st.selectbox("Chọn ID giao dịch muốn xóa", ids)
            if st.button("Xóa giao dịch đã chọn"):
                remove_transaction(selected_id)
                st.success("Đã xóa giao dịch.")
                st.rerun()
            csv = df.to_csv(index=False).encode("utf-8-sig")
            st.download_button("Tải dữ liệu CSV", csv, "finmate_transactions.csv", "text/csv")
        else:
            st.info("Chưa có dữ liệu. Hãy thêm giao dịch đầu tiên.")

# -------------------- WALLET --------------------
elif page == "Wallet":
    st.markdown('<div class="hero-title">Wallet · Ví tiền</div>', unsafe_allow_html=True)
    st.caption("Tổng hợp dòng tiền hiện có.")
    total_income = df.loc[df["trans_type"] == "Thu nhập", "amount"].sum() if not df.empty else 0
    total_expense = df.loc[df["trans_type"] == "Chi tiêu", "amount"].sum() if not df.empty else 0
    a, b, c = st.columns(3)
    a.metric("Tổng thu nhập", money(total_income))
    b.metric("Tổng chi tiêu", money(total_expense))
    c.metric("Số dư hiện tại", money(total_income-total_expense))
    with st.container(border=True):
        card_title("Wallet overview · Tổng quan ví")
        st.caption("Số dư được tính từ tổng thu nhập trừ tổng chi tiêu đã nhập.")

# -------------------- GOALS --------------------
elif page == "Goals":
    st.markdown('<div class="hero-title">Saving goals · Mục tiêu tiết kiệm</div>', unsafe_allow_html=True)
    st.caption("Theo dõi tiến độ các mục tiêu tài chính.")
    with st.container(border=True):
        card_title("Create a goal · Tạo mục tiêu")
        with st.form("goal_form", clear_on_submit=True):
            name = st.text_input("Tên mục tiêu", placeholder="Ví dụ: Mua laptop")
            a, b = st.columns(2)
            target = a.number_input("Số tiền mục tiêu (VNĐ)", min_value=0, step=100000)
            saved = b.number_input("Đã tiết kiệm (VNĐ)", min_value=0, step=50000)
            if st.form_submit_button("＋ Thêm mục tiêu"):
                if name.strip() and target > 0:
                    add_goal(name.strip(), target, saved)
                    st.success("Đã thêm mục tiêu.")
                    st.rerun()
                else:
                    st.error("Hãy nhập tên và số tiền mục tiêu hợp lệ.")

    goals = get_goals()
    with st.container(border=True):
        card_title("Your goals · Các mục tiêu")
        if not goals.empty:
            for _, g in goals.iterrows():
                pct = min(g["saved"]/g["target"], 1) if g["target"] > 0 else 0
                st.markdown(f"**{g['name']}**")
                st.progress(pct)
                st.caption(f"Đã có {money(g['saved'])} / {money(g['target'])} · Hoàn thành {pct*100:.1f}%")
            gid = st.selectbox("Chọn mục tiêu để cập nhật", goals["id"].tolist())
            current = goals.loc[goals["id"] == gid, "saved"].iloc[0]
            new_saved = st.number_input("Số tiền đã tiết kiệm mới (VNĐ)", min_value=0, value=int(current), step=50000)
            x, y = st.columns(2)
            if x.button("Cập nhật tiến độ"):
                update_goal(gid, new_saved)
                st.rerun()
            if y.button("Xóa mục tiêu"):
                delete_goal(gid)
                st.rerun()
        else:
            st.info("Bạn chưa tạo mục tiêu tiết kiệm nào.")

# -------------------- BUDGET --------------------
elif page == "Budget":
    st.markdown('<div class="hero-title">Budget · Ngân sách</div>', unsafe_allow_html=True)
    st.caption("Thiết lập giới hạn chi tiêu theo tháng.")
    budget = get_budget()
    with st.container(border=True):
        card_title("Monthly budget · Ngân sách tháng")
        new_budget = st.number_input("Ngân sách dự kiến (VNĐ)", min_value=0, value=int(budget), step=100000)
        if st.button("Lưu ngân sách"):
            set_budget(new_budget)
            st.success("Đã cập nhật ngân sách.")
            st.rerun()

    selected = st.date_input("Chọn tháng", value=date.today(), key="budget_month")
    mdf = month_data(df, selected)
    expense = mdf.loc[mdf["trans_type"] == "Chi tiêu", "amount"].sum() if not mdf.empty else 0
    remaining = new_budget - expense
    a, b, c = st.columns(3)
    a.metric("Ngân sách", money(new_budget))
    b.metric("Đã chi", money(expense))
    c.metric("Còn lại", money(remaining))
    if remaining < 0:
        st.error("Bạn đã vượt ngân sách.")
    else:
        st.success(f"Bạn còn {money(remaining)} trong ngân sách.")
    st.progress(min(expense/new_budget, 1) if new_budget > 0 else 0)

# -------------------- ANALYTICS --------------------
elif page == "Analytics":
    st.markdown('<div class="hero-title">Analytics · Phân tích dữ liệu</div>', unsafe_allow_html=True)
    st.caption("Khám phá thói quen chi tiêu từ dữ liệu giao dịch.")
    if not df.empty:
        expenses = df[df["trans_type"] == "Chi tiêu"].copy()
        if not expenses.empty:
            category = expenses.groupby("category", as_index=False)["amount"].sum()
            fig = px.bar(category, x="category", y="amount",
                         color="amount", color_continuous_scale=["#c8e2ff", "#3478c8"])
            fig.update_layout(height=350, paper_bgcolor="rgba(255,255,255,0)", plot_bgcolor="rgba(255,255,255,0)",
                              margin=dict(l=10, r=10, t=20, b=10),
                              xaxis_title="", yaxis_title="VNĐ", coloraxis_showscale=False)
            with st.container(border=True):
                card_title("Expense by category · Chi tiêu theo danh mục")
                st.plotly_chart(fig, use_container_width=True)

            expenses["month"] = expenses["trans_date"].dt.to_period("M").astype(str)
            trend = expenses.groupby("month", as_index=False)["amount"].sum()
            with st.container(border=True):
                card_title("Monthly expense trend · Xu hướng chi tiêu")
                fig2 = px.line(trend, x="month", y="amount", markers=True)
                fig2.update_traces(line_color="#3478c8")
                fig2.update_layout(height=300, paper_bgcolor="rgba(255,255,255,0)", plot_bgcolor="rgba(255,255,255,0)",
                                   margin=dict(l=10, r=10, t=20, b=10),
                                   xaxis_title="", yaxis_title="VNĐ")
                st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("Chưa có khoản chi tiêu để phân tích.")
    else:
        st.info("Hãy thêm dữ liệu giao dịch trước.")

# -------------------- SETTINGS --------------------
elif page == "Settings":
    st.markdown('<div class="hero-title">Settings · Cài đặt</div>', unsafe_allow_html=True)
    with st.container(border=True):
        card_title("About FINMATE")
        st.write("FINMATE là sản phẩm dự án STEAM kết hợp Toán học và Tin học.")
        st.write("Các dữ liệu được lưu cục bộ trong tệp finmate.db trên máy tính.")
        st.warning("Đây là ứng dụng học tập thử nghiệm, không kết nối ngân hàng và không thay thế tư vấn tài chính.")
        if st.button("Làm mới dữ liệu hiển thị"):
            st.rerun()

st.markdown("---")
st.markdown(
    '<div style="text-align:center;color:#9994a8;font-size:12px;">FINMATE · Smart money, better future · STEAM Project</div>',
    unsafe_allow_html=True
)
