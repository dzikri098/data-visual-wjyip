import os
import glob
import re
import json
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# --- PAGE SETUP ---
st.set_page_config(
    page_title="Dashboard Inovasi Pemuda Jawa Barat",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- BASE DIRECTORIES ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# --- CUSTOM CSS & TYPOGRAPHY ---
st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700;800&display=swap" rel="stylesheet">
<style>
    /* Global Styles */
    html, body, [data-testid="stAppViewContainer"], [data-testid="stSidebar"], [data-testid="element-container"], button, select, input {
        font-family: 'Outfit', sans-serif !important;
        background-color: #080D1A;
        color: #E2E8F0;
    }
    
    /* Main Content Margins */
    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }
    
    /* Gradient Headings */
    .gradient-text {
        background: linear-gradient(90deg, #00F2FE 0%, #4FACFE 50%, #6366F1 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.25rem;
        letter-spacing: -0.8px;
        margin-bottom: 5px;
    }
    .gradient-text-sub {
        font-size: 0.95rem;
        color: #64748B;
        margin-bottom: 1.8rem;
    }
    
    /* Metric Cards */
    .kpi-card {
        background: linear-gradient(135deg, rgba(19, 27, 46, 0.75) 0%, rgba(10, 15, 30, 0.95) 100%);
        border: 1px solid rgba(255, 255, 255, 0.04);
        border-left: 4px solid #00F2FE;
        border-radius: 12px;
        padding: 22px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
        margin-bottom: 15px;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .kpi-card:hover {
        transform: translateY(-3px) scale(1.01);
        box-shadow: 0 10px 30px rgba(0, 242, 254, 0.15);
        border-color: rgba(0, 242, 254, 0.4);
    }
    .kpi-label {
        font-size: 0.75rem;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-bottom: 6px;
    }
    .kpi-value {
        font-size: 2rem;
        font-weight: 800;
        color: #FFFFFF;
        letter-spacing: -0.5px;
        line-height: 1.1;
    }
    .metric-delta {
        font-size: 0.8rem;
        color: #00F2FE;
        margin-top: 5px;
        font-weight: 600;
    }
    
    /* Vertical Timeline */
    .timeline-container {
        position: relative;
        padding: 10px 0;
        margin-left: 15px;
    }
    .timeline-container::before {
        content: '';
        position: absolute;
        top: 0;
        bottom: 0;
        left: 18px;
        width: 2px;
        background: linear-gradient(180deg, #00F2FE 0%, rgba(99, 102, 241, 0.15) 100%);
    }
    .timeline-item {
        position: relative;
        margin-bottom: 22px;
        padding-left: 45px;
    }
    .timeline-badge {
        position: absolute;
        left: 0;
        top: 4px;
        width: 36px;
        height: 36px;
        background: #111827;
        border: 2px solid #00F2FE;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.05rem;
        z-index: 1;
        box-shadow: 0 0 10px rgba(0, 242, 254, 0.3);
        transition: transform 0.3s ease;
    }
    .timeline-item:hover .timeline-badge {
        transform: scale(1.15) rotate(5deg);
    }
    .timeline-content {
        background: linear-gradient(135deg, rgba(22, 31, 56, 0.5) 0%, rgba(13, 20, 38, 0.75) 100%);
        border: 1px solid rgba(255, 255, 255, 0.04);
        border-radius: 12px;
        padding: 18px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
        transition: all 0.3s ease;
    }
    .timeline-content:hover {
        border-color: rgba(0, 242, 254, 0.3);
        box-shadow: 0 8px 25px rgba(0, 242, 254, 0.12);
        transform: translateX(4px);
    }
    .timeline-date {
        font-size: 0.72rem;
        font-weight: 700;
        color: #00F2FE;
        letter-spacing: 1.2px;
        text-transform: uppercase;
        margin-bottom: 4px;
    }
    .timeline-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 6px;
    }
    .timeline-text {
        font-size: 0.85rem;
        color: #94A3B8;
        line-height: 1.45;
        margin: 0;
    }
    
    /* Headers & Typography overrides */
    h1, h2, h3, h4, h5, h6, [data-testid="stSidebar"] {
        font-family: 'Outfit', sans-serif !important;
        letter-spacing: -0.5px;
    }
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #040712 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.02) !important;
    }
    
    /* Info Box Callout */
    .callout-box {
        background: linear-gradient(90deg, rgba(245, 158, 11, 0.08) 0%, rgba(245, 158, 11, 0.02) 100%);
        border: 1px solid rgba(245, 158, 11, 0.15);
        border-left: 4px solid #F59E0B;
        border-radius: 8px;
        padding: 18px;
        margin-bottom: 20px;
        box-shadow: 0 4px 15px rgba(245, 158, 11, 0.05);
    }
    
    /* Explanation Cards for GA Page */
    .explanation-card {
        background: linear-gradient(135deg, rgba(22, 31, 56, 0.45) 0%, rgba(13, 20, 38, 0.7) 100%);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 22px;
        margin-top: 15px;
        margin-bottom: 35px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
    }
</style>
""", unsafe_allow_html=True)


# --- UTILITIES: NAME NORMALIZATION & HELPERS ---

def normalize_city_name(name):
    """Normalize Kabupaten/Kota prefixes for perfect alignment across datasets."""
    if not isinstance(name, str):
        return ""
    name = name.strip()
    # Normalize Kabupaten and Kota prefixes
    if name.startswith("Kab. "):
        return name[5:].strip()
    elif name.startswith("Kabupaten "):
        return name[10:].strip()
    elif name.startswith("Kab "):
        return name[4:].strip()
    # If starts with Kota, keep the 'Kota ' prefix (e.g. 'Kota Bandung')
    return name

def normalize_province_name(name):
    """Normalize province names for perfect mapping to Indonesia geojson keys."""
    if not isinstance(name, str):
        return ""
    name = name.strip()
    mapping = {
        "DKI Jakarta": "Jakarta Special Capital Region",
        "Daerah Istimewa Yogyakarta": "DI Yogyakarta",
        "D.I. Yogyakarta": "DI Yogyakarta",
        "Yogyakarta": "DI Yogyakarta",
        "Kepulauan Bangka Belitung": "Bangka-Belitung Islands",
        "Bangka Belitung": "Bangka-Belitung Islands",
        "Papua Pegunungan": "Papua",
        "Papua Selatan": "Papua",
        "Papua Tengah": "Papua",
        "Papua Barat Daya": "Papua Barat"
    }
    return mapping.get(name, name)

def get_age_group(age):
    """Categorize age groups aligned with Indonesian Youth Law (16-30 years)."""
    if pd.isna(age):
        return "Tidak Diketahui"
    if age < 16:
        return "< 16 Tahun (Bukan Pemuda)"
    elif 16 <= age <= 18:
        return "16-18 Tahun"
    elif 19 <= age <= 24:
        return "19-24 Tahun"
    elif 25 <= age <= 30:
        return "25-30 Tahun"
    else:
        return "> 30 Tahun (Bukan Pemuda)"

def parse_pendaftar_filename(filename):
    """Extract metadata (Program, Year, Batch) from applicants filename."""
    basename = os.path.basename(filename)
    year_match = re.search(r'(2024|2025|2026)', basename)
    year = int(year_match.group(1)) if year_match else 2025
    program = "Unknown"
    if "Data Analyst" in basename:
        program = "Data Analyst"
    elif "Digital Marketing" in basename:
        program = "Digital Marketing"
    elif "Graphic Design" in basename:
        program = "Graphic Design"
    elif "Content Creator" in basename:
        program = "Content Creator"
    elif "Sosial Media" in basename or "Social Media" in basename:
        program = "Sosial Media Marketing"
    batch = "Batch 1"
    if "Batch 2" in basename:
        batch = "Batch 2"
    return program, year, batch

def parse_penerima_filename(filename):
    """Extract metadata (Program, Year) from beneficiaries filename."""
    basename = os.path.basename(filename)
    year_match = re.search(r'(2024|2025|2026)', basename)
    year = int(year_match.group(1)) if year_match else 2025
    program = "Unknown"
    if "Data Analyst" in basename:
        program = "Data Analyst"
    elif "Digital Marketing" in basename:
        program = "Digital Marketing"
    elif "Graphic Design" in basename:
        program = "Graphic Design"
    elif "Content Creator" in basename:
        program = "Content Creator"
    elif "Sosial Media" in basename or "Social Media" in basename:
        program = "Sosial Media Marketing"
    return program, year

def style_plotly_fig(fig):
    """Apply global dark theme styling parameters to any Plotly chart."""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E2E8F0",
        font_family="Outfit, sans-serif",
        xaxis=dict(
            gridcolor="#1E293B",
            linecolor="#1E293B",
            zerolinecolor="#1E293B",
        ),
        yaxis=dict(
            gridcolor="#1E293B",
            linecolor="#1E293B",
            zerolinecolor="#1E293B",
        ),
        margin=dict(l=10, r=10, t=30, b=10),
    )
    return fig

def make_metric_card(label, value, delta=None):
    """Generate HTML snippet for a card-styled metric key performance indicator."""
    delta_html = f'<div class="metric-delta">{delta}</div>' if delta else ''
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)


# --- DATA LOADING & CACHING FUNCTIONS ---

@st.cache_data
def load_user_data():
    csv_file = os.path.join(BASE_DIR, "DataPengguna", "data-pengguna-2026-06-22.csv")
    df = pd.read_csv(csv_file)
    df['Tanggal Lahir'] = pd.to_datetime(df['Tanggal Lahir'], errors='coerce')
    df['Age'] = 2026 - df['Tanggal Lahir'].dt.year
    # filter out unrealistic age outliers
    df.loc[(df['Age'] < 0) | (df['Age'] > 100), 'Age'] = None
    df['Age Group'] = df['Age'].apply(get_age_group)
    df['normalized_prov'] = df['Provinsi'].apply(normalize_province_name)
    df['normalized_city'] = df['Kab / Kota'].apply(normalize_city_name)
    return df

@st.cache_data
def load_bps_data():
    bps_file = os.path.join(BASE_DIR, "datapemuda_bps2025.txt")
    with open(bps_file, "r") as f:
        content = f.read()
    local_vars = {}
    exec(content, {}, local_vars)
    bps_total = local_vars.get("BPS_TOTAL_YOUTH", 12198445)
    city_data = local_vars.get("CITY_POPULATION_DATA", [])
    df_bps = pd.DataFrame(city_data)
    df_bps['normalized_city'] = df_bps['label'].apply(normalize_city_name)
    return bps_total, df_bps

@st.cache_data
def load_geojson_data():
    # Load Province GeoJSON
    with open(os.path.join(BASE_DIR, "GeoData", "indonesia_provinces_simplified.json")) as f:
        geojson_prov = json.load(f)
    # Load Regency GeoJSON
    with open(os.path.join(BASE_DIR, "GeoData", "indonesia_regencies_simplified.json")) as f:
        geojson_reg = json.load(f)
    
    # Inject normalized name inside feature properties for perfect matching
    for f in geojson_reg['features']:
        f['properties']['normalized_name'] = normalize_city_name(f['properties']['name'])
        
    return geojson_prov, geojson_reg

@st.cache_data
def load_applicants_data():
    files = glob.glob(os.path.join(BASE_DIR, "DataPendaftarSertifikasi", "*.xlsx"))
    dfs = []
    for f in files:
        basename = os.path.basename(f)
        program, year, batch = parse_pendaftar_filename(basename)
        try:
            df = pd.read_excel(f, sheet_name="Peserta")
            df_std = pd.DataFrame()
            df_std['Nama'] = df['Nama'] if 'Nama' in df.columns else df['Nama Lengkap'] if 'Nama Lengkap' in df.columns else "N/A"
            df_std['NIK'] = df['NIK'] if 'NIK' in df.columns else None
            df_std['Tanggal Lahir'] = pd.to_datetime(df['Tanggal Lahir'], errors='coerce')
            df_std['Age'] = 2026 - df_std['Tanggal Lahir'].dt.year
            df_std['Age Group'] = df_std['Age'].apply(get_age_group)
            
            raw_city = df['Kabupaten/Kota'] if 'Kabupaten/Kota' in df.columns else df['Kab / Kota'] if 'Kab / Kota' in df.columns else None
            df_std['Kab_Kota'] = raw_city.apply(normalize_city_name)
            
            raw_prov = df['Provinsi'] if 'Provinsi' in df.columns else "Jawa Barat"
            df_std['Provinsi'] = raw_prov.apply(normalize_province_name)
            
            df_std['Email'] = df['Email'] if 'Email' in df.columns else None
            df_std['Program'] = program
            df_std['Year'] = year
            df_std['Batch'] = batch
            dfs.append(df_std)
        except Exception as e:
            print(f"Error loading {f}: {e}")
    if dfs:
        return pd.concat(dfs, ignore_index=True)
    return pd.DataFrame()

@st.cache_data
def load_beneficiaries_data():
    files = glob.glob(os.path.join(BASE_DIR, "DataPenerimaManfaatSertifikasi", "*.xlsx"))
    dfs = []
    for f in files:
        basename = os.path.basename(f)
        program, year = parse_penerima_filename(basename)
        try:
            df = pd.read_excel(f, sheet_name="Sheet1")
            df_std = pd.DataFrame()
            df_std['Nama'] = df['Nama'] if 'Nama' in df.columns else "N/A"
            
            raw_city = df['Asal Kab/Kota'] if 'Asal Kab/Kota' in df.columns else df['Kabupaten/Kota'] if 'Kabupaten/Kota' in df.columns else None
            df_std['Kab_Kota'] = raw_city.apply(normalize_city_name)
            
            df_std['Email'] = df['Email'] if 'Email' in df.columns else None
            df_std['Program'] = program
            df_std['Year'] = year
            dfs.append(df_std)
        except Exception as e:
            print(f"Error loading {f}: {e}")
    if dfs:
        return pd.concat(dfs, ignore_index=True)
    return pd.DataFrame()


# --- LOAD DATA IN BACKGROUND ---
with st.spinner("Memuat dataset dan menyusun visualisasi..."):
    df_users = load_user_data()
    bps_total_y, df_bps = load_bps_data()
    geojson_prov, geojson_reg = load_geojson_data()
    df_app = load_applicants_data()
    df_ben = load_beneficiaries_data()


# --- SIDEBAR & BRANDING ---
with st.sidebar:
    st.markdown("""
    <div style='text-align: center; padding: 25px 0;'>
        <h2 style='margin: 0; color: #00F2FE; font-weight: 800; font-size: 1.7rem; letter-spacing: -0.5px;'>West Java Youth Innovation Platform</h2>
        <div style='color: #64748B; font-size: 0.8rem; font-weight: 600; letter-spacing: 2.5px; text-transform: uppercase; margin-top: 6px;'>Analisis</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    
    # Navigation Radio
    page = st.radio(
        "Pilih Halaman Analisis",
        ["Ringkasan Utama", "Pendaftar Sertifikasi", "Penerima Manfaat Program", "Lalu Lintas Google Analytics", "Analisis Instagram"]
    )
    
    st.markdown("---")
    total_u_sidebar = len(df_users)
    jabar_u_sidebar = len(df_users[df_users['normalized_prov'] == 'Jawa Barat'])
    total_app_sidebar = len(df_app)
    total_ben_sidebar = len(df_ben)
    
    st.markdown(f"""
    <div style='font-size: 0.8rem; color: #64748B;'>
        <p style='text-transform: uppercase; letter-spacing: 1px; font-weight: 700; margin-bottom: 8px;'>Statistik Platform</p>
        <div style='margin-bottom: 6px;'>Pengguna Terdaftar: <b style='color: #E2E8F0;'>{total_u_sidebar:,}</b></div>
        <div style='margin-bottom: 6px;'>Pengguna Jawa Barat: <b style='color: #E2E8F0;'>{jabar_u_sidebar:,}</b></div>
        <div style='margin-bottom: 6px;'>Pendaftar Program: <b style='color: #E2E8F0;'>{total_app_sidebar:,}</b></div>
        <div>Penerima Manfaat: <b style='color: #E2E8F0;'>{total_ben_sidebar:,}</b></div>
    </div>
    """, unsafe_allow_html=True)


# ================= PAGE 1: RINGKASAN UTAMA =================
if page == "Ringkasan Utama":
    # Cinematic Gradient Header
    st.markdown('<h1 class="gradient-text">Pendaftaran Platform & Perbandingan BPS</h1>', unsafe_allow_html=True)
    st.markdown('<p class="gradient-text-sub">Perkembangan sejarah pendaftaran website, distribusi geografis, demografi usia, dan perbandingan penetrasi dengan statistik Pemuda BPS 2025.</p>', unsafe_allow_html=True)

    # 1. Milestone Timeline (Cinematic redesign)
    st.markdown("### Sejarah & Milestone Platform")
    st.markdown("""
    <div class="timeline-container">
        <div class="timeline-item">
            <div class="timeline-badge">1</div>
            <div class="timeline-content">
                <div class="timeline-date">September 2024</div>
                <div class="timeline-title">Pembangunan Platform Selesai</div>
                <p class="timeline-text">Sistem utama, basis data pengguna, dan arsitektur pendaftaran diselesaikan secara penuh sebagai fondasi inovasi digital Jawa Barat.</p>
            </div>
        </div>
        <div class="timeline-item">
            <div class="timeline-badge">2</div>
            <div class="timeline-content">
                <div class="timeline-date">September 2024</div>
                <div class="timeline-title">Uji Coba Pendaftaran</div>
                <p class="timeline-text">Fungsionalitas pendaftaran divalidasi pertama kali melalui uji coba program Sertifikasi Digital Marketing 2024.</p>
            </div>
        </div>
        <div class="timeline-item">
            <div class="timeline-badge">3</div>
            <div class="timeline-content">
                <div class="timeline-date">Desember 2024</div>
                <div class="timeline-title">Dibuka Untuk Umum</div>
                <p class="timeline-text">Pendaftaran event resmi dibuka secara publik untuk seluruh pemuda di 27 Kabupaten/Kota se-Jawa Barat.</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("---")
    
    # 2. Main KPI Statistics
    total_u = len(df_users)
    jabar_df = df_users[df_users['normalized_prov'] == 'Jawa Barat']
    jabar_u = len(jabar_df)
    jabar_youth_df = jabar_df[(jabar_df['Age'] >= 16) & (jabar_df['Age'] <= 30)]
    jabar_y = len(jabar_youth_df)
    overall_penetration = (jabar_y / bps_total_y) * 100
    
    col_k1, col_k2, col_k3, col_k4 = st.columns(4)
    with col_k1:
        make_metric_card("Total Pengguna Platform", f"{total_u:,}", "Di Seluruh Provinsi Indonesia")
    with col_k2:
        make_metric_card("Pengguna Jawa Barat", f"{jabar_u:,}", f"{jabar_u/total_u*100:.1f}% dari Total Pengguna")
    with col_k3:
        make_metric_card("Pemuda Jawa Barat (16-30)", f"{jabar_y:,}", f"{jabar_y/jabar_u*100:.1f}% dari Pengguna Jabar")
    with col_k4:
        make_metric_card("Tingkat Penetrasi Pemuda", f"{overall_penetration:.4f}%", "Dibandingkan Data BPS 2025")
        
    st.markdown("---")
    
    # 3. Maps Section
    st.markdown("### Peta Distribusi & Penetrasi Pengguna")
    
    # Toggle map selection
    map_tabs = st.tabs(["Pemetaan Kabupaten/Kota Jawa Barat", "Pemetaan Provinsi Indonesia"])
    
    # Tab A: West Java Regency Mapping
    with map_tabs[0]:
        st.subheader("Rincian Wilayah & Penetrasi Jawa Barat")
        
        # Prepare merged dataset
        user_jabar_counts = jabar_df['normalized_city'].value_counts().reset_index()
        user_jabar_counts.columns = ['normalized_city', 'User Count']
        
        df_merge = pd.merge(df_bps, user_jabar_counts, on='normalized_city', how='left').fillna(0)
        df_merge['User Count'] = df_merge['User Count'].astype(int)
        df_merge['Penetration Rate (%)'] = (df_merge['User Count'] / df_merge['totalYouth']) * 100
        
        col_m1, col_m2 = st.columns([2, 1])
        with col_m1:
            metric_options = {
                "Pengguna Terdaftar": "User Count",
                "Populasi Pemuda BPS (2025)": "totalYouth",
                "Tingkat Penetrasi (%)": "Penetration Rate (%)"
            }
            selected_display = st.selectbox("Pilih Metrik Peta untuk Divisualisasikan", list(metric_options.keys()))
            selected_col = metric_options[selected_display]
            
            # Filter regencies geojson features to match West Java regencies only
            wz_names = set(df_bps['normalized_city'].unique())
            wz_features = [f for f in geojson_reg['features'] if f['properties']['normalized_name'] in wz_names]
            geojson_wz = {'type': 'FeatureCollection', 'features': wz_features}
            
            # Mapbox plots using px.choropleth_map (new, non-deprecated method)
            color_scale = 'Electric' if selected_col == 'Penetration Rate (%)' else 'Viridis'
            fig_wj = px.choropleth_map(
                df_merge,
                geojson=geojson_wz,
                locations='normalized_city',
                featureidkey='properties.normalized_name',
                color=selected_col,
                color_continuous_scale=color_scale,
                map_style="carto-darkmatter",
                zoom=7.3,
                center={"lat": -6.9, "lon": 107.6},
                opacity=0.65,
                hover_name='label',
                hover_data={
                    'totalYouth': ':,',
                    'User Count': ':,',
                    'Penetration Rate (%)': ':.4f'
                }
            )
            fig_wj.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#E2E8F0",
                margin=dict(l=0, r=0, t=0, b=0),
                coloraxis_colorbar=dict(title=selected_display)
            )
            st.plotly_chart(fig_wj, width='stretch', config={'scrollZoom': False, 'displayModeBar': False})
            
        with col_m2:
            st.markdown("<br><br>", unsafe_allow_html=True)
            st.markdown("#### Kabupaten/Kota Teratas")
            # Show sorted list based on selection
            df_sort = df_merge.sort_values(by=selected_col, ascending=False).head(10)
            
            # Draw simple bar chart of selection
            fig_bar_wj = px.bar(
                df_sort,
                x=selected_col,
                y='label',
                orientation='h',
                color_discrete_sequence=['#00F2FE'],
                labels={selected_col: selected_display, 'label': 'Kabupaten / Kota'}
            )
            fig_bar_wj.update_layout(yaxis={'categoryorder':'total ascending'})
            style_plotly_fig(fig_bar_wj)
            st.plotly_chart(fig_bar_wj, width='stretch', config={'displayModeBar': False})
            
    # Tab B: Indonesia Province Mapping
    with map_tabs[1]:
        st.subheader("Distribusi Pengguna Per Provinsi")
        col_prov_map, col_prov_list = st.columns([2, 1])
        with col_prov_map:
            # Group counts
            prov_counts = df_users['normalized_prov'].value_counts().reset_index()
            prov_counts.columns = ['normalized_prov', 'User Count']
            
            fig_indo = px.choropleth_map(
                prov_counts,
                geojson=geojson_prov,
                locations='normalized_prov',
                featureidkey='properties.name',
                color='User Count',
                color_continuous_scale='Deep',
                map_style="carto-darkmatter",
                zoom=3.8,
                center={"lat": -2.5, "lon": 118},
                opacity=0.65,
                hover_name='normalized_prov',
                hover_data={'User Count': ':,'}
            )
            fig_indo.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#E2E8F0",
                margin=dict(l=0, r=0, t=0, b=0)
            )
            st.plotly_chart(fig_indo, width='stretch', config={'scrollZoom': False, 'displayModeBar': False})
            
        with col_prov_list:
            st.markdown("#### Pengguna Per Provinsi")
            df_prov_list = prov_counts.sort_values(by='User Count', ascending=False)
            st.dataframe(
                df_prov_list.rename(columns={'normalized_prov': 'Provinsi', 'User Count': 'Pengguna Terdaftar'}),
                width='stretch',
                hide_index=True
            )
            
    st.markdown("---")
    
    # 4. Demographics Section
    st.markdown("### Wawasan Demografis (Pengguna Jawa Barat)")
    
    col_d1, col_d2 = st.columns(2)
    with col_d1:
        st.markdown("#### Kategori Usia Pengguna")
        age_group_counts = jabar_df['Age Group'].value_counts().reset_index()
        age_group_counts.columns = ['Age Group', 'Users']
        
        # Donut Chart for categories
        fig_donut = px.pie(
            age_group_counts,
            names='Age Group',
            values='Users',
            hole=0.45,
            color_discrete_sequence=['#00F2FE', '#3B82F6', '#6366F1', '#A855F7', '#EF4444'],
        )
        style_plotly_fig(fig_donut)
        st.plotly_chart(fig_donut, width='stretch', config={'displayModeBar': False})
        
    with col_d2:
        st.markdown("#### Histogram Distribusi Usia")
        # Age distribution histogram
        df_jabar_valid_age = jabar_df[jabar_df['Age'].notna()]
        fig_hist = px.histogram(
            df_jabar_valid_age,
            x='Age',
            nbins=35,
            color_discrete_sequence=['#00F2FE'],
            labels={'Age': 'Usia (Tahun)'}
        )
        fig_hist.update_layout(
            bargap=0.08,
            yaxis_title="Jumlah Pengguna"
        )
        style_plotly_fig(fig_hist)
        st.plotly_chart(fig_hist, width='stretch', config={'displayModeBar': False})


# ================= PAGE 2: PENDAFTAR SERTIFIKASI =================
elif page == "Pendaftar Sertifikasi":
    # Cinematic Gradient Header
    st.markdown('<h1 class="gradient-text">Wawasan Pendaftar Program Sertifikasi</h1>', unsafe_allow_html=True)
    st.markdown('<p class="gradient-text-sub">Rincian kompetensi peminat, tahun pelaksanaan sertifikasi BNSP, distribusi rentang usia, dan asal wilayah pendaftar.</p>', unsafe_allow_html=True)
    
    # Metric aggregates
    total_applicants = len(df_app)
    unique_programs = df_app['Program'].nunique()
    unique_years = df_app['Year'].nunique()
    
    col_ap1, col_ap2, col_ap3 = st.columns(3)
    with col_ap1:
        make_metric_card("Total Pendaftar Program", f"{total_applicants:,}", "Di Seluruh Skema Sertifikasi")
    with col_ap2:
        make_metric_card("Program Kompetensi Tersedia", f"{unique_programs}", "Data Analyst, Digital Marketing, CC, SMM, dll.")
    with col_ap3:
        make_metric_card("Tahun Sertifikasi", f"{unique_years} Tahun", "Angkatan Batch 2025 - 2026")
        
    st.markdown("---")
    
    # Filters in card-like container
    st.markdown("#### Saring Pendaftar Program")
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        programs_avail = sorted(df_app['Program'].unique().tolist())
        selected_progs = st.multiselect("Saring Berdasarkan Program", programs_avail, default=programs_avail)
    with col_f2:
        years_avail = sorted(df_app['Year'].unique().tolist())
        selected_years = st.multiselect("Saring Berdasarkan Tahun", years_avail, default=years_avail)
        
    # Apply filters
    df_app_filtered = df_app[
        (df_app['Program'].isin(selected_progs)) &
        (df_app['Year'].isin(selected_years))
    ]
    
    if df_app_filtered.empty:
        st.warning("Tidak ada data yang cocok dengan penyaringan terpilih. Silakan ubah opsi penyaring di atas.")
    else:
        # Visuals
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            st.markdown("#### Jumlah Pendaftar Berdasarkan Program & Tahun")
            df_prog_yr = df_app_filtered.groupby(['Program', 'Year']).size().reset_index(name='Applicants')
            df_prog_yr['Year'] = df_prog_yr['Year'].astype(str) # category format
            
            fig_app_bar = px.bar(
                df_prog_yr,
                x='Program',
                y='Applicants',
                color='Year',
                barmode='group',
                color_discrete_map={'2025': '#00F2FE', '2026': '#3B82F6'},
                labels={'Applicants': 'Jumlah Pendaftar', 'Program': 'Skema Program'}
            )
            style_plotly_fig(fig_app_bar)
            st.plotly_chart(fig_app_bar, width='stretch', config={'displayModeBar': False})
            
        with col_c2:
            st.markdown("#### Rincian Kelompok Usia")
            df_app_age = df_app_filtered['Age Group'].value_counts().reset_index()
            df_app_age.columns = ['Age Group', 'Applicants']
            
            fig_app_donut = px.pie(
                df_app_age,
                names='Age Group',
                values='Applicants',
                hole=0.45,
                color_discrete_sequence=['#00F2FE', '#3B82F6', '#6366F1', '#A855F7', '#EF4444'],
            )
            style_plotly_fig(fig_app_donut)
            st.plotly_chart(fig_app_donut, width='stretch', config={'displayModeBar': False})
            
        st.markdown("---")
        
        col_c3, col_c4 = st.columns([1, 1])
        with col_c3:
            st.markdown("#### Distribusi Geografis di Jawa Barat (10 Kabupaten/Kota Teratas)")
            df_app_wj = df_app_filtered[df_app_filtered['Provinsi'] == 'Jawa Barat']
            df_app_geo = df_app_wj['Kab_Kota'].value_counts().reset_index().head(10)
            df_app_geo.columns = ['Kabupaten / Kota', 'Applicants']
            
            fig_app_geo_bar = px.bar(
                df_app_geo,
                x='Applicants',
                y='Kabupaten / Kota',
                orientation='h',
                color_discrete_sequence=['#3B82F6'],
                labels={'Applicants': 'Jumlah Pendaftar'}
            )
            fig_app_geo_bar.update_layout(yaxis={'categoryorder':'total ascending'})
            style_plotly_fig(fig_app_geo_bar)
            st.plotly_chart(fig_app_geo_bar, width='stretch', config={'displayModeBar': False})
            
        with col_c4:
            st.markdown("#### Distribusi Usia Detail (Rentang 10 - 50 Tahun)")
            # Saring usia antara 10 sampai 50 tahun
            df_app_valid_age = df_app_filtered[(df_app_filtered['Age'] >= 10) & (df_app_filtered['Age'] <= 50)]
            fig_app_hist = px.histogram(
                df_app_valid_age,
                x='Age',
                nbins=40,
                color_discrete_sequence=['#00F2FE'],
                labels={'Age': 'Usia (Tahun)'},
                range_x=[10, 50]
            )
            fig_app_hist.update_layout(
                bargap=0.08,
                yaxis_title="Jumlah Pendaftar"
            )
            style_plotly_fig(fig_app_hist)
            st.plotly_chart(fig_app_hist, width='stretch', config={'displayModeBar': False})


# ================= PAGE 3: PENERIMA MANFAAT PROGRAM =================
elif page == "Penerima Manfaat Program":
    # Cinematic Gradient Header
    st.markdown('<h1 class="gradient-text">Analisis Penerima Manfaat Sertifikasi</h1>', unsafe_allow_html=True)
    st.markdown('<p class="gradient-text-sub">Informasi data penerima manfaat program sertifikasi, analisis daya saing tingkat kelulusan, dan peta asal pemuda penerima.</p>', unsafe_allow_html=True)
    
    # Metric aggregates
    total_beneficiaries = len(df_ben)
    total_applicants = len(df_app)
    overall_acceptance = (total_beneficiaries / total_applicants) * 100
    
    col_b1, col_b2, col_b3 = st.columns(3)
    with col_b1:
        make_metric_card("Total Penerima Manfaat Terpilih", f"{total_beneficiaries}", "Menyelesaikan & Mengonfirmasi Sertifikasi BNSP")
    with col_b2:
        make_metric_card("Total Pendaftar Platform", f"{total_applicants:,}", "Di Seluruh Skema & Batch")
    with col_b3:
        make_metric_card("Rata-Rata Tingkat Kelulusan", f"{overall_acceptance:.2f}%", "Profil Seleksi Kategori Sangat Ketat")
        
    st.markdown("---")
    
    # 1. Competitiveness: Applicants vs Beneficiaries
    st.markdown("### Keketatan Penerimaan & Tingkat Kelulusan")
    
    app_counts = df_app.groupby(['Program', 'Year']).size().reset_index(name='Applicants')
    ben_counts = df_ben.groupby(['Program', 'Year']).size().reset_index(name='Beneficiaries')
    
    # Merge
    comp_df = pd.merge(app_counts, ben_counts, on=['Program', 'Year'], how='outer').fillna(0)
    comp_df['Applicants'] = comp_df['Applicants'].astype(int)
    comp_df['Beneficiaries'] = comp_df['Beneficiaries'].astype(int)
    
    # Calculate acceptance rates
    comp_df['Acceptance Rate (%)'] = (comp_df['Beneficiaries'] / comp_df['Applicants'] * 100)
    comp_df.loc[comp_df['Applicants'] == 0, 'Acceptance Rate (%)'] = None
    
    col_comp_chart, col_comp_table = st.columns([1, 1])
    with col_comp_chart:
        df_comp_chart = comp_df[comp_df['Applicants'] > 0].copy()
        df_comp_chart['Key'] = df_comp_chart['Program'] + " (" + df_comp_chart['Year'].astype(str) + ")"
        
        fig_rate = px.bar(
            df_comp_chart,
            x='Acceptance Rate (%)',
            y='Key',
            orientation='h',
            color_discrete_sequence=['#00F2FE'],
            labels={'Key': 'Batch Skema Program', 'Acceptance Rate (%)': 'Tingkat Kelulusan (%)'},
            title="Tingkat Kelulusan per Program Kompetensi (%)"
        )
        fig_rate.update_layout(yaxis={'categoryorder':'total ascending'})
        style_plotly_fig(fig_rate)
        st.plotly_chart(fig_rate, width='stretch', config={'displayModeBar': False})
        
    with col_comp_table:
        st.markdown("#### Ringkasan Metrik Penerimaan")
        
        display_df = comp_df.copy()
        display_df['Applicants'] = display_df['Applicants'].apply(lambda x: f"{x:,}" if x > 0 else "Uji Coba Pengujian")
        display_df['Acceptance Rate (%)'] = display_df['Acceptance Rate (%)'].apply(lambda x: f"{x:.2f}%" if pd.notna(x) else "N/A")
        
        st.dataframe(
            display_df.rename(columns={
                'Program': 'Skema Sertifikasi',
                'Year': 'Tahun Batch',
                'Applicants': 'Pendaftar',
                'Beneficiaries': 'Diterima (Penerima Manfaat)',
                'Acceptance Rate (%)': 'Keketatan / Lulus (%)'
            }),
            width='stretch',
            hide_index=True
        )
        
    st.markdown("---")
    
    # 2. Beneficiaries Geography
    st.markdown("### Distribusi Geografis Penerima Manfaat")
    col_bg1, col_bg2 = st.columns(2)
    with col_bg1:
        st.markdown("#### Kabupaten/Kota Asal Penerima Manfaat Teratas")
        df_ben_geo = df_ben['Kab_Kota'].value_counts().reset_index().head(10)
        df_ben_geo.columns = ['Kabupaten / Kota', 'Penerima Manfaat Terpilih']
        
        fig_ben_geo = px.bar(
            df_ben_geo,
            x='Penerima Manfaat Terpilih',
            y='Kabupaten / Kota',
            orientation='h',
            color_discrete_sequence=['#3B82F6'],
        )
        fig_ben_geo.update_layout(yaxis={'categoryorder':'total ascending'})
        style_plotly_fig(fig_ben_geo)
        st.plotly_chart(fig_ben_geo, width='stretch', config={'displayModeBar': False})
        
    with col_bg2:
        st.markdown("#### Distribusi Berdasarkan Skema Program")
        df_ben_prog = df_ben['Program'].value_counts().reset_index()
        df_ben_prog.columns = ['Program', 'Penerima Manfaat Terpilih']
        
        fig_ben_prog = px.pie(
            df_ben_prog,
            names='Program',
            values='Penerima Manfaat Terpilih',
            hole=0.45,
            color_discrete_sequence=['#00F2FE', '#3B82F6', '#6366F1', '#A855F7', '#EF4444'],
        )
        style_plotly_fig(fig_ben_prog)
        st.plotly_chart(fig_ben_prog, width='stretch', config={'displayModeBar': False})

    # Beneficiary Table
    st.markdown("#### Pratinjau Daftar Penerima Manfaat")
    st.dataframe(
        df_ben[['Nama', 'Email', 'Program', 'Year', 'Kab_Kota']],
        width='stretch'
    )


# ================= PAGE 4: LALU LINTAS GOOGLE ANALYTICS =================
elif page == "Lalu Lintas Google Analytics":
    st.markdown('<h1 class="gradient-text">Lalu Lintas Google Analytics</h1>', unsafe_allow_html=True)
    st.markdown('<p class="gradient-text-sub">Analisis data interaksi pengunjung, saluran masuk akuisisi, demografi wilayah, dan keterlibatan pengguna dari Google Analytics (GA4).</p>', unsafe_allow_html=True)
    
    # Ringkasan Indikator Keterlibatan Utama
    st.image(os.path.join(BASE_DIR, "assets", "media__1782157746338.png"), caption="Ringkasan Kinerja Keterlibatan Pengunjung Platform", width='stretch')
    st.markdown("""
    <div class="explanation-card">
        <h4 style="color: #00F2FE; margin-top: 0; margin-bottom: 12px; font-weight: 700;">Ringkasan Indikator Keterlibatan Utama</h4>
        <div style="font-size: 0.92rem; line-height: 1.6; color: #E2E8F0;">
            <p style="margin-bottom: 8px;"><strong>Indikator Kunci Laporan:</strong></p>
            <ul style="margin-top: 0; margin-bottom: 15px; padding-left: 20px;">
                <li><strong>Pengguna Aktif (Active Users)</strong>: 15.000 pengguna yang berinteraksi dalam rentang waktu laporan.</li>
                <li><strong>Rata-Rata Waktu Keterlibatan</strong>: 4 menit 37 detik per pengguna, menunjukkan waktu retensi halaman yang cukup baik.</li>
                <li><strong>Jumlah Peristiwa (Event Count)</strong>: 282.000 total aksi/peristiwa yang terekam di platform.</li>
                <li><strong>Rasio Keterlibatan (Engagement Rate)</strong>: <strong>64,1%</strong> dari seluruh sesi dinilai sebagai sesi terlibat (mengunjungi minimal 2 halaman, atau menghabiskan waktu minimal 10 detik).</li>
            </ul>
            <p style="margin-bottom: 8px;"><strong>Analisis &amp; Penjelasan:</strong></p>
            <p style="margin-top: 0; margin-bottom: 0;">Kartu ringkasan metrik utama ini menegaskan performa keterlibatan yang kuat. Rasio keterlibatan sebesar <strong>64,1%</strong> adalah indikator yang sangat sehat untuk sebuah portal informasi publik, menunjukkan bahwa mayoritas pengunjung tidak langsung keluar (<em>bounce</em>), melainkan melakukan eksplorasi aktif terhadap konten dan program inovasi pemuda yang ditawarkan.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Section 1: Ikhtisar Aktivitas Pengguna
    st.markdown("### 1. Ikhtisar Aktivitas Pengguna (Overview)")
    st.image(os.path.join(BASE_DIR, "assets", "media__1782157355382.png"), caption="Tren Pengguna Aktif, Sesi, dan Waktu Keterlibatan", width='stretch')
    st.markdown("""
    <div class="explanation-card">
        <h4 style="color: #00F2FE; margin-top: 0; margin-bottom: 12px; font-weight: 700;">Tren Pengguna Aktif, Sesi, dan Waktu Keterlibatan</h4>
        <div style="font-size: 0.92rem; line-height: 1.6; color: #E2E8F0;">
            <p style="margin-bottom: 8px;"><strong>Indikator Utama:</strong></p>
            <ul style="margin-top: 0; margin-bottom: 15px; padding-left: 20px;">
                <li><strong>Pengguna Aktif (Active Users)</strong>: 15.000 <span style="color: #EF4444;">(turun 53,0%)</span></li>
                <li><strong>Jumlah Peristiwa (Event Count)</strong>: 282.000 <span style="color: #EF4444;">(turun 52,3%)</span></li>
                <li><strong>Sesi (Sessions)</strong>: 33.000 <span style="color: #EF4444;">(turun 52,7%)</span></li>
                <li><strong>Rata-Rata Waktu Keterlibatan</strong>: 4 menit 37 detik <span style="color: #F59E0B;">(turun tipis 2,5%)</span></li>
            </ul>
            <p style="margin-bottom: 8px;"><strong>Analisis &amp; Penjelasan:</strong></p>
            <p style="margin-top: 0; margin-bottom: 10px;">Grafik menunjukkan tren penurunan volume lalu lintas pengguna yang cukup tajam (~53%) pada tahun berjalan (Januari - Juni 2026) dibandingkan dengan periode sebelumnya. Puncak aktivitas lalu lintas tertinggi pada periode sebelumnya terjadi sekitar pertengahan bulan Mei.</p>
            <p style="margin-top: 0; margin-bottom: 0;">Meskipun volume sesi dan pengguna aktif menurun drastis, durasi rata-rata pengguna berinteraksi di platform tetap stabil di angka <strong>4 menit 37 detik</strong> (hanya berkurang 2,5%). Hal ini mengindikasikan bahwa kualitas konten platform tetap tinggi dan berhasil mempertahankan keterlibatan pengguna yang datang berkunjung secara berkualitas.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
        
    st.markdown("---")
    
    # Section 2: Akuisisi Pengguna Baru
    st.markdown("### 2. Akuisisi Pengguna Baru Berdasarkan Saluran")
    st.image(os.path.join(BASE_DIR, "assets", "media__1782157437477.png"), caption="Pengguna Baru Berdasarkan Default Channel Group", width='stretch')
    st.markdown("""
    <div class="explanation-card">
        <h4 style="color: #00F2FE; margin-top: 0; margin-bottom: 12px; font-weight: 700;">Saluran Masuk Pendaftaran Pengguna Baru</h4>
        <div style="font-size: 0.92rem; line-height: 1.6; color: #E2E8F0;">
            <p style="margin-bottom: 8px;"><strong>Saluran Akuisisi Teratas:</strong></p>
            <ul style="margin-top: 0; margin-bottom: 15px; padding-left: 20px;">
                <li><strong>Direct (Langsung)</strong>: ~8.000 pengguna baru pada tahun berjalan (turun dari ~21.000)</li>
                <li><strong>Organic Search (Pencarian Organik)</strong>: ~3.800 pengguna baru pada tahun berjalan (turun dari ~6.500)</li>
                <li><strong>Organic Social (Media Sosial)</strong>: ~1.800 pengguna baru pada tahun berjalan (turun dari ~4.800)</li>
                <li><strong>Referral, Unassigned, &amp; AI Assistant</strong>: Jumlah kecil di bawah 150 pendaftar</li>
            </ul>
            <p style="margin-bottom: 8px;"><strong>Analisis &amp; Penjelasan:</strong></p>
            <p style="margin-top: 0; margin-bottom: 10px;">Sebagian besar pengunjung baru menemukan platform secara langsung (<em>Direct</em>), yang menunjukkan bahwa kesadaran merek (<em>brand awareness</em>) platform Inovasi Pemuda Jawa Barat cukup kuat, atau mereka mengakses melalui tautan langsung dari program sosialisasi resmi.</p>
            <p style="margin-top: 0; margin-bottom: 0;">Saluran pencarian organik (<em>Organic Search</em>) dan media sosial (<em>Organic Social</em>) merupakan kontributor utama berikutnya. Penurunan pendaftaran baru terlihat merata di seluruh saluran utama, selaras dengan tren penurunan traffic global. Munculnya rujukan dari <em>AI Assistant</em> menunjukkan platform mulai dirujuk oleh mesin pencari bertenaga kecerdasan buatan.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
        
    st.markdown("---")
    
    # Section 3: Pengguna Aktif Berdasarkan Negara
    st.markdown("### 3. Pengguna Aktif Berdasarkan Negara Asal")
    st.image(os.path.join(BASE_DIR, "assets", "media__1782157451658.png"), caption="Peta Geografis dan Tabel Pengguna per Negara Asal", width='stretch')
    st.markdown("""
    <div class="explanation-card">
        <h4 style="color: #00F2FE; margin-top: 0; margin-bottom: 12px; font-weight: 700;">Distribusi Demografi Berdasarkan Negara Asal</h4>
        <div style="font-size: 0.92rem; line-height: 1.6; color: #E2E8F0;">
            <p style="margin-bottom: 8px;"><strong>Daftar 7 Negara Asal Teratas:</strong></p>
            <ol style="margin-top: 0; margin-bottom: 15px; padding-left: 20px;">
                <li><strong>Indonesia</strong>: 15.000 pengguna aktif <span style="color: #EF4444;">(turun 52,9%)</span></li>
                <li><strong>Singapura</strong>: 24 pengguna aktif <span style="color: #EF4444;">(turun 4,0%)</span></li>
                <li><strong>Amerika Serikat</strong>: 20 pengguna aktif <span style="color: #EF4444;">(turun 92,2%)</span></li>
                <li><strong>Australia</strong>: 19 pengguna aktif <span style="color: #10B981; font-weight: 600;">(naik signifikan +137,5%)</span></li>
                <li><strong>Kanada</strong>: 3 pengguna aktif (stabil 0,0%)</li>
                <li><strong>Belanda</strong>: 2 pengguna aktif</li>
                <li><strong>Mesir</strong>: 1 pengguna aktif</li>
            </ol>
            <p style="margin-bottom: 8px;"><strong>Analisis &amp; Penjelasan:</strong></p>
            <p style="margin-top: 0; margin-bottom: 10px;">Pengguna aktif platform didominasi secara mutlak oleh pengunjung dari <strong>Indonesia</strong> (15.000 pengguna), sangat selaras dengan sasaran geografis program ini.</p>
            <p style="margin-top: 0; margin-bottom: 0;">Akses dari mancanegara seperti Singapura, Amerika Serikat, dan Australia membuktikan adanya keterpaparan platform secara internasional. Peningkatan traffic tertinggi dicatatkan oleh pengunjung dari Australia yang melonjak tumbuh sebesar <strong>+137,5%</strong>, mengindikasikan ketertarikan atau jangkauan promosi yang meluas ke benua tersebut.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
        
    st.markdown("---")
    
    # Section 4: Pengguna Aktif Berdasarkan Kota Asal
    st.markdown("### 4. Pengguna Aktif Berdasarkan Kota Asal")
    st.image(os.path.join(BASE_DIR, "assets", "media__1782157729878.png"), caption="Daftar Kontribusi Pengguna Aktif per Kota Asal", width='stretch')
    st.markdown("""
    <div class="explanation-card">
        <h4 style="color: #00F2FE; margin-top: 0; margin-bottom: 12px; font-weight: 700;">Distribusi Kota Asal Pengunjung Teraktif</h4>
        <div style="font-size: 0.92rem; line-height: 1.6; color: #E2E8F0;">
            <p style="margin-bottom: 8px;"><strong>7 Kota Asal Teratas:</strong></p>
            <ol style="margin-top: 0; margin-bottom: 15px; padding-left: 20px;">
                <li><strong>Bandung</strong>: 5.800 pengguna aktif (Kontributor terbesar)</li>
                <li><strong>Jakarta</strong>: 3.300 pengguna aktif (Kontributor sekunder di luar Jabar)</li>
                <li><strong>Depok</strong>: 740 pengguna aktif</li>
                <li><strong>Semarang</strong>: 681 pengguna aktif</li>
                <li><strong>Tasikmalaya</strong>: 629 pengguna aktif</li>
                <li><strong>Cirebon</strong>: 545 pengguna aktif</li>
                <li><strong>Medan</strong>: 416 pengguna aktif</li>
            </ol>
            <p style="margin-bottom: 8px;"><strong>Analisis &amp; Penjelasan:</strong></p>
            <p style="margin-top: 0; margin-bottom: 10px;">Kota <strong>Bandung</strong> memimpin secara dominan dengan kontribusi sebesar <strong>5.800 pengguna aktif</strong>, diikuti oleh <strong>Jakarta</strong> dengan <strong>3.300 pengguna aktif</strong>. Dominasi Bandung sangat logis mengingat statusnya sebagai ibu kota Provinsi Jawa Barat sekaligus pusat kegiatan komunitas pemuda dan perguruan tinggi yang masif.</p>
            <p style="margin-top: 0; margin-bottom: 0;">Kehadiran kota Jakarta di peringkat kedua, serta kota Semarang dan Medan, menunjukkan jangkauan platform yang meluas ke kota-kota metropolitan utama di tingkat nasional. Di wilayah internal Jawa Barat, kota <strong>Depok</strong>, <strong>Tasikmalaya</strong>, dan <strong>Cirebon</strong> tampil sebagai pusat konsentrasi pemuda teraktif yang mengakses platform inovasi ini.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
        
    st.markdown("---")
    
    # Section 5: Sesi Keterlibatan Berdasarkan Saluran Sesi
    st.markdown("### 5. Sesi Keterlibatan Berdasarkan Saluran Sesi")
    st.image(os.path.join(BASE_DIR, "assets", "media__1782157476611.png"), caption="Jumlah Sesi Terlibat Berdasarkan Saluran Pengunjung", width='stretch')
    st.markdown("""
    <div class="explanation-card">
        <h4 style="color: #00F2FE; margin-top: 0; margin-bottom: 12px; font-weight: 700;">Sesi Keterlibatan Berdasarkan Saluran Masuk Sesi</h4>
        <div style="font-size: 0.92rem; line-height: 1.6; color: #E2E8F0;">
            <p style="margin-bottom: 8px;"><strong>Sesi Keterlibatan Teratas:</strong></p>
            <ul style="margin-top: 0; margin-bottom: 15px; padding-left: 20px;">
                <li><strong>Direct (Langsung)</strong>: 12.000 sesi keterlibatan <span style="color: #EF4444;">(turun 56,5%)</span></li>
                <li><strong>Organic Search (Pencarian Organik)</strong>: 7.500 sesi keterlibatan <span style="color: #EF4444;">(turun 38,3%)</span></li>
                <li><strong>Organic Social (Media Sosial)</strong>: 2.200 sesi keterlibatan <span style="color: #EF4444;">(turun 56,4%)</span></li>
                <li><strong>Referral</strong>: 40 sesi keterlibatan <span style="color: #EF4444;">(turun 57,4%)</span></li>
                <li><strong>Unassigned</strong>: 14 sesi keterlibatan <span style="color: #10B981; font-weight: 600;">(meningkat +75,0%)</span></li>
                <li><strong>AI Assistant</strong>: 7 sesi keterlibatan</li>
            </ul>
            <p style="margin-bottom: 8px;"><strong>Analisis &amp; Penjelasan:</strong></p>
            <p style="margin-top: 0; margin-bottom: 10px;">Sesi keterlibatan (<em>Engaged Sessions</em>) mengukur interaksi bermakna di mana pengunjung membuka halaman selama lebih dari 10 detik atau membuka lebih dari 2 halaman secara aktif.</p>
            <p style="margin-top: 0; margin-bottom: 0;">            Traffic langsung (<em>Direct</em>) memimpin interaksi aktif dengan 12.000 sesi terlibat, disusul pencarian organik (<em>Organic Search</em>) sebesar 7.500 sesi terlibat. Menariknya, tingkat penurunan keterlibatan dari pencarian organik (-38,3%) jauh lebih rendah dibandingkan saluran langsung (-56,5%). Ini menunjukkan bahwa pengunjung yang datang dari pencarian organik memiliki minat pencarian spesifik yang tinggi, sehingga interaksi mereka di dalam platform cenderung lebih berkualitas dan lebih stabil.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ================= PAGE 5: ANALISIS INSTAGRAM =================
elif page == "Analisis Instagram":
    st.markdown('<h1 class="gradient-text">Analisis Media Sosial Instagram</h1>', unsafe_allow_html=True)
    st.markdown('<p class="gradient-text-sub">Analisis data performa akun Instagram resmi Pemuda Jabar, jangkauan pemirsa, keterlibatan interaksi, dan aktivitas kunjungan profil.</p>', unsafe_allow_html=True)
    
    # Section 1: Jangkauan & Penayangan Akun (Views)
    st.markdown("### 1. Jangkauan & Penayangan Akun (Views)")
    st.image(os.path.join(BASE_DIR, "assets", "media__1782157870183.png"), caption="Ikhtisar Penayangan Akun dan Jenis Konten Terpopuler", width='stretch')
    st.markdown("""
    <div class="explanation-card">
        <h4 style="color: #00F2FE; margin-top: 0; margin-bottom: 12px; font-weight: 700;">Analisis Jangkauan &amp; Penayangan Konten</h4>
        <div style="font-size: 0.92rem; line-height: 1.6; color: #E2E8F0;">
            <p style="margin-bottom: 8px;"><strong>Indikator Utama Penayangan:</strong></p>
            <ul style="margin-top: 0; margin-bottom: 15px; padding-left: 20px;">
                <li><strong>Total Penayangan (Views)</strong>: 1.100.030 penayangan secara keseluruhan.</li>
                <li><strong>Akun Terjangkau (Accounts Reached)</strong>: 222.676 akun unik berhasil dijangkau.</li>
                <li><strong>Distribusi Penonton</strong>: 53.7% merupakan <em>Followers</em> (pengikut) dan 46.3% merupakan <em>Non-followers</em> (bukan pengikut).</li>
                <li><strong>Penayangan Berdasarkan Tipe Konten</strong>: Didominasi secara mutlak oleh <strong>Stories (67,3%)</strong>, diikuti oleh <strong>Posts/Feeds (27,5%)</strong>, dan <strong>Reels (5,3%)</strong>.</li>
            </ul>
            <p style="margin-bottom: 8px;"><strong>Konten Terpopuler Berdasarkan Penayangan:</strong></p>
            <ol style="margin-top: 0; margin-bottom: 15px; padding-left: 20px;">
                <li><strong>Sertifikasi BNSP Data Analyst</strong>: 253K penayangan (Rilis 1 April)</li>
                <li><strong>Sertifikasi BNSP Graphic Design</strong>: 145K penayangan (Rilis 23 Mei)</li>
                <li><strong>Edukasi "Saatnya Gali Potensi Diri"</strong>: 39.4K penayangan (Rilis 15 April)</li>
                <li><strong>Program Peningkatan Kapasitas Kepemudaan</strong>: 31K penayangan (Rilis 8 April)</li>
                <li><strong>Youth Creative Expo!</strong>: 28.4K penayangan (Rilis 31 Maret)</li>
            </ol>
            <p style="margin-bottom: 8px;"><strong>Analisis &amp; Penjelasan:</strong></p>
            <p style="margin-top: 0; margin-bottom: 10px;">Platform Instagram berhasil mencatatkan impresi luar biasa dengan lebih dari <strong>1,1 juta penayangan</strong> dan menjangkau <strong>222 ribu lebih akun</strong>. Kontribusi pemirsa non-pengikut yang hampir menyentuh setengah bagian (46,3%) membuktikan bahwa konten platform menyebar secara viral di luar lingkaran pengikut inti melalui eksplorasi hashtag, share, atau rekomendasi algoritma.</p>
            <p style="margin-top: 0; margin-bottom: 0;">Secara format, <strong>Instagram Stories</strong> menjadi media komunikasi utama yang paling sering dilihat oleh pemirsa (67,3%), yang menunjukkan pemirsa sangat aktif memantau pembaruan harian secara real-time. Informasi mengenai program sertifikasi keahlian BNSP (terutama <em>Data Analyst</em> dan <em>Graphic Design</em>) mencatatkan penayangan tertinggi, menegaskan tingginya minat pemuda Jawa Barat terhadap program sertifikasi kompetensi gratis.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Section 2: Interaksi Akun & Keterlibatan (Interactions)
    st.markdown("### 2. Interaksi Akun & Keterlibatan (Interactions)")
    st.image(os.path.join(BASE_DIR, "assets", "media__1782157880808.png"), caption="Ikhtisar Interaksi Konten dan Keterlibatan Akun", width='stretch')
    st.markdown("""
    <div class="explanation-card">
        <h4 style="color: #00F2FE; margin-top: 0; margin-bottom: 12px; font-weight: 700;">Analisis Interaksi &amp; Keterlibatan Akun</h4>
        <div style="font-size: 0.92rem; line-height: 1.6; color: #E2E8F0;">
            <p style="margin-bottom: 8px;"><strong>Indikator Utama Interaksi:</strong></p>
            <ul style="margin-top: 0; margin-bottom: 15px; padding-left: 20px;">
                <li><strong>Total Interaksi (Interactions)</strong>: 33.667 tindakan interaksi (likes, comments, shares, saves).</li>
                <li><strong>Akun Terlibat (Accounts Engaged)</strong>: 13.678 akun unik aktif berinteraksi dengan konten.</li>
                <li><strong>Distribusi Interaksi</strong>: Didominasi oleh <em>Followers</em> (60.8%) dibandingkan <em>Non-followers</em> (39.2%).</li>
                <li><strong>Interaksi Berdasarkan Tipe Konten</strong>: <strong>Posts/Feeds (95,9%)</strong> mendominasi secara mutlak, jauh melampaui Stories (2,5%) dan Reels (1,6%).</li>
            </ul>
            <p style="margin-bottom: 8px;"><strong>Konten Terpopuler Berdasarkan Interaksi:</strong></p>
            <ol style="margin-top: 0; margin-bottom: 15px; padding-left: 20px;">
                <li><strong>Sertifikasi BNSP Data Analyst</strong>: 10.1K tindakan interaksi (likes, komentar, share, save)</li>
                <li><strong>Sertifikasi BNSP Graphic Design</strong>: 5.6K tindakan interaksi</li>
                <li><strong>Edukasi "Saatnya Gali Potensi Diri"</strong>: 1K tindakan interaksi</li>
                <li><strong>Youth Creative Expo!</strong>: 915 tindakan interaksi</li>
                <li><strong>Rapat Koordinasi Kepemudaan Jabar 2026</strong>: 542 tindakan interaksi</li>
            </ol>
            <p style="margin-bottom: 8px;"><strong>Analisis &amp; Penjelasan:</strong></p>
            <p style="margin-top: 0; margin-bottom: 10px;">Meskipun Stories memimpin dalam jumlah penayangan (views), <strong>Posts/Feeds</strong> adalah raja dalam menghasilkan interaksi riil (95,9%). Hal ini disebabkan postingan feed bersifat permanen dan memiliki tombol interaksi langsung yang lebih mudah diakses oleh audiens untuk memberikan <em>like</em>, berkomentar, membagikan ulang (<em>share</em>), atau menyimpan konten sebagai referensi (<em>save</em>).</p>
            <p style="margin-top: 0; margin-bottom: 0;">Konten promosi <strong>Sertifikasi BNSP Data Analyst</strong> kembali memimpin dengan <strong>10,1 ribu tindakan interaksi</strong>, diikuti oleh Graphic Design dengan <strong>5,6 ribu</strong>. Angka interaksi yang tinggi ini menunjukkan audiens tidak sekadar melihat iklan tersebut secara pasif, tetapi secara aktif menyebarkannya (melalui share) dan menyimpannya (melalui save) sebagai persiapan pendaftaran.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Section 3: Aktivitas Profil & Waktu Teraktif Pengikut (Profile & Followers)
    st.markdown("### 3. Aktivitas Profil & Waktu Teraktif Pengikut (Profile & Followers)")
    st.image(os.path.join(BASE_DIR, "assets", "media__1782157895806.png"), caption="Aktivitas Profil Pengunjung dan Pola Waktu Aktif Pengikut", width='stretch')
    st.markdown("""
    <div class="explanation-card">
        <h4 style="color: #00F2FE; margin-top: 0; margin-bottom: 12px; font-weight: 700;">Analisis Aktivitas Profil &amp; Waktu Teraktif Pengikut</h4>
        <div style="font-size: 0.92rem; line-height: 1.6; color: #E2E8F0;">
            <p style="margin-bottom: 8px;"><strong>Aktivitas Profil &amp; Pengikut:</strong></p>
            <ul style="margin-top: 0; margin-bottom: 15px; padding-left: 20px;">
                <li><strong>Total Pengikut (Followers)</strong>: 17.798 pengikut terdaftar di akun.</li>
                <li><strong>Aktivitas Halaman Profil</strong>: 22.350 total tindakan, terdiri atas <strong>21.073 kunjungan profil</strong> dan <strong>1.277 klik tautan eksternal (link in bio)</strong>.</li>
            </ul>
            <p style="margin-bottom: 8px;"><strong>Pola Waktu Teraktif Pengikut (Hari Senin):</strong></p>
            <ul style="margin-top: 0; margin-bottom: 15px; padding-left: 20px;">
                <li><strong>Puncak Aktivitas Teraktif</strong>: Pukul <strong>03.00 Dini Hari (8.246 pengikut aktif)</strong>, disusul pukul <strong>06.00 Pagi (7.466)</strong> dan pukul <strong>21.00 Malam (7.230)</strong>.</li>
                <li><strong>Titik Aktivitas Terendah</strong>: Pukul <strong>12.00 Siang (1.800 pengikut aktif)</strong> dan pukul <strong>09.00 Pagi (3.521)</strong>.</li>
            </ul>
            <p style="margin-bottom: 8px;"><strong>Analisis &amp; Penjelasan:</strong></p>
            <p style="margin-top: 0; margin-bottom: 10px;">Kunjungan profil yang sangat tinggi (21 ribu+) menunjukkan rasa ingin tahu audiens yang besar untuk melihat profil lengkap portal setelah berinteraksi dengan salah satu postingan di feed mereka. Konversi ke klik tautan eksternal (link bio) sebesar <strong>1.277 kali klik</strong> membuktikan keberhasilan platform dalam mengarahkan lalu lintas media sosial menuju tautan pendaftaran website utama.</p>
            <p style="margin-top: 0; margin-bottom: 0;">Pola waktu aktif pengikut menunjukkan tren yang unik dan spesifik untuk kelompok usia pemuda produktif. Puncak aktivitas tinggi terdeteksi di waktu dini hari hingga pagi (pukul 03.00 - 06.00) serta malam hari (pukul 21.00 - 00.00). Sebaliknya, aktivitas turun drastis di jam kerja/kuliah siang hari (pukul 09.00 - 12.00). Rekomendasi strategis waktu publikasi konten adalah dilakukan di malam hari pukul 20.00 atau dini hari pukul 05.00 pagi untuk memaksimalkan eksposur awal konten oleh algoritma Instagram.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
