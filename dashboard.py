import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import glob, os, base64, re

st.set_page_config(page_title="광고 성과 대시보드", layout="wide", initial_sidebar_state="expanded")

# ── 브랜드 설정 ───────────────────────────────────────────────
BRAND_COLOR = {"구글": "#4285F4", "메타": "#0866FF", "네이버": "#03C75A"}
BRAND_COLOR_DIM = {"구글": "rgba(66,133,244,0.3)", "메타": "rgba(8,102,255,0.3)", "네이버": "rgba(3,199,90,0.3)"}
TYPE_COLOR  = {"VID": "#6366f1", "IMG": "#f59e0b", "CRS": "#ec4899", "TXT": "#14b8a6"}

def svg_b64(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()

LOGO = {
    "구글": svg_b64('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/><path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/><path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l3.66-2.84z"/><path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/></svg>'),
    "메타": svg_b64('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#0866FF" d="M24 12.073C24 5.405 18.627 0 12 0S0 5.405 0 12.073C0 18.1 4.388 23.094 10.125 24v-8.437H7.078v-3.49h3.047V9.41c0-3.025 1.791-4.697 4.533-4.697 1.313 0 2.686.236 2.686.236v2.971h-1.513c-1.491 0-1.956.93-1.956 1.887v2.267h3.328l-.532 3.49h-2.796V24C19.612 23.094 24 18.1 24 12.073z"/></svg>'),
    "네이버": svg_b64('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect width="24" height="24" rx="5" fill="#03C75A"/><path fill="white" d="M14.1 12.8L9.8 6H6v12h3.9v-6.8L14.2 18H18V6h-3.9z"/></svg>'),
}

# ── CSS ───────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Geist:wght@300;400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Geist', 'Apple SD Gothic Neo', sans-serif; }
.stApp { background: #0d1117; }
section[data-testid="stSidebar"] { background: #161b22 !important; border-right: 1px solid #21262d; }
.block-container { padding: 1.5rem 2.5rem 4rem; }
section[data-testid="stSidebar"] * { color: #e6edf3 !important; }
h1,h2,h3 { color: #e6edf3 !important; font-weight: 600; letter-spacing: -0.02em; }

.kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: .85rem; margin-bottom: 1.5rem; }
.kpi-card { background: #161b22; border: 1px solid #21262d; border-radius: 10px; padding: 1rem 1.25rem; }
.kpi-card:hover { border-color: #3d444d; }
.kpi-label { font-size: .68rem; letter-spacing: .08em; text-transform: uppercase; color: #7d8590; margin-bottom: .3rem; }
.kpi-value { font-size: 1.5rem; font-weight: 700; color: #e6edf3; line-height: 1.1; }
.kpi-delta-up   { font-size: .78rem; color: #3fb950; margin-top: .2rem; }
.kpi-delta-down { font-size: .78rem; color: #f85149; margin-top: .2rem; }
.kpi-delta-none { font-size: .78rem; color: #484f58; margin-top: .2rem; }

.section-title { font-size: .68rem; letter-spacing: .1em; text-transform: uppercase;
  color: #7d8590; margin: 1.5rem 0 .6rem; padding-bottom: .4rem; border-bottom: 1px solid #21262d; }
.legend-row { display:flex; align-items:center; gap:1.25rem; margin-bottom:.75rem; }
.legend-item { display:flex; align-items:center; gap:.4rem; font-size:.8rem; color:#8b949e; }
.legend-item img { width:18px; height:18px; border-radius:3px; }

/* 탭 스타일 */
.stTabs [data-baseweb="tab-list"] { background: transparent; border-bottom: 1px solid #21262d; gap: 0; }
.stTabs [data-baseweb="tab"] { background: transparent; color: #7d8590; border-radius: 0;
  padding: .6rem 1.25rem; font-size: .85rem; border-bottom: 2px solid transparent; }
.stTabs [aria-selected="true"] { color: #e6edf3 !important; border-bottom: 2px solid #4285F4 !important; background: transparent !important; }
.stTabs [data-baseweb="tab-panel"] { padding-top: 1.25rem; }

/* 라디오 토글 */
.stRadio > div { display: flex; gap: .5rem; }
.stRadio label { background: #161b22; border: 1px solid #21262d; border-radius: 6px;
  padding: .35rem .85rem; font-size: .8rem; color: #8b949e; cursor: pointer; }
</style>
""", unsafe_allow_html=True)

# ── 데이터 로드 ────────────────────────────────────────────────
DATA_DIR = os.path.dirname(os.path.abspath(__file__))

@st.cache_data(ttl=300)
def load_data():
    af_files = glob.glob(os.path.join(DATA_DIR, "raw", "appsflyer", "*.parquet"))
    ch_files = glob.glob(os.path.join(DATA_DIR, "raw", "channel",   "*.parquet"))
    if not af_files or not ch_files:
        return None
    af = pd.concat([pd.read_parquet(f) for f in af_files], ignore_index=True)
    ch = pd.concat([pd.read_parquet(f) for f in ch_files], ignore_index=True)
    af.columns, ch.columns = af.columns.str.strip(), ch.columns.str.strip()

    src = {"googleadwords_int":"구글","Facebook Ads":"메타","naver_search":"네이버"}
    af["채널"] = af["미디어소스"].map(src).fillna(af["미디어소스"])

    keys = ["일","채널","캠페인","그룹","소재"]
    af_agg = af.groupby(keys).agg(AF_회원가입=("회원가입","sum"),AF_구매=("구매","sum"),AF_구매매출=("구매매출","sum")).reset_index()
    ch_agg = ch.groupby(keys).agg(노출=("노출","sum"),CH_클릭=("클릭","sum"),비용=("비용","sum"),캠페인목적=("캠페인목적","first"),채널분류=("채널분류","first")).reset_index()

    df = pd.merge(ch_agg, af_agg, on=keys, how="outer")
    df["일"] = pd.to_datetime(df["일"])
    df["ROAS"] = (df["AF_구매매출"] / df["비용"] * 100).round(1)
    df["CPA"]  = (df["비용"] / df["AF_구매"].replace(0, pd.NA)).round(0)
    df["CTR"]  = (df["CH_클릭"] / df["노출"] * 100).round(2)

    # 소재 타입 파싱
    df["소재타입"] = df["소재"].str.extract(r'^(VID|IMG|CRS|TXT)')
    # AB 파싱
    df["AB"] = df["소재"].str.extract(r'_(A|B)_v')

    return df.sort_values("일")

df = load_data()
if df is None:
    st.error("raw/channel, raw/appsflyer 폴더에 parquet 파일이 없습니다.")
    st.stop()

# ── 사이드바 ──────────────────────────────────────────────────
st.sidebar.markdown("### 필터")
min_d, max_d = df["일"].min().date(), df["일"].max().date()
date_range = st.sidebar.date_input("기간", value=(min_d, max_d), min_value=min_d, max_value=max_d)

filtered = df.copy()
if len(date_range) == 2:
    filtered = filtered[(filtered["일"].dt.date >= date_range[0]) & (filtered["일"].dt.date <= date_range[1])]

# 전주 계산
if len(date_range) == 2:
    span = (date_range[1] - date_range[0]).days + 1
    prev_end   = date_range[0] - pd.Timedelta(days=1)
    prev_start = prev_end - pd.Timedelta(days=span-1)
    prev = df[(df["일"].dt.date >= prev_start) & (df["일"].dt.date <= prev_end)]
else:
    prev = pd.DataFrame()

def delta_html(curr, prev_val, fmt=".1f", invert=False):
    if prev_val == 0 or pd.isna(prev_val):
        return '<div class="kpi-delta-none">전주 데이터 없음</div>'
    pct = (curr - prev_val) / abs(prev_val) * 100
    up = pct > 0
    if invert: up = not up
    cls = "kpi-delta-up" if up else "kpi-delta-down"
    arrow = "▲" if pct > 0 else "▼"
    return f'<div class="{cls}">{arrow} {abs(pct):.1f}% vs 전주</div>'

# ── Plotly 베이스 ─────────────────────────────────────────────
PB = dict(paper_bgcolor="#161b22", plot_bgcolor="#161b22",
          font=dict(family="Geist,Apple SD Gothic Neo,sans-serif", color="#8b949e", size=11),
          margin=dict(l=12,r=12,t=30,b=12), showlegend=False)

AXIS = dict(gridcolor="#21262d", zerolinecolor="#21262d")
AXIS_HIDDEN = dict(gridcolor="#21262d", zerolinecolor="#21262d", showticklabels=False)
AXIS2 = dict(overlaying="y", side="right", gridcolor="rgba(0,0,0,0)", zerolinecolor="rgba(0,0,0,0)")

def pb(**kwargs):
    """PB base — xaxis/yaxis는 호출부에서 직접 지정"""
    base = {k: v for k, v in PB.items() if k not in ("xaxis", "yaxis")}
    return {**base, **kwargs}

def ch_colors(col): return [BRAND_COLOR.get(c,"#94a3b8") for c in col]

def logo_legend(channels):
    items = "".join(f'<div class="legend-item"><img src="{LOGO.get(c,"")}" /><span style="color:{BRAND_COLOR.get(c,"#94a3b8")};font-weight:600">{c}</span></div>' for c in channels)
    return f'<div class="legend-row">{items}</div>'

# ══════════════════════════════════════════════════════════════
st.markdown("## 광고 성과 대시보드")
tab1, tab2, tab3 = st.tabs(["Overview", "채널별", "소재 분석"])

# ══ TAB 1 — OVERVIEW ═════════════════════════════════════════
with tab1:
    curr_roas = (filtered["AF_구매매출"].sum() / filtered["비용"].sum() * 100) if filtered["비용"].sum() > 0 else 0
    curr_cpa  = (filtered["비용"].sum() / filtered["AF_구매"].sum()) if filtered["AF_구매"].sum() > 0 else 0
    curr_cost = filtered["비용"].sum()
    curr_pur  = filtered["AF_구매"].sum()

    prev_roas = (prev["AF_구매매출"].sum() / prev["비용"].sum() * 100) if len(prev) and prev["비용"].sum() > 0 else 0
    prev_cpa  = (prev["비용"].sum() / prev["AF_구매"].sum()) if len(prev) and prev["AF_구매"].sum() > 0 else 0
    prev_cost = prev["비용"].sum() if len(prev) else 0
    prev_pur  = prev["AF_구매"].sum() if len(prev) else 0

    st.markdown(f"""
    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-label">ROAS</div>
        <div class="kpi-value">{curr_roas:.1f}%</div>
        {delta_html(curr_roas, prev_roas)}
      </div>
      <div class="kpi-card">
        <div class="kpi-label">CPA</div>
        <div class="kpi-value">₩{curr_cpa:,.0f}</div>
        {delta_html(curr_cpa, prev_cpa, invert=True)}
      </div>
      <div class="kpi-card">
        <div class="kpi-label">비용</div>
        <div class="kpi-value">₩{curr_cost/1e6:.1f}M</div>
        {delta_html(curr_cost, prev_cost)}
      </div>
      <div class="kpi-card">
        <div class="kpi-label">구매</div>
        <div class="kpi-value">{curr_pur:,.0f}</div>
        {delta_html(curr_pur, prev_pur)}
      </div>
    </div>
    """, unsafe_allow_html=True)

    # 채널별 ROAS 추이
    st.markdown('<div class="section-title">채널별 ROAS 추이</div>', unsafe_allow_html=True)
    active_channels = sorted(filtered["채널"].dropna().unique())
    st.markdown(logo_legend(active_channels), unsafe_allow_html=True)

    daily = filtered.groupby(["일","채널"]).agg(비용=("비용","sum"), 매출=("AF_구매매출","sum")).reset_index()
    daily["ROAS"] = (daily["매출"] / daily["비용"] * 100).round(1)

    fig_trend = go.Figure()
    for ch in active_channels:
        d = daily[daily["채널"] == ch].sort_values("일")
        fig_trend.add_trace(go.Scatter(
            x=d["일"], y=d["ROAS"], name=ch, mode="lines+markers",
            line=dict(color=BRAND_COLOR.get(ch,"#94a3b8"), width=2),
            marker=dict(size=6), hovertemplate=f"<b>{ch}</b><br>%{{x}}<br>ROAS: %{{y:.1f}}%<extra></extra>"
        ))
    fig_trend.update_layout(**pb(height=220, title=dict(text="ROAS (%)", font=dict(color="#e6edf3",size=12), x=0),
                            xaxis=dict(**AXIS, tickformat="%m/%d")))
    st.plotly_chart(fig_trend, use_container_width=True)

    # TOP / BOTTOM 소재
    st.markdown('<div class="section-title">소재 성과 — ROAS 기준</div>', unsafe_allow_html=True)
    creative = filtered.groupby(["소재","채널"]).agg(비용=("비용","sum"),구매=("AF_구매","sum"),매출=("AF_구매매출","sum")).reset_index()
    creative["ROAS"] = (creative["매출"] / creative["비용"] * 100).round(1)
    creative = creative[creative["비용"] > 0]

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div style="color:#3fb950;font-size:.75rem;font-weight:600;margin-bottom:.5rem">TOP 5</div>', unsafe_allow_html=True)
        top5 = creative.nlargest(5, "ROAS")[["소재","채널","ROAS","구매"]]
        top5.columns = ["소재","채널","ROAS (%)","구매"]
        st.dataframe(top5, hide_index=True, use_container_width=True)
    with col2:
        st.markdown('<div style="color:#f85149;font-size:.75rem;font-weight:600;margin-bottom:.5rem">BOTTOM 5</div>', unsafe_allow_html=True)
        bot5 = creative.nsmallest(5, "ROAS")[["소재","채널","ROAS","구매"]]
        bot5.columns = ["소재","채널","ROAS (%)","구매"]
        st.dataframe(bot5, hide_index=True, use_container_width=True)

# ══ TAB 2 — 채널별 ═══════════════════════════════════════════
with tab2:
    ch_tabs = st.tabs(["구글", "메타", "네이버"])

    for i, ch_name in enumerate(["구글", "메타", "네이버"]):
        with ch_tabs[i]:
            cd = filtered[filtered["채널"] == ch_name]
            if cd.empty:
                st.info(f"{ch_name} 데이터 없음")
                continue

            cost  = cd["비용"].sum()
            click = cd["CH_클릭"].sum()
            imp   = cd["노출"].sum()
            pur   = cd["AF_구매"].sum()
            roas  = cost and (cd["AF_구매매출"].sum() / cost * 100) or 0
            cpa   = pur and (cost / pur) or 0

            color = BRAND_COLOR.get(ch_name, "#94a3b8")
            st.markdown(f"""
            <div class="kpi-grid">
              <div class="kpi-card"><div class="kpi-label">노출</div><div class="kpi-value" style="font-size:1.2rem">{imp:,.0f}</div></div>
              <div class="kpi-card"><div class="kpi-label">클릭</div><div class="kpi-value" style="font-size:1.2rem">{click:,.0f}</div></div>
              <div class="kpi-card"><div class="kpi-label">비용</div><div class="kpi-value" style="font-size:1.2rem">₩{cost/1e6:.1f}M</div></div>
              <div class="kpi-card"><div class="kpi-label">ROAS</div><div class="kpi-value" style="color:{color}">{roas:.1f}%</div></div>
            </div>
            """, unsafe_allow_html=True)

            c1, c2 = st.columns(2)
            # 캠페인목적별
            with c1:
                st.markdown('<div class="section-title">캠페인목적별</div>', unsafe_allow_html=True)
                grp = cd.groupby("캠페인목적").agg(비용=("비용","sum"),매출=("AF_구매매출","sum")).reset_index()
                grp["ROAS"] = (grp["매출"]/grp["비용"]*100).round(1)
                grp = grp.sort_values("비용", ascending=False)
                fig = go.Figure()
                fig.add_trace(go.Bar(name="비용", x=grp["캠페인목적"], y=grp["비용"],
                    marker_color=BRAND_COLOR_DIM.get(ch_name,"rgba(148,163,184,0.3)"), text=[f"₩{v/1e6:.1f}M" for v in grp["비용"]],
                    textposition="outside", textfont=dict(color="#8b949e",size=10), marker_line_width=0))
                fig.add_trace(go.Scatter(name="ROAS", x=grp["캠페인목적"], y=grp["ROAS"],
                    yaxis="y2", mode="lines+markers",
                    line=dict(color=color, width=2), marker=dict(size=7),
                    hovertemplate="ROAS: %{y:.1f}%<extra></extra>"))
                fig.update_layout(**pb(showlegend=True, height=250,
                    legend=dict(orientation="h", y=1.1, font=dict(color="#8b949e",size=10)),
                    xaxis=AXIS,
                    yaxis=dict(gridcolor="#21262d", zerolinecolor="#21262d", showticklabels=False),
                    yaxis2=dict(**AXIS2, tickfont=dict(color=color,size=10), ticksuffix="%")))
                st.plotly_chart(fig, use_container_width=True)

            # 타겟그룹별
            with c2:
                st.markdown('<div class="section-title">타겟그룹별</div>', unsafe_allow_html=True)
                grp2 = cd.groupby("그룹").agg(비용=("비용","sum"),매출=("AF_구매매출","sum")).reset_index()
                grp2["ROAS"] = (grp2["매출"]/grp2["비용"]*100).round(1)
                grp2 = grp2.sort_values("비용", ascending=False)
                fig2 = go.Figure()
                fig2.add_trace(go.Bar(x=grp2["그룹"], y=grp2["비용"],
                    marker_color=BRAND_COLOR_DIM.get(ch_name,"rgba(148,163,184,0.3)"), text=[f"₩{v/1e6:.1f}M" for v in grp2["비용"]],
                    textposition="outside", textfont=dict(color="#8b949e",size=10), marker_line_width=0))
                fig2.add_trace(go.Scatter(x=grp2["그룹"], y=grp2["ROAS"],
                    yaxis="y2", mode="lines+markers",
                    line=dict(color=color, width=2), marker=dict(size=7)))
                fig2.update_layout(**pb(height=250,
                    xaxis=AXIS,
                    yaxis=dict(gridcolor="#21262d", zerolinecolor="#21262d", showticklabels=False),
                    yaxis2=dict(**AXIS2, tickfont=dict(color=color,size=10), ticksuffix="%")))
                st.plotly_chart(fig2, use_container_width=True)

            # 상세 테이블
            st.markdown('<div class="section-title">캠페인 × 그룹 × 소재</div>', unsafe_allow_html=True)
            tbl = cd.groupby(["캠페인","그룹","소재"]).agg(
                비용=("비용","sum"), 노출=("노출","sum"), 클릭=("CH_클릭","sum"),
                구매=("AF_구매","sum"), 매출=("AF_구매매출","sum")
            ).reset_index()
            tbl["ROAS"] = (tbl["매출"]/tbl["비용"]*100).round(1)
            tbl["CPA"]  = (tbl["비용"]/tbl["구매"].replace(0,pd.NA)).round(0)
            tbl = tbl.sort_values("비용", ascending=False)
            st.dataframe(
                tbl.style
                   .background_gradient(subset=["ROAS"], cmap="Greens")
                   .background_gradient(subset=["CPA"],  cmap="RdYlGn_r")
                   .format({"비용":"₩{:,.0f}","매출":"₩{:,.0f}","ROAS":"{:.1f}%","CPA":"₩{:,.0f}"}),
                hide_index=True, use_container_width=True
            )

# ══ TAB 3 — 소재 분석 ════════════════════════════════════════
with tab3:
    view = st.radio("뷰 선택", ["타입별 요약", "AB 테스트 비교"], horizontal=True, label_visibility="collapsed")

    if view == "타입별 요약":
        # 소재타입 KPI 카드
        st.markdown('<div class="section-title">소재 타입별 성과</div>', unsafe_allow_html=True)
        type_cols = st.columns(4)
        for i, t in enumerate(["VID","IMG","CRS","TXT"]):
            td = filtered[filtered["소재타입"] == t]
            t_roas = (td["AF_구매매출"].sum()/td["비용"].sum()*100) if td["비용"].sum() > 0 else 0
            t_cpa  = (td["비용"].sum()/td["AF_구매"].sum()) if td["AF_구매"].sum() > 0 else 0
            t_pur  = td["AF_구매"].sum()
            color  = TYPE_COLOR.get(t, "#94a3b8")
            type_cols[i].markdown(f"""
            <div class="kpi-card">
              <div class="kpi-label" style="color:{color}">{t}</div>
              <div class="kpi-value" style="font-size:1.3rem;color:{color}">{t_roas:.0f}%</div>
              <div class="kpi-delta-none">CPA ₩{t_cpa:,.0f} · 구매 {t_pur:.0f}건</div>
            </div>
            """, unsafe_allow_html=True)

        # 소재타입 × 채널 히트맵
        st.markdown('<div class="section-title">소재타입 × 채널 ROAS 히트맵</div>', unsafe_allow_html=True)
        hm = filtered.groupby(["소재타입","채널"]).agg(비용=("비용","sum"),매출=("AF_구매매출","sum")).reset_index()
        hm["ROAS"] = (hm["매출"]/hm["비용"]*100).round(1)
        pivot = hm.pivot(index="소재타입", columns="채널", values="ROAS").fillna(0)

        fig_hm = go.Figure(go.Heatmap(
            z=pivot.values, x=list(pivot.columns), y=list(pivot.index),
            colorscale=[[0,"#161b22"],[0.4,"#1a3a2a"],[1,"#3fb950"]],
            text=[[f"{v:.0f}%" for v in row] for row in pivot.values],
            texttemplate="%{text}", textfont=dict(color="#e6edf3", size=13),
            showscale=False, hoverongaps=False,
        ))
        fig_hm.update_layout(**pb(height=220,
                             xaxis=dict(gridcolor="#21262d", zerolinecolor="#21262d", side="top", tickfont=dict(color="#c9d1d9",size=12)),
                             yaxis=dict(gridcolor="#21262d", zerolinecolor="#21262d", tickfont=dict(color="#c9d1d9",size=12))))
        st.plotly_chart(fig_hm, use_container_width=True)

    else:  # AB 테스트 비교
        st.markdown('<div class="section-title">AB 테스트 비교</div>', unsafe_allow_html=True)
        campaigns = sorted(filtered["캠페인"].dropna().unique())
        sel_cmp = st.selectbox("캠페인 선택", campaigns, label_visibility="collapsed")

        cmp_data = filtered[filtered["캠페인"] == sel_cmp]

        # AB 페어 자동 매칭
        ab = cmp_data.groupby(["그룹","소재","AB"]).agg(
            비용=("비용","sum"), 구매=("AF_구매","sum"), 매출=("AF_구매매출","sum"), 클릭=("CH_클릭","sum"), 노출=("노출","sum")
        ).reset_index()
        ab["ROAS"] = (ab["매출"]/ab["비용"]*100).round(1)
        ab["CTR"]  = (ab["클릭"]/ab["노출"]*100).round(2)
        ab["CPA"]  = (ab["비용"]/ab["구매"].replace(0,pd.NA)).round(0)

        # 소재명에서 AB 제거한 베이스로 페어링
        ab["base"] = ab["소재"].str.replace(r'_(A|B)(_v\d+)', r'\2', regex=True)
        pairs = ab[ab["AB"].notna()].copy()

        if pairs.empty:
            st.info("이 캠페인에 AB 테스트 소재가 없습니다.")
        else:
            groups = pairs.groupby(["그룹","base"])
            for (grp, base), gdf in groups:
                if len(gdf) < 2:
                    continue
                a_row = gdf[gdf["AB"]=="A"].iloc[0] if not gdf[gdf["AB"]=="A"].empty else None
                b_row = gdf[gdf["AB"]=="B"].iloc[0] if not gdf[gdf["AB"]=="B"].empty else None
                if a_row is None or b_row is None:
                    continue

                winner = "A" if a_row["ROAS"] >= b_row["ROAS"] else "B"
                st.markdown(f'<div class="section-title">그룹: {grp}</div>', unsafe_allow_html=True)

                mc1, mc2 = st.columns(2)
                for col, row, label in [(mc1, a_row, "A"), (mc2, b_row, "B")]:
                    border = "border:1px solid #3fb950" if label == winner else "border:1px solid #21262d"
                    badge = ' <span style="background:#3fb950;color:#0d1117;font-size:.65rem;padding:.1rem .4rem;border-radius:4px;font-weight:700">WIN</span>' if label == winner else ""
                    col.markdown(f"""
                    <div class="kpi-card" style="{border};border-radius:10px">
                      <div class="kpi-label">안 {label}{badge}</div>
                      <div style="font-size:.75rem;color:#7d8590;margin-bottom:.6rem">{row['소재']}</div>
                      <div style="display:grid;grid-template-columns:1fr 1fr;gap:.4rem">
                        <div><div class="kpi-label">ROAS</div><div style="color:#e6edf3;font-weight:700;font-size:1.1rem">{row['ROAS']:.1f}%</div></div>
                        <div><div class="kpi-label">CPA</div><div style="color:#e6edf3;font-weight:700;font-size:1.1rem">₩{row['CPA']:,.0f}</div></div>
                        <div><div class="kpi-label">구매</div><div style="color:#e6edf3;font-weight:600">{row['구매']:.0f}건</div></div>
                        <div><div class="kpi-label">CTR</div><div style="color:#e6edf3;font-weight:600">{row['CTR']:.2f}%</div></div>
                      </div>
                    </div>
                    """, unsafe_allow_html=True)

# ── 푸터 ──────────────────────────────────────────────────────
n_af = len(glob.glob(os.path.join(DATA_DIR,"raw","appsflyer","*.parquet")))
n_ch = len(glob.glob(os.path.join(DATA_DIR,"raw","channel","*.parquet")))
st.markdown(f'<p style="color:#484f58;font-size:.7rem;margin-top:2rem">appsflyer {n_af}개 · channel {n_ch}개 · 5분 캐시</p>', unsafe_allow_html=True)
