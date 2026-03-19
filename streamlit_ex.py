import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings("ignore")

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Superstore Analytics",
    page_icon="🏪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }

[data-testid="stSidebar"] {
    background: #0f1117;
    border-right: 1px solid #1e2130;
}
[data-testid="stSidebar"] * { color: #c9d1d9 !important; }
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stMultiSelect label { color: #8b949e !important; font-size: 12px; text-transform: uppercase; letter-spacing: 0.06em; }

.kpi-card {
    background: linear-gradient(135deg, #1a1f2e 0%, #141824 100%);
    border: 1px solid #2a3040;
    border-radius: 12px;
    padding: 20px 24px;
    position: relative;
    overflow: hidden;
}
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: var(--accent, #4f9cf9);
}
.kpi-label { font-size: 11px; text-transform: uppercase; letter-spacing: 0.1em; color: #6e7681; font-weight: 500; margin-bottom: 8px; }
.kpi-value { font-size: 28px; font-weight: 600; color: #e6edf3; line-height: 1; margin-bottom: 4px; }
.kpi-delta { font-size: 12px; color: #3fb950; font-weight: 500; }
.kpi-delta.neg { color: #f85149; }

.section-header {
    font-size: 13px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #8b949e;
    padding: 8px 0 4px;
    border-bottom: 1px solid #21262d;
    margin-bottom: 16px;
}

.insight-box {
    background: #161b22;
    border: 1px solid #30363d;
    border-left: 3px solid #4f9cf9;
    border-radius: 8px;
    padding: 12px 16px;
    font-size: 13px;
    color: #8b949e;
    margin-bottom: 12px;
}
.insight-box b { color: #c9d1d9; }

.stApp { background: #0d1117; }
div[data-testid="metric-container"] { background: transparent; }
.stPlotlyChart { border-radius: 10px; overflow: hidden; }
</style>
""", unsafe_allow_html=True)

# ── Plotly dark template ──────────────────────────────────────────────────────
DARK_LAYOUT = dict(
    paper_bgcolor="#161b22",
    plot_bgcolor="#161b22",
    font=dict(family="DM Sans", color="#8b949e", size=12),
    xaxis=dict(gridcolor="#21262d", linecolor="#30363d", tickcolor="#30363d", zerolinecolor="#21262d"),
    yaxis=dict(gridcolor="#21262d", linecolor="#30363d", tickcolor="#30363d", zerolinecolor="#21262d"),
    margin=dict(l=40, r=20, t=40, b=40),
    legend=dict(bgcolor="#161b22", bordercolor="#30363d", borderwidth=1),
    colorway=["#4f9cf9","#3fb950","#f0883e","#bc8cff","#f85149","#58a6ff","#56d364","#e3b341"],
)

PALETTE = ["#4f9cf9","#3fb950","#f0883e","#bc8cff","#f85149","#58a6ff","#56d364","#e3b341"]

# ── Load data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_excel("samplesuperstore.xlsx")
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Ship Date"]  = pd.to_datetime(df["Ship Date"])
    df["Year"]       = df["Order Date"].dt.year
    df["Month"]      = df["Order Date"].dt.to_period("M").astype(str)
    df["Profit Margin"] = df["Profit"] / df["Sales"]
    return df

df = load_data()

# ── Sidebar filters ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏪 Superstore")
    st.markdown("---")

    years = sorted(df["Year"].unique())
    sel_years = st.multiselect("Year", years, default=years)

    regions = sorted(df["Region"].unique())
    sel_regions = st.multiselect("Region", regions, default=regions)

    segments = sorted(df["Segment"].unique())
    sel_segments = st.multiselect("Segment", segments, default=segments)

    categories = sorted(df["Category"].unique())
    sel_cats = st.multiselect("Category", categories, default=categories)

    st.markdown("---")
    st.markdown(
        "<div style='font-size:11px;color:#6e7681;text-align:center'>Sample Superstore · Pandas + Plotly</div>",
        unsafe_allow_html=True,
    )

# ── Filter dataframe ──────────────────────────────────────────────────────────
mask = (
    df["Year"].isin(sel_years) &
    df["Region"].isin(sel_regions) &
    df["Segment"].isin(sel_segments) &
    df["Category"].isin(sel_cats)
)
fdf = df[mask].copy()

if fdf.empty:
    st.error("No data matches the current filters. Please adjust your selections.")
    st.stop()

# ── Derived metrics ───────────────────────────────────────────────────────────
total_sales     = fdf["Sales"].sum()
total_profit    = fdf["Profit"].sum()
total_orders    = fdf["Order ID"].nunique()
total_customers = fdf["Customer Name"].nunique()
avg_discount    = fdf["Discount"].mean()
profit_margin   = total_profit / total_sales * 100

# ── Page title ────────────────────────────────────────────────────────────────
st.markdown("# 📊 Superstore Analytics Dashboard")
st.markdown(
    f"<div style='color:#6e7681;font-size:13px;margin-bottom:24px'>"
    f"Showing <b style='color:#c9d1d9'>{len(fdf):,}</b> rows · "
    f"{len(sel_years)} year(s) · {len(sel_regions)} region(s) · {len(sel_segments)} segment(s)"
    f"</div>",
    unsafe_allow_html=True,
)

# ── KPI row ───────────────────────────────────────────────────────────────────
k1, k2, k3, k4, k5, k6 = st.columns(6)

def kpi(col, label, value, delta="", accent="#4f9cf9", neg=False):
    col.markdown(
        f"""<div class="kpi-card" style="--accent:{accent}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-delta {'neg' if neg else ''}">{delta}</div>
        </div>""",
        unsafe_allow_html=True,
    )

kpi(k1, "Total Sales",   f"${total_sales/1e6:.2f}M",       "Revenue",                    "#4f9cf9")
kpi(k2, "Total Profit",  f"${total_profit/1e3:.1f}K",       f"{profit_margin:.1f}% margin",
    accent="#3fb950", neg=profit_margin < 0)
kpi(k3, "Orders",        f"{total_orders:,}",               f"${total_sales/total_orders:,.0f} avg", "#f0883e")
kpi(k4, "Customers",     f"{total_customers:,}",            f"${total_sales/total_customers:,.0f} LTV", "#bc8cff")
kpi(k5, "Avg Discount",  f"{avg_discount*100:.1f}%",        "Per transaction",            "#58a6ff")
kpi(k6, "Profit Margin", f"{profit_margin:.1f}%",           "Overall",
    accent="#3fb950" if profit_margin >= 0 else "#f85149", neg=profit_margin < 0)

st.markdown("<br>", unsafe_allow_html=True)

# ── TAB LAYOUT ────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Overview", "🗂️ Category & Product", "🌍 Regional", "👥 Segment", "🔍 Deep Dive"
])

# ════════════════════════════════════════════════════════════════════════════
# TAB 1: OVERVIEW
# ════════════════════════════════════════════════════════════════════════════
with tab1:
    c1, c2 = st.columns([3, 2])

    with c1:
        st.markdown('<div class="section-header">Monthly Sales & Profit Trend</div>', unsafe_allow_html=True)
        monthly = fdf.groupby("Month")[["Sales","Profit"]].sum().reset_index().sort_values("Month")
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Bar(x=monthly["Month"], y=monthly["Sales"], name="Sales",
                             marker_color="#4f9cf9", opacity=0.8), secondary_y=False)
        fig.add_trace(go.Scatter(x=monthly["Month"], y=monthly["Profit"], name="Profit",
                                 line=dict(color="#3fb950", width=2), mode="lines+markers",
                                 marker=dict(size=4)), secondary_y=True)
        # ✅ FIX: legend passed separately to avoid duplicate key with DARK_LAYOUT
        fig.update_layout(**DARK_LAYOUT, height=320, title=None,
                          xaxis_tickangle=-45, xaxis_nticks=12)
        fig.update_layout(legend=dict(orientation="h", y=1.1, x=0))
        fig.update_yaxes(title_text="Sales ($)", secondary_y=False, tickprefix="$",
                         gridcolor="#21262d", color="#8b949e")
        fig.update_yaxes(title_text="Profit ($)", secondary_y=True, tickprefix="$",
                         gridcolor="rgba(0,0,0,0)", color="#8b949e")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">Sales Distribution by Category</div>', unsafe_allow_html=True)
        cat_data = fdf.groupby("Category")["Sales"].sum().reset_index()
        fig2 = px.pie(cat_data, values="Sales", names="Category",
                      color_discrete_sequence=PALETTE, hole=0.55)
        fig2.update_layout(**DARK_LAYOUT, height=320, showlegend=True)
        fig2.update_layout(legend=dict(orientation="h", y=-0.1, x=0.1))
        fig2.update_traces(textinfo="percent+label", textfont_color="#c9d1d9",
                           marker=dict(line=dict(color="#0d1117", width=2)))
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="section-header">Discount vs Profit (by Category)</div>', unsafe_allow_html=True)
    fig3 = px.scatter(fdf, x="Discount", y="Profit", color="Category",
                      size="Sales", size_max=25, opacity=0.6,
                      color_discrete_sequence=PALETTE,
                      hover_data=["Product Name","Region"])
    fig3.update_layout(**DARK_LAYOUT, height=360)
    fig3.add_hline(y=0, line_dash="dash", line_color="#f85149", opacity=0.5)
    fig3.add_vline(x=0.2, line_dash="dash", line_color="#f0883e", opacity=0.4)
    st.plotly_chart(fig3, use_container_width=True)

    st.markdown(
        """<div class="insight-box">💡 <b>Key Insight:</b> Discounts above 20% tend to correlate strongly
        with negative profit. The dashed lines mark the 0-profit threshold and 20% discount boundary.</div>""",
        unsafe_allow_html=True,
    )

# ════════════════════════════════════════════════════════════════════════════
# TAB 2: CATEGORY & PRODUCT
# ════════════════════════════════════════════════════════════════════════════
with tab2:
    c1, c2 = st.columns(2)

    with c1:
        st.markdown('<div class="section-header">Sales by Sub-Category</div>', unsafe_allow_html=True)
        sub = fdf.groupby("Sub-Category")["Sales"].sum().sort_values().reset_index()
        fig = px.bar(sub, x="Sales", y="Sub-Category", orientation="h",
                     color="Sales", color_continuous_scale="Blues")
        fig.update_layout(**DARK_LAYOUT, height=420, coloraxis_showscale=False)
        fig.update_traces(marker_line_width=0)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">Profit by Sub-Category</div>', unsafe_allow_html=True)
        sub_p = fdf.groupby("Sub-Category")["Profit"].sum().sort_values().reset_index()
        colors = ["#f85149" if v < 0 else "#3fb950" for v in sub_p["Profit"]]
        fig2 = go.Figure(go.Bar(
            x=sub_p["Profit"], y=sub_p["Sub-Category"], orientation="h",
            marker_color=colors, marker_line_width=0,
        ))
        fig2.update_layout(**DARK_LAYOUT, height=420)
        fig2.add_vline(x=0, line_color="#8b949e", line_width=1)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="section-header">Top 15 Products by Sales</div>', unsafe_allow_html=True)
    top_prod = (fdf.groupby("Product Name")
                .agg(Sales=("Sales","sum"), Profit=("Profit","sum"), Orders=("Order ID","count"))
                .sort_values("Sales", ascending=False).head(15).reset_index())
    top_prod["Margin %"] = (top_prod["Profit"] / top_prod["Sales"] * 100).round(1)
    top_prod["Sales"]    = top_prod["Sales"].apply(lambda x: f"${x:,.0f}")
    top_prod["Profit"]   = top_prod["Profit"].apply(lambda x: f"${x:,.0f}")
    st.dataframe(top_prod, use_container_width=True, hide_index=True)

    st.markdown('<div class="section-header">Sales Treemap — Category > Sub-Category</div>', unsafe_allow_html=True)
    tm_data = fdf.groupby(["Category","Sub-Category"])["Sales"].sum().reset_index()
    fig3 = px.treemap(tm_data, path=["Category","Sub-Category"], values="Sales",
                      color="Sales", color_continuous_scale="Blues")
    fig3.update_layout(**DARK_LAYOUT, height=360)
    st.plotly_chart(fig3, use_container_width=True)

# ════════════════════════════════════════════════════════════════════════════
# TAB 3: REGIONAL
# ════════════════════════════════════════════════════════════════════════════
with tab3:
    c1, c2 = st.columns(2)

    with c1:
        st.markdown('<div class="section-header">Sales by Region</div>', unsafe_allow_html=True)
        reg = fdf.groupby("Region")[["Sales","Profit"]].sum().reset_index()
        fig = go.Figure()
        fig.add_trace(go.Bar(x=reg["Region"], y=reg["Sales"], name="Sales",
                             marker_color="#4f9cf9", marker_line_width=0))
        fig.add_trace(go.Bar(x=reg["Region"], y=reg["Profit"], name="Profit",
                             marker_color="#3fb950", marker_line_width=0))
        fig.update_layout(**DARK_LAYOUT, height=300, barmode="group")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown('<div class="section-header">Profit Margin by Region</div>', unsafe_allow_html=True)
        reg["Margin"] = reg["Profit"] / reg["Sales"] * 100
        fig2 = px.bar(reg, x="Region", y="Margin", color="Margin",
                      color_continuous_scale=["#f85149","#f0883e","#3fb950"],
                      text=reg["Margin"].apply(lambda x: f"{x:.1f}%"))
        fig2.update_layout(**DARK_LAYOUT, height=300, coloraxis_showscale=False)
        fig2.update_traces(textposition="outside", marker_line_width=0)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="section-header">State-Level Sales Map (USA)</div>', unsafe_allow_html=True)
    state_data = fdf.groupby("State/Province")[["Sales","Profit"]].sum().reset_index()
    metric = st.radio("Map metric", ["Sales","Profit"], horizontal=True)
    fig3 = px.choropleth(
        state_data, locations="State/Province", locationmode="USA-states",
        color=metric, scope="usa",
        color_continuous_scale=["#0d1117","#1f3a5f","#4f9cf9"] if metric == "Sales"
                                else ["#f85149","#161b22","#3fb950"],
        labels={metric: metric},
    )
    fig3.update_layout(**DARK_LAYOUT, height=420, geo=dict(bgcolor="#161b22",
                        lakecolor="#0d1117", landcolor="#21262d",
                        subunitcolor="#30363d", countrycolor="#30363d"))
    st.plotly_chart(fig3, use_container_width=True)

    st.markdown('<div class="section-header">Top 10 Cities by Profit</div>', unsafe_allow_html=True)
    city = (fdf.groupby(["City","State/Province"])
            .agg(Sales=("Sales","sum"), Profit=("Profit","sum"), Orders=("Order ID","count"))
            .sort_values("Profit", ascending=False).head(10).reset_index())
    st.dataframe(city, use_container_width=True, hide_index=True)

# ════════════════════════════════════════════════════════════════════════════
# TAB 4: SEGMENT
# ════════════════════════════════════════════════════════════════════════════
with tab4:
    c1, c2, c3 = st.columns(3)

    seg_data = fdf.groupby("Segment")[["Sales","Profit","Quantity"]].sum().reset_index()
    seg_data["Margin"] = seg_data["Profit"] / seg_data["Sales"] * 100

    with c1:
        fig = px.pie(seg_data, values="Sales", names="Segment", hole=0.5,
                     color_discrete_sequence=PALETTE)
        fig.update_layout(**DARK_LAYOUT, height=260, title="Sales Split",
                          title_font_color="#c9d1d9")
        fig.update_traces(textinfo="percent", textfont_color="#c9d1d9",
                          marker=dict(line=dict(color="#0d1117", width=2)))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig2 = px.bar(seg_data, x="Segment", y="Profit", color="Segment",
                      color_discrete_sequence=PALETTE)
        fig2.update_layout(**DARK_LAYOUT, height=260, title="Profit by Segment",
                           title_font_color="#c9d1d9", showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)

    with c3:
        fig3 = px.bar(seg_data, x="Segment", y="Margin", color="Margin",
                      color_continuous_scale=["#f85149","#f0883e","#3fb950"],
                      text=seg_data["Margin"].apply(lambda x: f"{x:.1f}%"))
        fig3.update_layout(**DARK_LAYOUT, height=260, title="Margin % by Segment",
                           title_font_color="#c9d1d9", coloraxis_showscale=False)
        fig3.update_traces(textposition="outside")
        st.plotly_chart(fig3, use_container_width=True)

    st.markdown('<div class="section-header">Profit Heatmap — Segment × Sub-Category</div>', unsafe_allow_html=True)
    pivot = fdf.pivot_table(index="Segment", columns="Sub-Category", values="Profit", aggfunc="sum")
    fig4 = go.Figure(go.Heatmap(
        z=pivot.values, x=pivot.columns.tolist(), y=pivot.index.tolist(),
        colorscale=[[0,"#f85149"],[0.5,"#161b22"],[1,"#3fb950"]],
        text=pivot.values.round(0), texttemplate="%{text:.0f}",
        hovertemplate="Segment: %{y}<br>Sub-Category: %{x}<br>Profit: $%{z:,.0f}<extra></extra>",
    ))
    fig4.update_layout(**DARK_LAYOUT, height=280)
    st.plotly_chart(fig4, use_container_width=True)

    st.markdown('<div class="section-header">Ship Mode Analysis by Segment</div>', unsafe_allow_html=True)
    ship_df = fdf.groupby(["Segment","Ship Mode"])["Sales"].sum().reset_index()
    fig5 = px.bar(ship_df, x="Segment", y="Sales", color="Ship Mode",
                  color_discrete_sequence=PALETTE, barmode="stack")
    fig5.update_layout(**DARK_LAYOUT, height=320)
    st.plotly_chart(fig5, use_container_width=True)

# ════════════════════════════════════════════════════════════════════════════
# TAB 5: DEEP DIVE
# ════════════════════════════════════════════════════════════════════════════
with tab5:
    st.markdown('<div class="section-header">Custom Analysis Builder</div>', unsafe_allow_html=True)

    cc1, cc2, cc3 = st.columns(3)
    with cc1:
        x_axis = st.selectbox("X-Axis", ["Category","Sub-Category","Region","Segment","Ship Mode","Year"])
    with cc2:
        y_axis = st.selectbox("Y-Axis", ["Sales","Profit","Quantity","Discount","Profit Margin"])
    with cc3:
        agg_fn     = st.selectbox("Aggregation", ["Sum","Mean","Count","Max","Min"])
        chart_type = st.selectbox("Chart Type", ["Bar","Line","Box","Violin","Scatter (by order)"])

    agg_map = {"Sum":"sum","Mean":"mean","Count":"count","Max":"max","Min":"min"}

    if chart_type in ["Bar","Line"]:
        grp = fdf.groupby(x_axis)[y_axis].agg(agg_map[agg_fn]).reset_index().sort_values(y_axis)
        if chart_type == "Bar":
            fig = px.bar(grp, x=x_axis, y=y_axis, color=y_axis,
                         color_continuous_scale="Blues", text_auto=".2s")
            fig.update_traces(marker_line_width=0, textposition="outside")
        else:
            fig = px.line(grp, x=x_axis, y=y_axis, markers=True)
    elif chart_type == "Box":
        fig = px.box(fdf, x=x_axis, y=y_axis, color=x_axis,
                     color_discrete_sequence=PALETTE)
    elif chart_type == "Violin":
        fig = px.violin(fdf, x=x_axis, y=y_axis, color=x_axis,
                        color_discrete_sequence=PALETTE, box=True)
    else:
        fig = px.scatter(fdf, x=x_axis, y=y_axis, color="Category",
                         color_discrete_sequence=PALETTE, opacity=0.6)

    fig.update_layout(**DARK_LAYOUT, height=420, coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-header">Correlation Matrix</div>', unsafe_allow_html=True)
    num_cols = ["Sales","Profit","Quantity","Discount","Profit Margin"]
    corr = fdf[num_cols].corr()
    fig_corr = go.Figure(go.Heatmap(
        z=corr.values, x=num_cols, y=num_cols,
        colorscale=[[0,"#f85149"],[0.5,"#161b22"],[1,"#3fb950"]],
        text=corr.round(2).values, texttemplate="%{text}",
        zmin=-1, zmax=1,
    ))
    fig_corr.update_layout(**DARK_LAYOUT, height=360)
    st.plotly_chart(fig_corr, use_container_width=True)

    st.markdown('<div class="section-header">Raw Data Explorer</div>', unsafe_allow_html=True)
    n_rows   = st.slider("Rows to show", 10, 200, 50, 10)
    sort_col = st.selectbox("Sort by", fdf.columns.tolist(), index=fdf.columns.tolist().index("Sales"))
    st.dataframe(
        fdf.sort_values(sort_col, ascending=False).head(n_rows).reset_index(drop=True),
        use_container_width=True,
        height=400,
    )

    csv = fdf.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download filtered data as CSV",
        data=csv, file_name="superstore_filtered.csv", mime="text/csv",
    )