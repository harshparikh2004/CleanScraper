import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import time
import networkx as nx
from pyvis.network import Network
import streamlit.components.v1 as components

from crawler import crawl_url
import database as db 
import report_gen 

# --- 1. CONFIGURATION ---
st.set_page_config(
    page_title="CleanScraper",
    layout="wide",
    initial_sidebar_state="collapsed"
)

if "db_init" not in st.session_state:
    db.init_db()
    st.session_state.db_init = True

# --- 2. VIBRANT POP CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;800;900&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Poppins', sans-serif;
    }

    [data-testid="stAppViewContainer"] {
        background-color: #F4F7FE; 
    }
    
    [data-testid="stHeader"] {
        display: none !important;
    }
    .block-container {
        padding-top: 3rem !important;
        padding-bottom: 4rem !important;
        max-width: 1200px;
    }

    /* --- MASSIVE HERO SECTION --- */
    .mega-title {
        background: linear-gradient(135deg, #4318FF, #FF007A);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 5.5rem;
        font-weight: 900;
        letter-spacing: -2px;
        text-align: center;
        margin-bottom: 0;
        line-height: 1.1;
        padding-bottom: 10px;
        display: block; 
    }
    .mega-sub {
        color: #A3AED0;
        font-size: 1.2rem;
        font-weight: 600;
        text-align: center;
        text-transform: uppercase;
        letter-spacing: 3px;
        margin-bottom: 3rem;
        display: block;
    }
    
    .compact-title {
        background: linear-gradient(135deg, #4318FF, #FF007A);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.2rem;
        font-weight: 900;
        letter-spacing: -1px;
        margin-bottom: 1rem;
        display: inline-block;
    }

    /* Hero Features Box */
    .hero-features {
        display: flex;
        justify-content: center;
        gap: 2rem;
        margin-bottom: 4rem;
        text-align: center;
    }
    .feature-item {
        background: #FFFFFF;
        padding: 20px 30px;
        border-radius: 16px;
        box-shadow: 0px 10px 30px rgba(112, 144, 176, 0.1);
        border-top: 3px solid #00E396;
        width: 250px;
    }
    .feature-item h4 {
        color: #2B3674;
        font-weight: 800;
        margin-bottom: 5px;
        font-size: 1.1rem;
    }
    .feature-item p {
        color: #A3AED0;
        font-size: 0.9rem;
        font-weight: 500;
        margin: 0;
    }

    /* --- DASHBOARD ELEMENTS --- */
    .target-header {
        color: #2B3674;
        font-size: 1.3rem;
        font-weight: 800;
        margin-bottom: 20px;
        border-bottom: 2px solid #E9EDF7;
        padding-bottom: 15px;
    }
    .target-url-text {
        color: #4318FF;
        font-weight: 600;
    }

    /* Data Cards with Floating Shadows */
    .data-card {
        background: #FFFFFF;
        border-radius: 20px;
        padding: 25px;
        box-shadow: 0px 15px 40px rgba(112, 144, 176, 0.12);
        display: flex;
        flex-direction: column;
        border-top: 4px solid #4318FF;
        transition: transform 0.2s ease;
        height: 100%;
        justify-content: center;
    }
    .data-card:hover {
        transform: translateY(-5px);
    }
    .data-val {
        font-size: 3rem;
        font-weight: 800;
        color: #2B3674;
        line-height: 1.1;
    }
    .data-label {
        font-size: 0.85rem;
        color: #A3AED0;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-weight: 600;
        margin-top: 10px;
    }

    /* Input Field Styling */
    [data-testid="stTextInput"] input {
        border-radius: 12px;
        border: 2px solid #E9EDF7;
        padding: 15px 20px;
        font-size: 1.1rem;
        font-weight: 500;
        color: #2B3674;
        box-shadow: 0px 5px 15px rgba(112, 144, 176, 0.05);
    }
    [data-testid="stTextInput"] input:focus {
        border-color: #4318FF;
        box-shadow: 0px 5px 20px rgba(67, 24, 255, 0.15);
    }

    /* Vibrant Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #4318FF, #868CFF);
        border: none;
        color: #FFFFFF;
        padding: 10px 20px;
        font-size: 1.1rem;
        font-weight: 800;
        border-radius: 12px;
        width: 100%;
        height: 100%;
        transition: all 0.3s ease;
        text-transform: uppercase;
        letter-spacing: 1px;
        box-shadow: 0px 8px 20px rgba(67, 24, 255, 0.3);
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #2B3674, #4318FF);
        box-shadow: 0px 10px 25px rgba(67, 24, 255, 0.5);
        color: #FFFFFF;
        transform: translateY(-2px);
    }
    
    /* Modern Pill Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
        background: #FFFFFF;
        padding: 10px;
        border-radius: 15px;
        box-shadow: 0px 5px 20px rgba(112, 144, 176, 0.08);
    }
    .stTabs [data-baseweb="tab"] {
        height: 3rem;
        background-color: transparent;
        color: #A3AED0;
        font-weight: 600;
        border-radius: 10px;
        padding: 0 20px;
    }
    .stTabs [aria-selected="true"] {
        background: #F4F7FE !important;
        color: #4318FF !important;
        border-bottom: none !important;
    }
</style>
""", unsafe_allow_html=True)

# --- 3. HELPER FUNCTIONS ---
def calculate_score(data):
    score = 100
    if data['load_time'] > 1.0: score -= 10
    if data['load_time'] > 2.0: score -= 10
    if data['title'] == "Missing": score -= 15
    if data['meta_desc'] == "Missing": score -= 10
    if data['status_code'] != 200: score -= 30
    
    for is_present in data.get('security', {}).values():
        if not is_present:
            score -= 5
            
    return max(0, score)

def create_donut_chart(score):
    color = "#00E396" if score > 80 else "#FEB019" if score > 50 else "#FF4560"
    fig = go.Figure(go.Pie(
        values=[score, 100-score],
        labels=["Score", "Remaining"],
        hole=0.75,
        sort=False,
        marker=dict(colors=[color, "#E9EDF7"]),
        textinfo='none',
        hoverinfo='none'
    ))
    fig.update_layout(
        showlegend=False,
        paper_bgcolor='#FFFFFF', # Now acts as its own white card
        plot_bgcolor='#FFFFFF',
        margin=dict(t=20, b=20, l=20, r=20),
        height=270,
        annotations=[dict(text=str(score), x=0.5, y=0.5, font_size=60, font_color="#2B3674", font_family="Poppins", font_weight="bold", showarrow=False)]
    )
    return fig

def generate_knowledge_graph(root_url, links):
    G = nx.DiGraph()
    root_label = root_url.split('//')[-1].split('/')[0] 
    G.add_node(root_label, label=root_label, color="#4318FF", title="Target", size=25)
    
    for link in links:
        path = link.split('/')[-1]
        if not path: path = link.split('/')[-2] if len(link.split('/')) > 1 else "Index"
        label = (path[:15] + '..') if len(path) > 15 else path
        G.add_node(link, label=label, color="#00E396", title=link, size=12)
        G.add_edge(root_label, link, color="#A3AED0")

    net = Network(height="450px", width="100%", bgcolor="#FFFFFF", font_color="#2B3674")
    net.from_nx(G)
    
    net.set_options("""
    var options = {
    "nodes": { "font": { "size": 14, "face": "Poppins", "bold": true }, "borderWidth": 2, "borderColor": "#FFFFFF" },
    "edges": { "color": { "inherit": false }, "smooth": true, "width": 1.5 },
    "physics": { "forceAtlas2Based": { "gravitationalConstant": -60, "centralGravity": 0.015, "springLength": 110, "springConstant": 0.08 }, "maxVelocity": 50, "solver": "forceAtlas2Based", "timestep": 0.35, "stabilization": { "enabled": true } }
    }
    """)
    
    try:
        net.save_graph("graph.html")
        with open("graph.html", 'r', encoding='utf-8') as HtmlFile:
            return HtmlFile.read()
    except Exception as e:
        return f"<div>Graph Rendering Error: {e}</div>"

# --- 4. APP STATE ---
if "audit_data" not in st.session_state:
    st.session_state.audit_data = None
    st.session_state.app_state = "landing"

# --- 5. SIDEBAR ---
with st.sidebar:
    st.markdown("<h3 style='color: #2B3674; font-family: Poppins; font-weight: 800;'>Extraction Archive</h3>", unsafe_allow_html=True)
    history = db.get_recent_scans()
    if history:
        options = {f"{row[3][:10]} | {row[1]}": row[0] for row in history}
        selected_option = st.selectbox("Select Record", ["..."] + list(options.keys()), label_visibility="collapsed")
        
        if selected_option != "...":
            scan_id = options[selected_option]
            if st.button("Load Record"):
                loaded_data = db.get_scan_by_id(scan_id)
                if loaded_data:
                    st.session_state.audit_data = loaded_data
                    st.session_state.app_state = "results"
                    st.rerun()
    else:
        st.caption("No historical records available.")

# --- 6. DYNAMIC HEADER RENDERING ---
if st.session_state.app_state == "landing":
    st.markdown('<h1 class="mega-title">CleanScraper</h1>', unsafe_allow_html=True)
    st.markdown('<span class="mega-sub">Enterprise Data Extraction Engine</span>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="hero-features">
        <div class="feature-item" style="border-top-color: #4318FF;">
            <h4>Lightning Fast</h4>
            <p>Async DOM Parsing</p>
        </div>
        <div class="feature-item" style="border-top-color: #FF007A;">
            <h4>Security Audit</h4>
            <p>Header Vulnerability Checks</p>
        </div>
        <div class="feature-item" style="border-top-color: #00E396;">
            <h4>Graph Topology</h4>
            <p>Deep Network Mapping</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown('<h1 class="compact-title">CleanScraper</h1>', unsafe_allow_html=True)

# --- 7. SEARCH BAR (ALWAYS VISIBLE) ---
c_input, c_btn = st.columns([5, 1], gap="medium")
with c_input:
    target_url = st.text_input("Target URL", placeholder="https://en.wikipedia.org/wiki/Architecture", label_visibility="collapsed")
with c_btn:
    st.markdown("<style>div[data-testid='stButton'] { margin-top: 2px; }</style>", unsafe_allow_html=True)
    run_btn = st.button("Extract")

# --- 8. EXECUTION LOGIC ---
if run_btn and target_url:
    st.session_state.app_state = "results"
    with st.spinner("Executing Extraction Protocol..."):
        data = crawl_url(target_url) 
        st.session_state.audit_data = data
        
        if not data.get("error"):
            final_score = calculate_score(data)
            db.save_scan(target_url, final_score, data)
    st.rerun()

# --- 9. RESULTS DASHBOARD ---
if st.session_state.app_state == "results" and st.session_state.audit_data:
    data = st.session_state.audit_data
    
    if data.get("error"):
        st.error(f"Execution Error: {data['error']}")
    else:
        st.markdown(f"<div class='target-header'>Target Node: <span class='target-url-text'>{target_url}</span></div>", unsafe_allow_html=True)

        final_score = calculate_score(data)
        
        col_score, col_metrics1, col_metrics2 = st.columns([1.5, 2, 2], gap="large")

        with col_score:
            st.markdown('<div style="text-align: center; margin-bottom: 10px;"><span class="data-label" style="font-size: 1rem;">Optimization Score</span></div>', unsafe_allow_html=True)
            # We removed the broken HTML wrappers, the chart now handles its own background
            st.plotly_chart(create_donut_chart(final_score), use_container_width=True, config={'displayModeBar': False})

        with col_metrics1:
            st.markdown(f"<div class='data-card' style='border-top-color: #FF007A;'><span class='data-val'>{data['load_time']}s</span><span class='data-label'>Response Time</span></div>", unsafe_allow_html=True)
            st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)
            st.markdown(f"<div class='data-card' style='border-top-color: #00E5FF;'><span class='data-val'>{len(data['images'])}</span><span class='data-label'>Media Elements</span></div>", unsafe_allow_html=True)

        with col_metrics2:
            st.markdown(f"<div class='data-card' style='border-top-color: #FF9100;'><span class='data-val'>{data['status_code']}</span><span class='data-label'>HTTP Status</span></div>", unsafe_allow_html=True)
            st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)
            st.markdown(f"<div class='data-card' style='border-top-color: #868CFF;'><span class='data-val'>{data['internal_links_count']}</span><span class='data-label'>Discovered Links</span></div>", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        pdf_col, _ = st.columns([1, 4])
        with pdf_col:
            pdf_bytes = report_gen.create_pdf(target_url, data, final_score)
            st.download_button(
                label="Export Report",
                data=pdf_bytes,
                file_name="CleanScraper_Audit.pdf",
                mime="application/pdf"
            )

        st.markdown("<hr style='border: none; height: 2px; background: #E9EDF7; margin: 3rem 0;'>", unsafe_allow_html=True)

        t1, t2, t3 = st.tabs(["Raw Data", "Site Topology", "Security & Assets"])
        
        with t1:
            st.markdown("<h5 style='color: #2B3674; margin-bottom: 15px; font-weight: 800;'>Extracted Metadata</h5>", unsafe_allow_html=True)
            st.text_input("Page Title", data['title'], disabled=True)
            st.text_area("Meta Description", data['meta_desc'], disabled=True)

        with t2:
            st.markdown("<h5 style='color: #2B3674; margin-bottom: 15px; font-weight: 800;'>Internal Routing Map</h5>", unsafe_allow_html=True)
            if data['found_links']:
                graph_html = generate_knowledge_graph(target_url, data['found_links'])
                st.markdown('<div style="border-radius: 20px; overflow: hidden; box-shadow: 0px 10px 30px rgba(112, 144, 176, 0.12); border: 1px solid #E9EDF7;">', unsafe_allow_html=True)
                components.html(graph_html, height=450, scrolling=True)
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.info("No internal links to map.")

        with t3:
            st.markdown("<h5 style='color: #2B3674; margin-bottom: 15px; font-weight: 800;'>Security Header Analysis</h5>", unsafe_allow_html=True)
            sec_data = data.get("security", {})
            sec_cols = st.columns(4)
            for idx, (header, is_present) in enumerate(sec_data.items()):
                with sec_cols[idx % 4]:
                    color = "#00E396" if is_present else "#FF4560"
                    status = "SECURE" if is_present else "VULNERABLE"
                    st.markdown(f"""
                    <div style="background: #FFFFFF; border-top: 3px solid {color}; padding: 15px; border-radius: 12px; box-shadow: 0px 5px 15px rgba(112, 144, 176, 0.08); margin-bottom: 15px;">
                        <div style="font-size: 0.75rem; color: #A3AED0; font-weight: 600; text-transform: uppercase;">{header}</div>
                        <div style="font-size: 1rem; color: {color}; font-weight: 800; margin-top: 5px;">{status}</div>
                    </div>
                    """, unsafe_allow_html=True)
            
            st.markdown("<h5 style='color: #2B3674; margin-top: 30px; margin-bottom: 15px; font-weight: 800;'>Media Accessibility Audit</h5>", unsafe_allow_html=True)
            df_img = pd.DataFrame(data["images"])
            if not df_img.empty:
                missing = df_img[df_img['alt'] == '']
                st.markdown(f"<p style='color: #2B3674;'>Identified <b>{len(missing)}</b> images without alt-text parameters.</p>", unsafe_allow_html=True)
                if not missing.empty:
                    st.dataframe(missing['src'], use_container_width=True)
            else:
                st.markdown("<p style='color: #2B3674;'>No media elements found.</p>", unsafe_allow_html=True)