"""
Sarmaya Guide - Plan the goal. Protect the date.
Prototype of a goal-based robo-advisor for Pakistan (FinTech Assignment 4).

All numbers are demo assumptions. This is a learning prototype, not financial advice.
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Sarmaya Guide",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------------
# Look and feel
# ----------------------------------------------------------------------------
GREEN = "#0B6E4F"
GOLD = "#F2B134"
RED = "#D1495B"
C_GROWTH, C_INCOME, C_SAFE = "#F4A261", "#2A9D8F", "#264653"

st.markdown(
    """
<style>
.block-container {padding-top: 1.4rem; max-width: 1200px;}
.hero {background: linear-gradient(135deg,#0B6E4F 0%,#14967a 62%,#F2B134 150%);
       border-radius: 22px; padding: 26px 32px; color: #fff; display: flex;
       gap: 24px; align-items: center; margin-bottom: 14px;}
.hero h1 {margin: 0; font-size: 2.3rem; color: #fff; line-height: 1.1;}
.hero p {margin: 6px 0 0 0; font-size: 1.1rem; opacity: .95;}
.stat {background: #ffffff; color: #1b2a24; border: 1px solid #e3eee8; border-radius: 16px;
       padding: 14px 16px; box-shadow: 0 2px 8px rgba(11,110,79,.08); height: 100%;}
.stat .big {font-size: 1.7rem; font-weight: 800; color: #0B6E4F; line-height: 1.2;}
.stat .small {color: #4d5b55; font-size: .88rem;}
.card {background: #ffffff; color: #1b2a24; border: 1px solid #e3eee8; border-radius: 16px;
       padding: 14px 16px; height: 100%; box-shadow: 0 2px 8px rgba(11,110,79,.06);}
.card h4 {margin: 0 0 6px 0; color: #0B6E4F;}
.chip {display: inline-block; padding: 5px 12px; border-radius: 999px; margin: 3px 4px 3px 0;
       font-size: .9rem; font-weight: 600;}
.chip.on {background: #0B6E4F; color: #fff;}
.chip.off {background: #e9eeeb; color: #8a968f;}
.chip.prem {background: #F2B134; color: #3b2a00;}
.note {background: #fff7e0; color: #3b2a00; border-left: 5px solid #F2B134; padding: 10px 14px;
       border-radius: 8px; margin: 8px 0;}
</style>
""",
    unsafe_allow_html=True,
)

LOGO = (
    '<svg width="86" height="86" viewBox="0 0 100 100">'
    '<circle cx="50" cy="50" r="46" fill="#fff" opacity=".16"/>'
    '<circle cx="50" cy="50" r="37" fill="none" stroke="#fff" stroke-width="4"/>'
    '<polygon points="50,15 61,50 39,50" fill="#fff"/>'
    '<polygon points="50,85 61,50 39,50" fill="#F2B134"/>'
    '<circle cx="50" cy="50" r="5" fill="#0B6E4F"/></svg>'
)

# ----------------------------------------------------------------------------
# Language (light Urdu support for menu and headline)
# ----------------------------------------------------------------------------
TXT = {
    "English": {
        "tagline": "Plan the goal. Protect the date.",
        "pages": {
            "home": "🏠 Home",
            "plan": "📋 My Plan",
            "price": "📈 Live Goal Price",
            "shield": "🛡️ Deadline Shield",
            "kameti": "🤝 Kameti Bridge",
            "rhythm": "🌾 Income Rhythm",
            "family": "👨‍👩‍👧 Family Goal Pool",
            "score": "🎯 Confidence Score & Rescue",
            "track": "🏅 My Progress",
            "how": "⚙️ How it works",
        },
        "goal": "What are you saving for?",
    },
    "اردو": {
        "tagline": "مقصد کا منصوبہ بنائیں۔ تاریخ کی حفاظت کریں۔",
        "pages": {
            "home": "🏠 ہوم",
            "plan": "📋 میرا پلان",
            "price": "📈 لائیو گول پرائس",
            "shield": "🛡️ ڈیڈ لائن شیلڈ",
            "kameti": "🤝 کمیٹی برج",
            "rhythm": "🌾 آمدنی کی تال",
            "family": "👨‍👩‍👧 فیملی گول پول",
            "score": "🎯 اعتماد اسکور اور ریسکیو",
            "track": "🏅 میری پیش رفت",
            "how": "⚙️ یہ کیسے کام کرتا ہے",
        },
        "goal": "آپ کس مقصد کے لیے بچت کر رہے ہیں؟",
    },
}

# ----------------------------------------------------------------------------
# Goals and defaults (from the assignment)
# ----------------------------------------------------------------------------
GOALS = {
    "Wedding 💍": dict(price=1_500_000, months=36, infl=12.0, fixed="Fixed"),
    "Hajj 🕋": dict(price=1_250_000, months=24, infl=7.0, fixed="Fixed"),
    "Education 🎓": dict(price=2_000_000, months=60, infl=11.0, fixed="Fixed"),
    "House down payment 🏠": dict(price=4_000_000, months=60, infl=10.0, fixed="Flexible"),
    "Custom ✨": dict(price=1_000_000, months=36, infl=10.0, fixed="Flexible"),
}


def apply_goal():
    g = GOALS[st.session_state.goal]
    st.session_state.price = g["price"]
    st.session_state.months = g["months"]
    st.session_state.infl = g["infl"]
    st.session_state.fixed = g["fixed"]


if "goal" not in st.session_state:
    st.session_state.goal = "Wedding 💍"
    apply_goal()
    st.session_state.ret = 11.0
    st.session_state.start = 0
    st.session_state.aim = 80
    st.session_state.shariah = False

# Glide path from Table 4 of the report: (growth %, income %, safe %)
GLIDE = [(70, 20, 10), (50, 30, 20), (30, 35, 35), (15, 30, 55), (5, 15, 80), (0, 0, 100)]
GLIDE_LABELS = [
    "More than 5 years",
    "3 to 5 years",
    "2 to 3 years",
    "1 to 2 years",
    "Last 12 months",
    "Last 3 months",
]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# ----------------------------------------------------------------------------
# Maths helpers
# ----------------------------------------------------------------------------
def rs(x):
    return f"Rs{x:,.0f}"


def future_cost(price, infl, months):
    return price * (1 + infl / 100) ** (months / 12)


def annuity_factor(rate, months):
    r = rate / 100 / 12
    return months if r == 0 else ((1 + r) ** months - 1) / r


def monthly_needed(target, rate, months, start=0.0, inflows=None):
    """Monthly saving so that savings + start money + payouts reach the target."""
    r = rate / 100 / 12
    fv = start * (1 + r) ** months
    for m, amt in (inflows or {}).items():
        fv += amt * (1 + r) ** (months - m)
    return max(target - fv, 0) / annuity_factor(rate, months)


def project(c, rate, months, start=0.0, inflows=None):
    r = rate / 100 / 12
    bal, out = float(start), [float(start)]
    for m in range(1, months + 1):
        bal = bal * (1 + r) + c + (inflows or {}).get(m, 0)
        out.append(bal)
    return out


def bracket_index(rem):
    if rem > 60:
        return 0
    if rem > 36:
        return 1
    if rem > 24:
        return 2
    if rem > 12:
        return 3
    if rem > 3:
        return 4
    return 5


def weights(rem, fixed):
    """Share in growth / income / safe with `rem` months left. Fixed goals de-risk one step earlier."""
    i = bracket_index(rem)
    if fixed:
        i = min(i + 1, 5)
    return np.array(GLIDE[i]) / 100.0


# ----------------------------------------------------------------------------
# Monte Carlo (Confidence Score)  - 1,000 simulated market paths
# ----------------------------------------------------------------------------
N_PATHS = 1000
MU = np.array([0.14, 0.115, 0.105])  # cautious yearly return: growth, income, safe
SD = np.array([0.22, 0.035, 0.01])  # yearly volatility


def draw(H, infl, scenario, crash_month, seed=11):
    rng = np.random.default_rng(seed)
    z = rng.standard_normal((3, N_PATHS, H))
    r = (MU / 12)[:, None, None] + (SD / np.sqrt(12))[:, None, None] * z
    infl_i = np.clip(rng.normal(infl, 3.0, N_PATHS), 0, None)
    if scenario == "crash" and crash_month <= H:
        r[0, :, crash_month - 1] = -0.40  # 2008-style fall of 40% in one month
    elif scenario == "inflation":
        infl_i = infl_i + 10.0  # 2023-style jump
        r[0] -= 0.06 / 12
        r[1] += 0.02 / 12
        r[2] += 0.02 / 12
    return r, infl_i


def parts(N, r, infl_i, start, fixed, price):
    W = np.zeros((3, N))
    for t in range(N):
        W[:, t] = weights(N - t, fixed)
    R = np.einsum("at,ait->it", W, r[:, :, :N])
    gross = 1 + R
    P = np.cumprod(gross[:, ::-1], axis=1)[:, ::-1]
    W0 = start * P[:, 0]
    S = np.concatenate([P[:, 1:], np.ones((r.shape[1], 1))], axis=1)
    cost = price * (1 + infl_i / 100) ** (N / 12)
    return R, S, W0, cost


def analyze(months, start, fixed, price, infl, scenario, crash_pct, contrib, missed, aim):
    crash_month = max(1, int(crash_pct / 100 * months))
    r, infl_i = draw(months + 48, infl, scenario, crash_month)
    R, S, W0, cost = parts(months, r, infl_i, start, fixed, price)
    k = int(min(missed, months - 1))
    A = S[:, k:].sum(axis=1)
    final = W0 + contrib * A
    score = float((final >= cost).mean())

    paths = np.zeros((N_PATHS, months + 1))
    w = np.full(N_PATHS, float(start))
    paths[:, 0] = w
    for t in range(months):
        w = w * (1 + R[:, t]) + (contrib if t >= k else 0.0)
        paths[:, t + 1] = w
    p10, p50, p90 = np.percentile(paths, [10, 50, 90], axis=0)
    cost_path = price * (1 + np.median(infl_i) / 100) ** (np.arange(months + 1) / 12)

    # Rescue 1: save more (from the first month you can pay)
    req = (cost - W0) / np.maximum(A, 1e-9)
    c_star = max(float(np.quantile(req, aim)), 0.0)
    # Rescue 3: lower the target
    f = float(np.quantile(final / cost, 1 - aim))
    # Rescue 2: move the date
    ext = None
    for e in range(0, 49):
        if e == 0:
            sc = score
        else:
            _, Se, W0e, coste = parts(months + e, r, infl_i, start, fixed, price)
            sc = float(((W0e + contrib * Se[:, k:].sum(axis=1)) >= coste).mean())
        if sc >= aim:
            ext = e
            break
    return dict(score=score, p10=p10, p50=p50, p90=p90, cost_path=cost_path,
                c_star=c_star, f=f, ext=ext)


# ----------------------------------------------------------------------------
# Sidebar
# ----------------------------------------------------------------------------
with st.sidebar:
    lang = st.radio("Language / زبان", list(TXT), horizontal=True, key="lang")
    L = TXT[lang]
    st.markdown("### 🧭 Sarmaya Guide")
    page = st.radio(
        "Menu",
        list(L["pages"]),
        format_func=lambda k: L["pages"][k],
        key="page",
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("**Your goal**")
    st.selectbox(L["goal"], list(GOALS), key="goal", on_change=apply_goal)
    st.number_input("Price today (Rs)", min_value=50_000, step=50_000, key="price")
    st.slider("Months to the goal date", 6, 120, key="months")
    st.slider("Goal price rise per year (%)", 0.0, 25.0, step=0.5, key="infl")
    st.radio("Is the date fixed?", ["Fixed", "Flexible"], horizontal=True, key="fixed",
             help="Fixed goals (a booked hall, a Hajj slot) move to safe assets one step earlier.")
    st.number_input("Money already saved (Rs)", min_value=0, step=10_000, key="start")
    st.slider("Average return in the basic plan (% a year)", 5.0, 20.0, step=0.5, key="ret")
    st.slider("Confidence you want (%)", 60, 95, step=5, key="aim")
    st.toggle("Shariah-compliant funds only", key="shariah")
    st.caption("Prototype for learning. Demo numbers, not financial advice. "
               "'Safe Path' is never 'guaranteed'.")

price = int(st.session_state.price)
months = int(st.session_state.months)
infl = float(st.session_state.infl)
fixed = st.session_state.fixed == "Fixed"
start = float(st.session_state.start)
ret = float(st.session_state.ret)
aim = st.session_state.aim / 100
shariah = bool(st.session_state.shariah)
goal_name = st.session_state.goal

today = pd.Timestamp.today().normalize()
goal_date = today + pd.DateOffset(months=months)
target = future_cost(price, infl, months)
basic = monthly_needed(target, ret, months, start)

ASSET_NAMES = (
    ["Growth (Shariah equity funds)", "Income (Islamic income funds, sukuk)", "Safe (Islamic money-market, short sukuk)"]
    if shariah
    else ["Growth (stock funds)", "Income (income funds)", "Safe (T-bills, savings certificates)"]
)


def style(fig, h=380, title=None):
    fig.update_layout(
        height=h, title=title, margin=dict(l=10, r=10, t=50 if title else 10, b=10),
        legend=dict(orientation="h", y=-0.22), plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig


def stat(col, big, small):
    col.markdown(f'<div class="stat"><div class="big">{big}</div><div class="small">{small}</div></div>',
                 unsafe_allow_html=True)


def safer_monthly():
    a = analyze(months, start, fixed, price, infl, "normal", 80, basic, 0, aim)
    return a["c_star"]


# ----------------------------------------------------------------------------
# Pages
# ----------------------------------------------------------------------------
def page_home():
    st.markdown(
        '<div class="hero">' + LOGO + "<div><h1>Sarmaya Guide</h1><p>" + L["tagline"] + "</p>"
        "<p style='font-size:.95rem;opacity:.9'>A goal-based robo-advisor for Pakistani families: "
        "weddings, Hajj, education and more.</p></div></div>",
        unsafe_allow_html=True,
    )
    c = st.columns(4)
    stat(c[0], "55%", "of people save at home; 37% in committees (SBP survey, 2021)")
    stat(c[1], "11.4%", "of adults save in a financial account")
    stat(c[2], "9.7%", "inflation in Nov 2026 (it was 5.6% in Dec 2025)")
    stat(c[3], "Rs1.2-1.3m", "Hajj 2027 government package, over Rs300,000 more than 5 years ago")

    st.markdown(f"### Your goal: {goal_name}")
    m = st.columns(4)
    m[0].metric("Price today", rs(price))
    m[1].metric(f"Price on {goal_date.strftime('%b %Y')}", rs(target), f"+{(target / price - 1) * 100:.0f}%")
    m[2].metric("Save every month", rs(basic))
    ana = analyze(months, start, fixed, price, infl, "normal", 80, basic, 0, aim)
    m[3].metric("Confidence (basic plan)", f"{ana['score'] * 100:.0f}%")

    left, right = st.columns([3, 2])
    with left:
        x = list(range(months + 1))
        bal = project(basic, ret, months, start)
        cost_path = [price * (1 + infl / 100) ** (t / 12) for t in x]
        fig = go.Figure()
        fig.add_scatter(x=x, y=bal, name="Your savings", line=dict(color=GREEN, width=3),
                        fill="tozeroy", fillcolor="rgba(11,110,79,.12)")
        fig.add_scatter(x=x, y=cost_path, name="Goal price (rising)", line=dict(color=GOLD, width=3, dash="dash"))
        fig.update_xaxes(title="Months from now")
        fig.update_yaxes(title="Rupees")
        st.plotly_chart(style(fig, 360, "Savings catching up with a rising price"), use_container_width=True)
    with right:
        st.markdown("**Real Money Meter**")
        infl_now = st.slider("Inflation today (%)", 0.0, 20.0, 9.7, 0.1, key="infl_now")
        rows = [("Cash at home", 0.0), ("Sarmaya plan", ret), ("Safe T-bill (12.5%)", 12.5)]
        real = [n - infl_now for _, n in rows]
        fig2 = go.Figure(go.Bar(
            x=[r_[0] for r_ in rows], y=real,
            marker_color=[GREEN if v >= 0 else RED for v in real],
            text=[f"{v:+.1f}%" for v in real], textposition="outside"))
        fig2.update_yaxes(title="Real gain (% a year)")
        st.plotly_chart(style(fig2, 300), use_container_width=True)
        st.caption(f"Your money grew {ret:.0f}%, prices rose {infl_now:.1f}%, so your real gain is "
                   f"{ret - infl_now:+.1f}%. Cash at home loses {infl_now:.1f}%.")
    st.markdown('<div class="note">👈 Open the menu to try each feature: Live Goal Price, Deadline Shield, '
                "Kameti Bridge, Income Rhythm, Family Goal Pool, Confidence Score and Rescue.</div>",
                unsafe_allow_html=True)


def page_plan():
    st.header("📋 My Plan")
    st.caption("Same steps as the worked example in the report (Table 3).")
    safer = safer_monthly()
    m = st.columns(3)
    m[0].metric("Price on goal date", rs(target))
    m[1].metric("Basic monthly saving", rs(basic), help="Works if returns match the average. About 50% confidence.")
    m[2].metric(f"Safer monthly saving ({st.session_state.aim}% confidence)", rs(safer),
                f"+{rs(safer - basic)}" if safer > basic else None, delta_color="off")

    steps = pd.DataFrame({
        "Step": ["Price today", f"Price rises {infl:.0f}% a year for {months / 12:.1f} years",
                 f"Monthly saving needed ({months} months, {ret:.0f}% a year)", "Safer saving for your confidence level"],
        "Result": [rs(price), rs(target), rs(basic), rs(safer)],
    })
    st.dataframe(steps, hide_index=True, use_container_width=True)

    x = list(range(months + 1))
    bal = project(basic, ret, months, start)
    bal_safe = project(safer, ret, months, start)
    fig = go.Figure()
    fig.add_scatter(x=x, y=bal, name="Basic plan", line=dict(color=GREEN, width=3))
    fig.add_scatter(x=x, y=bal_safe, name="Safer plan", line=dict(color=C_SAFE, width=3))
    fig.add_hline(y=target, line=dict(color=GOLD, dash="dash"), annotation_text="Goal price")
    fig.update_xaxes(title="Months from now")
    st.plotly_chart(style(fig, 360, "Growth of your savings"), use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Date flexibility curve**")
        ms = list(range(12, 121, 6))
        need = [monthly_needed(future_cost(price, infl, mm), ret, mm, start) for mm in ms]
        fig = go.Figure(go.Scatter(x=ms, y=need, mode="lines+markers", line=dict(color=GREEN)))
        fig.add_scatter(x=[months], y=[basic], mode="markers", marker=dict(size=14, color=GOLD), name="You are here")
        fig.update_xaxes(title="Months to the goal")
        fig.update_yaxes(title="Monthly saving (Rs)")
        st.plotly_chart(style(fig, 320), use_container_width=True)
        st.caption("A later date means a smaller monthly amount, even though the price keeps rising.")
    with c2:
        st.markdown("**Fee transparency**")
        avg_bal = float(np.mean(bal))
        fee_y = avg_bal * (0.005 + 0.003)
        st.write(f"Average balance: **{rs(avg_bal)}**")
        st.write(f"Advisory fee 0.50%: **{rs(avg_bal * 0.005)}** a year")
        st.write(f"Fund-partner share 0.30% (shown openly): **{rs(avg_bal * 0.003)}** a year")
        st.write(f"Total fees: **{rs(fee_y)}** a year, about **{rs(fee_y * months / 12)}** over the plan")
        st.markdown('<span class="chip prem">Premium Rs199/month</span> adds Family Pool and advanced stress tests',
                    unsafe_allow_html=True)
        st.write(f"🛟 **Shock Buffer:** 10% of your savings stays in cash-like assets for emergencies, "
                 f"about **{rs(project(basic, ret, months, start)[min(12, months)] * 0.10)}** after 12 months.")

    sched = pd.DataFrame({"Month": x, "Date": [(today + pd.DateOffset(months=t)).strftime("%b %Y") for t in x],
                          "Basic plan balance (Rs)": [round(v) for v in bal],
                          "Safer plan balance (Rs)": [round(v) for v in bal_safe]})
    st.download_button("⬇️ Download my plan (CSV)", sched.to_csv(index=False), "sarmaya_guide_plan.csv", "text/csv")


def page_price():
    st.header("📈 Live Goal Price")
    st.write("When a real price moves, the plan reprices itself and shows the extra monthly amount.")
    scenario = st.selectbox("What just happened?", [
        "Government announced a new Hajj package", "Gold rate jumped", "School fee increased", "Hall booking price rose"])
    new_price = st.number_input("New price today (Rs)", min_value=50_000, step=10_000,
                                value=int(price * 1.10), key=f"np_{price}")
    new_target = future_cost(new_price, infl, months)
    new_monthly = monthly_needed(new_target, ret, months, start)
    m = st.columns(3)
    m[0].metric("New price on goal date", rs(new_target), f"{rs(new_target - target)}")
    m[1].metric("New monthly saving", rs(new_monthly), f"{rs(new_monthly - basic)}", delta_color="inverse")
    m[2].metric("Price change", f"{(new_price / price - 1) * 100:+.1f}%")
    st.markdown(f'<div class="note">🔔 <b>Price alert:</b> {scenario}. Your plan now needs '
                f'<b>{rs(new_monthly - basic)} more</b> every month to stay on track.</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        fig = go.Figure(go.Bar(x=["Before", "After"], y=[basic, new_monthly], marker_color=[GREEN, GOLD],
                               text=[rs(basic), rs(new_monthly)], textposition="outside"))
        st.plotly_chart(style(fig, 330, "Monthly saving needed"), use_container_width=True)
    with c2:
        rises = np.arange(0, 31, 2)
        y = [monthly_needed(future_cost(price * (1 + p / 100), infl, months), ret, months, start) for p in rises]
        fig = go.Figure(go.Scatter(x=rises, y=y, mode="lines+markers", line=dict(color=C_INCOME)))
        fig.update_xaxes(title="Price rise (%)")
        fig.update_yaxes(title="Monthly saving (Rs)")
        st.plotly_chart(style(fig, 330, "What if the price rises more?"), use_container_width=True)

    st.markdown("**Price signals the app would follow (demo values from the report)**")
    feed = pd.DataFrame({
        "Signal": ["Hajj 2027 government package", "Inflation (Nov 2026)", "6-month T-bill (25 Nov 2026)",
                   "12-month T-bill (25 Nov 2026)"],
        "Value": ["Rs1.2 to 1.3 million", "9.7%", "about 12.3%", "about 12.5%"],
        "Why it matters": ["Hajj goals reprice", "Real Money Meter", "Safe Path return", "Safe Path return"],
    })
    st.dataframe(feed, hide_index=True, use_container_width=True)


def page_shield():
    st.header("🛡️ Deadline Shield")
    st.write("Money moves from growth to safety as the date comes closer. **Fixed** goals move one step earlier.")
    t = np.arange(0, months + 1)
    wts = np.array([weights(max(months - tt, 1), fixed) for tt in t]) * 100
    fig = go.Figure()
    for i, (name, col) in enumerate(zip(ASSET_NAMES, [C_GROWTH, C_INCOME, C_SAFE])):
        fig.add_scatter(x=t, y=wts[:, i], name=name, stackgroup="one", line=dict(width=0.5, color=col))
    fig.update_xaxes(title="Months from now (goal date on the right)")
    fig.update_yaxes(title="Share of your money (%)", range=[0, 100])
    st.plotly_chart(style(fig, 380, f"Glide path for a {'Fixed' if fixed else 'Flexible'} goal"), use_container_width=True)

    c1, c2 = st.columns([2, 3])
    with c1:
        now_w = weights(months, fixed) * 100
        fig = go.Figure(go.Pie(labels=ASSET_NAMES, values=now_w, hole=0.55,
                               marker=dict(colors=[C_GROWTH, C_INCOME, C_SAFE])))
        st.plotly_chart(style(fig, 300, "Where your money goes today"), use_container_width=True)
    with c2:
        tbl = pd.DataFrame(GLIDE, columns=["Growth %", "Income %", "Safe %"])
        tbl.insert(0, "Time to goal", GLIDE_LABELS)
        st.markdown("**The glide path table (from the report)**")
        st.dataframe(tbl, hide_index=True, use_container_width=True)
        st.caption("Fixed goals use the next safer row.")

    st.subheader("Goals with more than one payment")
    multi = st.checkbox("My goal is paid in two instalments (like Hajj)", value=goal_name.startswith("Hajj"))
    if multi:
        share = st.slider("Share of the cost in the first instalment (%)", 10, 90, 50, 5)
        due1 = st.slider("First instalment due in month", 1, max(months - 1, 2), max(months // 2, 1))
        buckets = [("Instalment 1", share / 100, due1), ("Instalment 2", 1 - share / 100, months)]
        rows, fig = [], go.Figure()
        for name, sh, due in buckets:
            amt = sh * future_cost(price, infl, due)
            full_safe = max(due - (12 if fixed else 3), 0)
            start_safe = max(due - (24 if fixed else 12), 0)
            rows.append({"Safe bucket": name, "Amount needed": rs(amt), "Due in month": due,
                         "Fully safe from month": full_safe})
            fig.add_bar(y=[name], x=[start_safe], orientation="h", marker_color=C_GROWTH, name="Growing",
                        showlegend=name == "Instalment 1")
            fig.add_bar(y=[name], x=[full_safe - start_safe], orientation="h", marker_color=C_INCOME,
                        name="Moving to safe", showlegend=name == "Instalment 1")
            fig.add_bar(y=[name], x=[due - full_safe], orientation="h", marker_color=C_SAFE, name="100% safe",
                        showlegend=name == "Instalment 1")
        fig.update_layout(barmode="stack")
        fig.update_xaxes(title="Months from now")
        st.plotly_chart(style(fig, 260), use_container_width=True)
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        st.caption("Each payment gets its own safe bucket, so a crash near the first payment cannot hurt the second.")


def page_kameti():
    st.header("🤝 Kameti Bridge")
    st.write("Add your committees. A payout counts as money coming in, so your monthly amount falls.")
    default = pd.DataFrame({"Committee": ["Family kameti"], "Monthly instalment (Rs)": [15000],
                            "Members": [20], "Payout month": [12]})
    df = st.data_editor(default, num_rows="dynamic", use_container_width=True, key="kameti_df")
    inflows, rows = {}, []
    for _, row in df.iterrows():
        try:
            inst, mem, pm = float(row["Monthly instalment (Rs)"]), float(row["Members"]), int(row["Payout month"])
        except (TypeError, ValueError):
            continue
        if pd.isna(inst) or pd.isna(mem):
            continue
        pay = inst * mem
        rows.append((str(row["Committee"]), inst, pay, pm))
        if 1 <= pm <= months:
            inflows[pm] = inflows.get(pm, 0) + pay
    with_k = monthly_needed(target, ret, months, start, inflows)
    m = st.columns(3)
    m[0].metric("Monthly saving without kameti", rs(basic))
    m[1].metric("With your kameti payouts", rs(with_k))
    m[2].metric("You save every month", rs(basic - with_k), delta_color="off")

    x = list(range(months + 1))
    fig = go.Figure()
    fig.add_scatter(x=x, y=project(basic, ret, months, start), name="Without kameti", line=dict(color=C_SAFE, width=3))
    fig.add_scatter(x=x, y=project(with_k, ret, months, start, inflows), name="With kameti payout",
                    line=dict(color=GREEN, width=3))
    for pm, amt in inflows.items():
        fig.add_vline(x=pm, line=dict(color=GOLD, dash="dot"), annotation_text=f"Payout {rs(amt)}")
    fig.update_xaxes(title="Months from now")
    st.plotly_chart(style(fig, 360, "Your balance with a payout"), use_container_width=True)

    if inflows:
        pm = min(inflows)
        w = weights(max(months - pm, 1), fixed) * 100
        c1, c2 = st.columns([2, 3])
        with c1:
            fig = go.Figure(go.Pie(labels=ASSET_NAMES, values=w, hole=0.55,
                                   marker=dict(colors=[C_GROWTH, C_INCOME, C_SAFE])))
            st.plotly_chart(style(fig, 280, f"Where the month-{pm} payout would go"), use_container_width=True)
        with c2:
            st.markdown("**Suggested use of your payout**")
            st.write(f"When {rs(inflows[pm])} arrives in month {pm}, there are {months - pm} months left. "
                     f"The plan suggests {w[0]:.0f}% growth, {w[1]:.0f}% income and {w[2]:.0f}% safe.")
            paid = sum(r_[1] * months for r_ in rows if r_[3] <= months)
            st.caption("You keep paying your committee instalments as usual. Kameti Bridge only counts the payout.")
    st.markdown('<span class="chip prem">Phase 2</span> **Kameti Record:** a verified history of finished committees '
                "that can help build a credit record (legal advice first).", unsafe_allow_html=True)


def page_rhythm():
    st.header("🌾 Income Rhythm")
    st.write("For uneven earners: a small base amount, plus saving a share of each 'boost day'.")
    default = pd.DataFrame({
        "Boost day": ["Eid-ul-Fitr bonus", "Eid-ul-Adha sale", "Harvest sale", "Remittance day"],
        "Month": ["Mar", "Jun", "Oct", "Dec"],
        "Expected income (Rs)": [80000, 100000, 150000, 60000],
        "Share to save (%)": [25, 25, 20, 30],
    })
    df = st.data_editor(
        default, num_rows="dynamic", use_container_width=True, key="rhythm_df",
        column_config={"Month": st.column_config.SelectboxColumn("Month", options=MONTHS, required=True)},
    )
    boosts = np.zeros(12)
    for _, row in df.iterrows():
        try:
            boosts[MONTHS.index(row["Month"])] += float(row["Expected income (Rs)"]) * float(row["Share to save (%)"]) / 100
        except (ValueError, TypeError):
            continue
    need_year = basic * 12
    auto_base = max((need_year - boosts.sum()) / 12, 0)
    mode = st.radio("Base amount", ["Set it for me", "I will choose"], horizontal=True)
    base = auto_base if mode == "Set it for me" else st.slider(
        "Base saving every month (Rs)", 0, int(max(basic * 1.5, 10_000)), int(auto_base), 500)
    year_total = base * 12 + boosts.sum()
    m = st.columns(4)
    m[0].metric("Needed per year", rs(need_year))
    m[1].metric("Base every month", rs(base))
    m[2].metric("From boost days", rs(boosts.sum()))
    gap = year_total - need_year
    m[3].metric("Surplus / gap", rs(gap), "on track" if gap >= -1 else "short", delta_color="normal" if gap >= -1 else "inverse")

    fig = go.Figure()
    fig.add_bar(x=MONTHS, y=[base] * 12, name="Base amount", marker_color=C_INCOME)
    fig.add_bar(x=MONTHS, y=boosts, name="Boost day saving", marker_color=GOLD)
    fig.add_hline(y=basic, line=dict(color=RED, dash="dash"), annotation_text="Plain monthly amount")
    fig.update_layout(barmode="stack")
    st.plotly_chart(style(fig, 360, "Your saving year"), use_container_width=True)
    st.markdown("**Reminders the app would send**")
    for _, row in df.iterrows():
        try:
            st.write(f"🔔 On **{row['Boost day']}** ({row['Month']}): save **{rs(float(row['Expected income (Rs)']) * float(row['Share to save (%)']) / 100)}**")
        except (ValueError, TypeError):
            continue


def page_family():
    st.header("👨‍👩‍👧 Family Goal Pool")
    st.markdown('<span class="chip prem">Premium</span> Relatives at home and abroad add money to one goal.',
                unsafe_allow_html=True)
    default = pd.DataFrame({
        "Name": ["Imran", "Hira", "Father", "Uncle"],
        "Where": ["Dubai", "Lahore", "Faisalabad", "Riyadh"],
        "Monthly pledge (Rs)": [20000, 15000, 10000, 5000],
        "Paid so far (Rs)": [120000, 45000, 30000, 0],
    })
    df = st.data_editor(default, num_rows="dynamic", use_container_width=True, key="family_df")
    df = df.dropna(subset=["Name"]).fillna(0)
    pledge = float(df["Monthly pledge (Rs)"].sum())
    paid = float(df["Paid so far (Rs)"].sum())
    m = st.columns(4)
    m[0].metric("Goal price (future)", rs(target))
    m[1].metric("Paid so far", rs(paid), f"{paid / target * 100:.1f}% of goal", delta_color="off")
    m[2].metric("Monthly pledges", rs(pledge))
    m[3].metric("Covers the plan", f"{min(pledge / basic * 100, 999):.0f}%" if basic else "n/a")
    st.progress(min(paid / target, 1.0), text=f"{paid / target * 100:.1f}% of the goal collected")

    c1, c2 = st.columns(2)
    with c1:
        vals = df["Paid so far (Rs)"] if paid > 0 else df["Monthly pledge (Rs)"]
        fig = go.Figure(go.Pie(labels=df["Name"], values=vals, hole=0.5))
        st.plotly_chart(style(fig, 320, "Each person's share"), use_container_width=True)
    with c2:
        fig = go.Figure()
        fig.add_bar(x=df["Name"], y=df["Paid so far (Rs)"], name="Paid so far", marker_color=GREEN)
        fig.add_bar(x=df["Name"], y=df["Monthly pledge (Rs)"] * 12, name="Pledged for 1 year", marker_color=GOLD)
        st.plotly_chart(style(fig, 320, "Who has paid what"), use_container_width=True)
    if pledge < basic:
        n = max(len(df), 1)
        st.warning(f"Pledges are {rs(basic - pledge)} a month short of the plan. "
                   f"If all {n} people add {rs((basic - pledge) / n)} each, the goal is covered.")
    else:
        st.success("Monthly pledges cover the plan. 🎉")


def page_score():
    st.header("🎯 Confidence Score & Rescue")
    st.write("The plan is tested on **1,000 simulated market paths**. You get a plain probability, and a ready fix.")
    c1, c2, c3 = st.columns(3)
    scen_label = c1.radio("Market story", ["Normal", "2008-style crash", "2023-style inflation jump"])
    scen = {"Normal": "normal", "2008-style crash": "crash", "2023-style inflation jump": "inflation"}[scen_label]
    crash_pct = c1.slider("Crash hits at (% of the way)", 10, 95, 80) if scen == "crash" else 80
    safer = safer_monthly()
    mode = c2.radio("Monthly saving to test", ["Basic plan", "Safer plan", "Custom"], index=1)
    contrib = {"Basic plan": basic, "Safer plan": safer}.get(mode)
    if contrib is None:
        contrib = c2.number_input("Custom amount (Rs)", min_value=0, step=1000, value=int(basic))
    c2.caption(f"Testing {rs(contrib)} a month")
    missed = c3.slider("Months missed at the start", 0, max(min(12, months - 1), 0), 0)

    a = analyze(months, start, fixed, price, infl, scen, crash_pct, contrib, missed, aim)
    score = a["score"] * 100

    g, f = st.columns([2, 3])
    with g:
        fig = go.Figure(go.Indicator(
            mode="gauge+number", value=score, number={"suffix": "%"},
            gauge=dict(axis=dict(range=[0, 100]), bar=dict(color=GREEN),
                       steps=[dict(range=[0, 50], color="#f6d5d9"), dict(range=[50, aim * 100], color="#fdf0c9"),
                              dict(range=[aim * 100, 100], color="#d4eee2")],
                       threshold=dict(line=dict(color="black", width=3), value=aim * 100))))
        st.plotly_chart(style(fig, 280, "Confidence Score"), use_container_width=True)
        st.markdown(f"### {score:.0f}% likely to reach {rs(price)} (today's price)")
    with f:
        x = list(range(months + 1))
        fig = go.Figure()
        fig.add_scatter(x=x, y=a["p90"], line=dict(width=0), showlegend=False)
        fig.add_scatter(x=x, y=a["p10"], fill="tonexty", fillcolor="rgba(11,110,79,.18)", line=dict(width=0),
                        name="Middle 80% of outcomes")
        fig.add_scatter(x=x, y=a["p50"], name="Typical path", line=dict(color=GREEN, width=3))
        fig.add_scatter(x=x, y=a["cost_path"], name="Goal price", line=dict(color=GOLD, width=3, dash="dash"))
        fig.update_xaxes(title="Months from now")
        st.plotly_chart(style(fig, 330, "1,000 market paths"), use_container_width=True)

    st.subheader("🛟 Rescue plan")
    if score / 100 >= aim and not st.checkbox("Show rescue options anyway"):
        st.success(f"You are above your {st.session_state.aim}% target. Try 'Months missed' or a crash to see Rescue work.")
        return
    r1, r2, r3 = st.columns(3)
    more = a["c_star"] - contrib
    r1.markdown('<div class="card"><h4>1. Save more</h4>' +
                f"Save <b>{rs(a['c_star'])}</b> a month<br>({rs(max(more, 0))} more than now) to reach "
                f"{st.session_state.aim}%.</div>", unsafe_allow_html=True)
    if a["ext"] is None:
        r2.markdown('<div class="card"><h4>2. Move the date</h4>Even 4 more years is not enough at this saving level.</div>',
                    unsafe_allow_html=True)
    else:
        new_date = (today + pd.DateOffset(months=months + a["ext"])).strftime("%b %Y")
        r2.markdown('<div class="card"><h4>2. Move the date</h4>' +
                    (f"Move the goal by <b>{a['ext']} months</b> to <b>{new_date}</b> and keep saving {rs(contrib)}."
                     if a["ext"] else "No delay needed.") + "</div>", unsafe_allow_html=True)
    new_t = price * min(a["f"], 1.0)
    r3.markdown('<div class="card"><h4>3. Lower the target</h4>' +
                f"Aim for <b>{rs(new_t)}</b> in today's prices (now {rs(price)}) and keep saving {rs(contrib)}.</div>",
                unsafe_allow_html=True)


def page_track():
    st.header("🏅 My Progress")
    done = st.slider("Months saved so far", 0, months, min(6, months))
    expected = project(basic, ret, months, start)[done]
    saved = st.number_input("Total saved so far (Rs)", min_value=0, step=5000, value=int(expected), key=f"saved_{done}_{int(basic)}")
    streak = st.slider("Months paid on time in a row", 0, max(done, 1), min(done, 6))
    gap = expected - saved
    m = st.columns(3)
    m[0].metric("Expected by now", rs(expected))
    m[1].metric("Your savings", rs(saved), f"{rs(saved - expected)}", delta_color="normal")
    m[2].metric("Progress to goal", f"{saved / target * 100:.1f}%")

    fig = go.Figure(go.Indicator(mode="gauge+number", value=min(saved / target * 100, 100), number={"suffix": "%"},
                                 gauge=dict(axis=dict(range=[0, 100]), bar=dict(color=GREEN))))
    st.plotly_chart(style(fig, 260, "Goal progress"), use_container_width=True)
    if gap > 1:
        extra = gap / 3
        st.warning(f"You are {rs(gap)} behind. Rescue idea: add {rs(extra)} a month for the next 3 months.")
    else:
        st.success(f"You are {rs(-gap)} ahead of plan. Well done! 🎉")

    badges = [("🌱 First step", saved > 0), ("💯 Rs100k club", saved >= 100_000),
              ("🔥 3-month streak", streak >= 3), ("🏔️ 6-month streak", streak >= 6),
              ("🎯 Halfway there", saved >= target / 2), ("🏆 Goal hero", saved >= target)]
    st.markdown("**Badges**")
    st.markdown("".join(f'<span class="chip {"on" if ok else "off"}">{n}</span>' for n, ok in badges),
                unsafe_allow_html=True)


def page_how():
    st.header("⚙️ How it works")
    st.markdown('<div class="note">🔒 <b>The platform never holds your money.</b> Money moves between your bank, '
                "partner funds and the custodian.</div>", unsafe_allow_html=True)
    steps = [
        ("1. Sign up", "Mobile number, CNIC and selfie. NADRA check and AML screening."),
        ("2. Profile", "Six questions. Choose Shariah-compliant or conventional."),
        ("3. Set goal", "Goal, date, cost. Fixed or flexible. Add committee or family money."),
        ("4. Review plan", "See future cost, monthly amount and Confidence Score."),
        ("5. Add funds", "Monthly payment by bank or wallet through Raast."),
        ("6. Invest", "A licensed asset manager invests. CDC or a custodian keeps the records."),
        ("7. Monitor", "Statements, alerts and plan updates within set limits."),
        ("8. Withdraw", "Money goes to your own verified bank account or Hajj payment channel."),
    ]
    for row in (steps[:4], steps[4:]):
        cols = st.columns(4)
        for col, (t, d) in zip(cols, row):
            col.markdown(f'<div class="card"><h4>{t}</h4>{d}</div>', unsafe_allow_html=True)
        st.write("")

    st.subheader("Plans and fees")
    c1, c2, c3 = st.columns(3)
    c1.markdown('<div class="card"><h4>Free</h4>Goal plan, Live Goal Price, Deadline Shield, Kameti Bridge, '
                "Income Rhythm, Real Money Meter. Start from Rs1,000.</div>", unsafe_allow_html=True)
    c2.markdown('<div class="card"><h4>Premium: Rs199 / month</h4>Family Goal Pool and advanced stress tests.</div>',
                unsafe_allow_html=True)
    c3.markdown('<div class="card"><h4>Fees</h4>0.50% a year advisory fee. 0.30% fund-partner share, shown openly. '
                "No data selling. Within SECP limits.</div>", unsafe_allow_html=True)

    st.subheader("Technology behind it")
    st.markdown("".join(f'<span class="chip on">{t}</span>' for t in [
        "Android-first, Urdu and English", "Raast payments", "NADRA e-KYC", "Live data feeds",
        "Python robo-engine", "Monte Carlo", "Cloud security"]), unsafe_allow_html=True)
    st.caption("Regulation: SECP licenses advisers and funds; SBP oversees payments. "
               "The business starts under a licensed partner and applies for its own licence in Phase 2.")


PAGES = dict(home=page_home, plan=page_plan, price=page_price, shield=page_shield, kameti=page_kameti,
             rhythm=page_rhythm, family=page_family, score=page_score, track=page_track, how=page_how)
PAGES[page]()
