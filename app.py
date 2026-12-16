import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
from datetime import date, datetime
import calendar

# -------------------- PAGE CONFIG --------------------
st.set_page_config(
    page_title="FINMATE | Quản lý tài chính cá nhân",
    page_icon="💙",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB = "finmate.db"

# -------------------- CUSTOM DESIGN --------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap');
:root { --blue:#3978e8; --blue2:#65a8ff; --ink:#20304b; --muted:#77849a; --line:#e7effb; }
html, body, [class*="css"] { font-family:'Be Vietnam Pro',sans-serif; }
.stApp { background:linear-gradient(135deg,#f4f8ff 0%,#edf5ff 48%,#f8fbff 100%); color:var(--ink); }
[data-testid="stHeader"] { background:rgba(244,248,255,.78); }
.block-container { padding-top:1.55rem; padding-bottom:2.4rem; max-width:1500px; }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#eaf3ff 0%,#f7faff 100%); border-right:1px solid #dce9fb; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#365276; }
[data-testid="stSidebar"] [data-testid="stRadio"] label { border-radius:13px; padding:7px 10px; transition:all .2s ease; }
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:#dcecff; }
[data-testid="stMetric"], div[data-testid="stVerticalBlockBorderWrapper"] {
 background:rgba(255,255,255,.92); border:1px solid rgba(213,229,250,.95); border-radius:22px;
 box-shadow:0 9px 25px rgba(56,112,190,.10),0 2px 7px rgba(48,91,150,.06);
 transition:transform .22s ease,box-shadow .22s ease; position:relative; overflow:hidden;
}
[data-testid="stMetric"] { padding:19px 20px; }
div[data-testid="stVerticalBlockBorderWrapper"] { padding:15px; }
[data-testid="stMetric"]:hover, div[data-testid="stVerticalBlockBorderWrapper"]:hover { transform:translateY(-2px); box-shadow:0 13px 30px rgba(56,112,190,.15),0 3px 9px rgba(48,91,150,.07); }
[data-testid="stMetric"]:after, div[data-testid="stVerticalBlockBorderWrapper"]:after { content:'✦'; position:absolute; right:14px; top:9px; color:#a9d2ff; opacity:.65; font-size:14px; animation:twinkle 2.8s ease-in-out infinite; pointer-events:none; }
@keyframes twinkle { 0%,100%{opacity:.25;transform:scale(.8) rotate(0)} 50%{opacity:.9;transform:scale(1.15) rotate(18deg)} }
[data-testid="stMetricLabel"] { color:#71829b; font-weight:600; }
[data-testid="stMetricValue"] { color:#245ca9; font-weight:800; }
div.stButton>button, div.stFormSubmitButton>button, div.stDownloadButton>button { background:linear-gradient(110deg,#3978e8,#68adff); color:white; border:0; border-radius:14px; min-height:43px; font-weight:700; box-shadow:0 5px 13px rgba(57,120,232,.2); transition:all .2s ease; }
div.stButton>button:hover, div.stFormSubmitButton>button:hover, div.stDownloadButton>button:hover { background:linear-gradient(110deg,#2868d7,#559cf2); color:white; border:0; transform:translateY(-2px); box-shadow:0 8px 18px rgba(57,120,232,.28); }
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stDateInput"] input,[data-testid="stSelectbox"] div[data-baseweb="select"] { border-radius:12px!important; }
[data-testid="stDataFrame"], [data-testid="stTable"] { border-radius:15px; overflow:hidden; }
[data-testid="stProgressBar"] > div > div { background:linear-gradient(90deg,#3978e8,#78c4ff); border-radius:20px; }
h1,h2,h3 { color:#203b62; }
.small-muted { color:#8291a7; font-size:13px; }
.brand { font-size:25px; font-weight:800; color:#245ca9; letter-spacing:-1px; }
.hero-title { font-size:30px; font-weight:800; color:#234d80; letter-spacing:-.8px; }
.hero-sub { color:#7c8da5; margin-top:-10px; font-size:14px; }
.blue-chip { display:inline-block; background:#e2efff; color:#3978c8; border-radius:20px; padding:6px 11px; font-size:11px; font-weight:800; }
[data-testid="stAlert"] { border-radius:15px; }
@media (max-width: 700px) { .block-container{padding-left:1rem;padding-right:1rem}.hero-title{font-size:25px} }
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
        # Nếu đã xóa hết giao dịch, đặt lại bộ đếm ID để lần thêm tiếp theo bắt đầu từ 1.
        remaining = conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
        if remaining == 0:
            conn.execute("DELETE FROM sqlite_sequence WHERE name='transactions'")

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
        # Nếu đã xóa hết mục tiêu, đặt lại bộ đếm ID để lần tạo tiếp theo bắt đầu từ 1.
        remaining = conn.execute("SELECT COUNT(*) FROM goals").fetchone()[0]
        if remaining == 0:
            conn.execute("DELETE FROM sqlite_sequence WHERE name='goals'")

init_db()
df = get_transactions()
goals = get_goals()

# -------------------- SIDEBAR --------------------
with st.sidebar:
    st.markdown('<div class="brand">◉ FINMATE</div>', unsafe_allow_html=True)
    st.caption("QUẢN LÝ TÀI CHÍNH CÁ NHÂN")
    st.divider()

    page = st.radio(
        "DANH MỤC",
        ["Tổng quan", "Giao dịch", "Ví tiền", "Mục tiêu", "Ngân sách", "Phân tích", "Cài đặt"],
        label_visibility="visible"
    )

    st.divider()
    st.caption("Quản lý tốt · Tương lai vững")
    st.markdown('<span class="blue-chip">DỰ ÁN STEAM · 2026</span>', unsafe_allow_html=True)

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
if page == "Tổng quan":
    st.markdown('<div class="hero-title">Chào mừng bạn quay lại!</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-sub">Đây là thời điểm tốt để quản lý tài chính của bạn.</div>',
        unsafe_allow_html=True
    )
    st.write("")

    selected = st.date_input("📅 Chọn tháng xem thống kê", value=date.today(), key="dash_month")
    mdf = month_data(df, selected)

    income = mdf.loc[mdf["trans_type"] == "Thu nhập", "amount"].sum() if not mdf.empty else 0
    expense = mdf.loc[mdf["trans_type"] == "Chi tiêu", "amount"].sum() if not mdf.empty else 0
    balance = income - expense
    all_saved = goals["saved"].sum() if not goals.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Số dư hiện tại", money(balance))
    c2.metric("Thu nhập tháng này", money(income))
    c3.metric("Chi tiêu tháng này", money(expense))
    c4.metric("Tổng tiền đã tiết kiệm", money(all_saved))

    st.write("")
    left, right = st.columns([2.1, 1])

    with left:
        with st.container(border=True):
            card_title("Dòng tiền", "So sánh thu nhập và chi tiêu theo tháng")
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
                    color_discrete_sequence=["#2878e8", "#9bcfff"]
                )
                fig.update_layout(
                    height=290, margin=dict(l=5, r=5, t=15, b=5),
                    paper_bgcolor="white", plot_bgcolor="white",
                    legend_title_text="", font_color="#637d9f",
                    xaxis_title="", yaxis_title="VNĐ"
                )
                fig.update_xaxes(showgrid=False)
                fig.update_yaxes(gridcolor="#e5efff", zeroline=False)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Thêm giao dịch để xem biểu đồ dòng tiền.")

    with right:
        with st.container(border=True):
            card_title("Ngân sách", "Mức sử dụng trong tháng")
            budget = get_budget()
            ratio = min(expense / budget, 1) if budget > 0 else 0
            fig = px.pie(
                names=["Đã chi", "Còn lại"],
                values=[min(expense, budget), max(budget-expense, 0)],
                hole=0.72,
                color_discrete_sequence=["#2878e8", "#dcecff"]
            )
            fig.update_layout(
                height=205, margin=dict(l=0, r=0, t=0, b=0),
                showlegend=False, paper_bgcolor="white",
                annotations=[dict(
                    text=f"{ratio*100:.0f}%",
                    x=0.5, y=0.5, font_size=25,
                    font_color="#174b91", showarrow=False
                )]
            )
            st.plotly_chart(fig, use_container_width=True)
            st.caption(f"Đã sử dụng {money(expense)} / {money(budget)}")

    lower_left, lower_right = st.columns([2.1, 1])

    with lower_left:
        with st.container(border=True):
            card_title("Giao dịch gần đây")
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
            card_title("Mục tiêu tiết kiệm")
            if not goals.empty:
                for _, g in goals.head(4).iterrows():
                    pct = min(g["saved"] / g["target"], 1) if g["target"] > 0 else 0
                    st.markdown(f"**{g['name']}**")
                    st.progress(pct)
                    st.caption(f"{money(g['saved'])} / {money(g['target'])} · {pct*100:.0f}%")
            else:
                st.info("Thêm mục tiêu tiết kiệm tại mục Mục tiêu.")

# -------------------- TRANSACTIONS --------------------
elif page == "Giao dịch":
    st.markdown('<div class="hero-title">Giao dịch</div>', unsafe_allow_html=True)
    st.caption("Quản lý toàn bộ khoản thu và chi của bạn.")

    with st.container(border=True):
        card_title("Thêm giao dịch mới")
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
        card_title("Lịch sử giao dịch")
        if not df.empty:
            # STT chỉ dùng để hiển thị, luôn được đánh lại từ 1 sau mỗi lần xóa.
            history = df[["trans_date", "trans_type", "category", "amount", "note"]].copy()
            history.insert(0, "STT", range(1, len(history) + 1))
            history["trans_date"] = history["trans_date"].dt.strftime("%d/%m/%Y")
            history.columns = ["STT", "Ngày", "Loại", "Danh mục", "Số tiền (VNĐ)", "Ghi chú"]
            st.dataframe(history, use_container_width=True, hide_index=True)

            ids = df["id"].tolist()
            selected_id = st.selectbox(
                "Chọn giao dịch muốn xóa",
                ids,
                format_func=lambda value: f"Giao dịch {ids.index(value) + 1}"
            )
            if st.button("Xóa giao dịch đã chọn"):
                remove_transaction(selected_id)
                st.success("Đã xóa giao dịch. Thứ tự hiển thị đã được cập nhật.")
                st.rerun()
            csv = history.to_csv(index=False).encode("utf-8-sig")
            st.download_button("Tải dữ liệu CSV", csv, "finmate_transactions.csv", "text/csv")
        else:
            st.info("Chưa có dữ liệu. Hãy thêm giao dịch đầu tiên.")

# -------------------- WALLET --------------------
elif page == "Ví tiền":
    st.markdown('<div class="hero-title">Ví tiền</div>', unsafe_allow_html=True)
    st.caption("Tổng hợp dòng tiền hiện có.")
    total_income = df.loc[df["trans_type"] == "Thu nhập", "amount"].sum() if not df.empty else 0
    total_expense = df.loc[df["trans_type"] == "Chi tiêu", "amount"].sum() if not df.empty else 0
    a, b, c = st.columns(3)
    a.metric("Tổng thu nhập", money(total_income))
    b.metric("Tổng chi tiêu", money(total_expense))
    c.metric("Số dư hiện tại", money(total_income-total_expense))
    with st.container(border=True):
        card_title("Tổng quan ví tiền")
        st.caption("Số dư được tính từ tổng thu nhập trừ tổng chi tiêu đã nhập.")

# -------------------- GOALS --------------------
elif page == "Mục tiêu":
    st.markdown('<div class="hero-title">Mục tiêu tiết kiệm</div>', unsafe_allow_html=True)
    st.caption("Theo dõi tiến độ các mục tiêu tài chính.")
    with st.container(border=True):
        card_title("Tạo mục tiêu mới")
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
        card_title("Các mục tiêu của bạn")
        if not goals.empty:
            for number, (_, g) in enumerate(goals.iterrows(), start=1):
                pct = min(g["saved"]/g["target"], 1) if g["target"] > 0 else 0
                st.markdown(f"**{number}. {g['name']}**")
                st.progress(pct)
                st.caption(f"Đã có {money(g['saved'])} / {money(g['target'])} · Hoàn thành {pct*100:.1f}%")
            goal_ids = goals["id"].tolist()
            gid = st.selectbox(
                "Chọn mục tiêu để cập nhật",
                goal_ids,
                format_func=lambda value: f"Mục tiêu {goal_ids.index(value) + 1}"
            )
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
elif page == "Ngân sách":
    st.markdown('<div class="hero-title">Ngân sách</div>', unsafe_allow_html=True)
    st.caption("Thiết lập giới hạn chi tiêu theo tháng.")
    budget = get_budget()
    with st.container(border=True):
        card_title("Ngân sách hằng tháng")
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
elif page == "Phân tích":
    st.markdown('<div class="hero-title">Phân tích dữ liệu</div>', unsafe_allow_html=True)
    st.caption("Khám phá thói quen chi tiêu từ dữ liệu giao dịch.")
    if not df.empty:
        expenses = df[df["trans_type"] == "Chi tiêu"]
        if not expenses.empty:
            category = expenses.groupby("category", as_index=False)["amount"].sum()
            fig = px.bar(category, x="category", y="amount",
                         color="amount", color_continuous_scale=["#b9dcff", "#2878e8"])
            fig.update_layout(height=350, paper_bgcolor="white", plot_bgcolor="white",
                              margin=dict(l=10, r=10, t=20, b=10),
                              xaxis_title="", yaxis_title="VNĐ", coloraxis_showscale=False)
            with st.container(border=True):
                card_title("Chi tiêu theo danh mục")
                st.plotly_chart(fig, use_container_width=True)

            expenses["month"] = expenses["trans_date"].dt.to_period("M").astype(str)
            trend = expenses.groupby("month", as_index=False)["amount"].sum()
            with st.container(border=True):
                card_title("Xu hướng chi tiêu theo tháng")
                fig2 = px.line(trend, x="month", y="amount", markers=True)
                fig2.update_traces(line_color="#2878e8")
                fig2.update_layout(height=300, paper_bgcolor="white", plot_bgcolor="white",
                                   margin=dict(l=10, r=10, t=20, b=10),
                                   xaxis_title="", yaxis_title="VNĐ")
                st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("Chưa có khoản chi tiêu để phân tích.")
    else:
        st.info("Hãy thêm dữ liệu giao dịch trước.")

# -------------------- SETTINGS --------------------
elif page == "Cài đặt":
    st.markdown('<div class="hero-title">Cài đặt</div>', unsafe_allow_html=True)
    with st.container(border=True):
        card_title("Giới thiệu FINMATE")
        st.write("FINMATE là sản phẩm dự án STEAM kết hợp Toán học và Tin học.")
        st.write("Các dữ liệu được lưu cục bộ trong tệp finmate.db trên máy tính.")
        st.warning("Đây là ứng dụng học tập thử nghiệm, không kết nối ngân hàng và không thay thế tư vấn tài chính.")
        if st.button("Làm mới dữ liệu hiển thị"):
            st.rerun()

st.markdown("---")
st.markdown(
    '<div style="text-align:center;color:#9994a8;font-size:12px;">FINMATE · Quản lý tốt, tương lai vững · Dự án STEAM</div>',
    unsafe_allow_html=True
)