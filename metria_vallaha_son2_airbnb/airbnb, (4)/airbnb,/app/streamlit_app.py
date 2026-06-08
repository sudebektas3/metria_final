from pathlib import Path
import base64

import joblib
import pandas as pd
import plotly.express as px
import streamlit as st
import folium
from folium import plugins
from streamlit_folium import st_folium

st.set_page_config(page_title="Metria New York AİRBNB Segmentasyonu", layout="wide")

ROOT_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = ROOT_DIR / "data" / "raw" / "AB_NYC_2019.csv"
MODEL_PATH = ROOT_DIR / "models" / "best_model.joblib"
PIPELINE_PATH = ROOT_DIR / "models" / "pipeline.joblib"


def _toggle_theme():
	st.session_state.theme = "dark" if st.session_state.theme == "light" else "light"


def _theme_css(theme: str) -> str:
	if theme == "dark":
		bg = "#040920"  # RAL 5022
		card = "#161d2b"
		text = "#e9efff"
		accent = "#22c55e"
	else:
		bg = "#ffffff"  # Light mod icin beyaz
		card = "#f3f5f9"
		text = "#0f172a"
		accent = "#0f766e"

	return f"""
	<style>
	  /* Arka plani her yede zorlamak icin ekstra seciciler */
	  .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{
		background: {bg} !important;
		background-color: {bg} !important;
	  }}
	  .stApp {{
		color: {text} !important;
	  }}
	  .stMarkdown, .stText, p, h1, h2, h3, h4, h5, h6 {{
		color: {text} !important;
	  }}
	  .title-box {{
		background: {card};
		border: 1px solid rgba(120, 120, 120, 0.2);
		border-left: 4px solid {accent};
		border-radius: 12px;
		padding: 1rem;
		margin-bottom: 1rem;
	  }}	  /* Toggle butonu çerçevesi (Light modda belirgin olması için) */
	  div[data-testid="stCheckbox"] {{
		border: 1px solid rgba(120, 120, 120, 0.5);
		border-radius: 10px;
		padding: 2px 10px;
		background: {card};
	  }}
	  /* Özellik seçimi yerleri rengi */
	  div[data-testid="stSelectbox"] > div[data-baseweb="select"] > div {{
		background-color: #decc92 !important;
		color: #000000 !important;
	  }}
	  /* İçindeki metin rengi (siyah olarak ayarlanıyor) */
	  div[data-testid="stSelectbox"] > div[data-baseweb="select"] > div * {{
	  	color: #000000 !important;
	  }}
	  div[data-testid="stSelectbox"] label p {{
		color: #decc92 !important;
	  }}
	  /* MEtrik Kartları Özelleştirmesi */
	  div[data-testid="metric-container"] {{
		background-color: #1e1e24 !important;
		border: 1px solid rgba(212, 175, 55, 0.4) !important;
		border-radius: 8px !important;
		padding: 10px 15px !important;
		box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3) !important;
	  }}
	  div[data-testid="metric-container"] > div > div > div > div {{
		background: linear-gradient(to right, #D4AF37, #F3E5AB) !important;
		-webkit-background-clip: text !important;
		-webkit-text-fill-color: transparent !important;
		font-weight: bold !important;
	  }}
	  /* Yatay ayırıcı standart hr elementi değişimi */
	  hr {{
		border: none !important;
		height: 2px !important;
		background: linear-gradient(to right, transparent, rgba(212, 175, 55, 0.6), transparent) !important;
		margin: 20px 0 !important;
	  }}

      /* Arka planda akan gümüş anahtarlar efekti */
      .key-container {{
          position: fixed;
          top: -50px;
          left: 0;
          width: 100%;
          height: 100vh;
          pointer-events: none;
          z-index: 0;
          overflow: hidden;
      }}
      .falling-key {{
          position: absolute;
          top: -10%;
          color: #C0C0C0; /* Gümüş Rengi */
          font-size: 1.5rem;
          opacity: 0.8;
          text-shadow: 0 0 10px rgba(192, 192, 192, 0.8), 0 0 20px rgba(255, 255, 255, 0.6);
          animation: fall linear infinite;
      }}
      @keyframes fall {{
          0% {{ transform: translateY(-10vh) rotate(0deg) scale(1); opacity: 0; }}
          10% {{ opacity: 0.8; transform: translateY(0vh) rotate(36deg) scale(1.1); text-shadow: 0 0 15px #ffffff, 0 0 30px #C0C0C0; }}
          50% {{ transform: translateY(50vh) rotate(180deg) scale(1); text-shadow: 0 0 10px rgba(192,192,192,0.8), 0 0 20px rgba(255,255,255,0.6); }}
          90% {{ opacity: 0.8; transform: translateY(90vh) rotate(324deg) scale(1.1); text-shadow: 0 0 15px #ffffff, 0 0 30px #C0C0C0; }}
          100% {{ transform: translateY(110vh) rotate(360deg) scale(1); opacity: 0; }}
      }}
      
	</style>
	"""

def _keys_animation_html() -> str:
    # 20 adet rastgele düşen gümüş anahtar emojisi/ikonu
    import random
    keys_html = '<div class="key-container">'
    for i in range(20):
        left = random.randint(0, 100)
        delay = random.uniform(0, 10)
        duration = random.uniform(5, 15)
        size = random.uniform(0.8, 1.8)
        keys_html += f'<div class="falling-key" style="left: {left}%; animation-delay: {delay}s; animation-duration: {duration}s; font-size: {size}rem;">🗝️</div>'
    keys_html += '</div>'
    return keys_html

@st.cache_data(show_spinner=False)
def load_dataset(path: Path) -> pd.DataFrame:
	return pd.read_csv(path)


@st.cache_resource(show_spinner=False)
def load_model(path: Path):
	return joblib.load(path)


def _safe_load_joblib(path: Path):
	if not path.exists():
		return None, f"Dosya bulunamadi: {path.name}"
	if path.stat().st_size == 0:
		return None, f"Dosya bos: {path.name}"
	try:
		return load_model(path), None
	except Exception as exc:
		return None, f"Yukleme hatasi ({path.name}): {exc}"


if "theme" not in st.session_state:
	st.session_state.theme = "dark"

st.markdown(_theme_css(st.session_state.theme), unsafe_allow_html=True)

try:
	df = load_dataset(DATASET_PATH)
except Exception as exc:
	st.error(f"Veri seti yuklenemedi: {exc}")
	st.stop()

pipeline, pipeline_error = _safe_load_joblib(PIPELINE_PATH)
model, model_error = _safe_load_joblib(MODEL_PATH)

model_status = "Hazir" if model is not None else (model_error or "Yok")
pipeline_status = "Hazir" if pipeline is not None else (pipeline_error or "Yok")

# Scikit-learn versiyon uyumsuzlugunu engellemek icin ufak bir yama (SimpleImputer '_fill_dtype' hatasi)
if pipeline is not None and hasattr(pipeline, "named_steps") and "imputer" in pipeline.named_steps:
	if not hasattr(pipeline.named_steps["imputer"], "_fill_dtype"):
		pipeline.named_steps["imputer"]._fill_dtype = type(1.0)

# 1. Kullanıcı rolünü hafızada tutmak için Session State başlatma
if 'user_role' not in st.session_state:
    st.session_state.user_role = None

# 2. Karşılama / Yönlendirme Ekranı
if st.session_state.user_role is None:
    # Arka planda akan gümüş anahtarlar animasyonunu SADECE bu ekranda(ilk sayfada) göster:
    st.markdown(_keys_animation_html(), unsafe_allow_html=True)

    # Karşılama ekranında sağ üstte dark mode toggle'ı gösterelim
    col_empty, col_theme = st.columns([8.5, 1.5])
    with col_theme:
        mode_label = "🌙 Dark Mod" if st.session_state.theme == "dark" else "☀️ Light Mod"
        st.toggle(mode_label, value=(st.session_state.theme == "dark"), on_change=_toggle_theme, key="theme_toggle_welcome")
        
    st.markdown("<h2 style='text-align: center;'>Metria'ya Hoş Geldiniz</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'>Lütfen size uygun olan arayüzü seçin.</p>", unsafe_allow_html=True)
    
    st.write("") # Biraz boşluk
    
    # Karşılama ekranındaki Butonlar için Özel CSS Enjeksiyonu
    st.markdown("""
        <style>
        div[data-testid="stButton"] > button {
            border: 1px solid #D4AF37 !important;
            background-color: transparent !important;
            border-radius: 8px !important;
            transition: all 0.3s ease-in-out !important;
        }
        /* İçindeki elementlerin geçiş efekti */
        div[data-testid="stButton"] > button p {
            transition: all 0.3s ease-in-out !important;
        }
        div[data-testid="stButton"] > button:hover {
            transform: translateY(-3px) !important;
            box-shadow: 0 6px 16px rgba(212, 175, 55, 0.4) !important;
            background-color: #D4AF37 !important;
            border-color: #D4AF37 !important;
        }
        /* Zıt renk (koyu) metin tonuna geçiş */
        div[data-testid="stButton"] > button:hover p {
            color: #040920 !important;
            font-weight: 600 !important;
        }
        /* Görsel/Kart Ayarları - Container Genişliği İçin Flexbox İptal Edildi */
        div[data-testid="stImage"] {
            margin-bottom: 20px !important;
            padding: 10px !important;
        }
        /* Premium 3D Efekt İllüzyonu ve Büyük Seçim Kartı Efekti */
        div[data-testid="stImage"] img {
            border-radius: 12px;
            transition: all 0.3s ease-in-out !important;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4) !important;
            object-fit: cover !important;
        }
        div[data-testid="stImage"] img:hover {
            transform: scale(1.03) !important;
            box-shadow: 0 12px 28px rgba(212, 175, 55, 0.6) !important;
        }
        </style>
    """, unsafe_allow_html=True)
    
    from PIL import Image, ImageOps
    
    # Görsel Dosya Yolları
    img_kiraci_path = str(ROOT_DIR / "intros" / "kiraci.png.png")
    img_evsahibi_path = str(ROOT_DIR / "intros" / "evsahibi.png.png")
    
    # İki görseli en boy oranı bozulmadan tam uyumlu kırpmak için hedef boyut:
    hedef_boyut = (800, 450) # 16:9 Formatta genişlik ve yükseklik (px)

    # Ekranı 2 eşit kolona bölüyoruz
    col1, col2 = st.columns(2)
    
    with col1:
        # Kiracı Seçim Kartı
        kiraci_img = Image.open(img_kiraci_path)
        kiraci_img = ImageOps.fit(kiraci_img, hedef_boyut, method=Image.LANCZOS)
        st.image(kiraci_img, use_container_width=True)
        
        if st.button("🔍 Kiralayacak Kişi (Kiracı)", use_container_width=True):
            st.session_state.user_role = "kiraci"
            st.rerun()
            
    with col2:
        # Ev Sahibi Seçim Kartı
        evsahibi_img = Image.open(img_evsahibi_path)
        evsahibi_img = ImageOps.fit(evsahibi_img, hedef_boyut, method=Image.LANCZOS)
        st.image(evsahibi_img, use_container_width=True)
            
        if st.button("🏠 Kiraya Verecek Kişi (Ev Sahibi)", use_container_width=True):
            st.session_state.user_role = "ev_sahibi"
            st.rerun()

    st.stop() # Rol seçilmeden aşağıyı gösterme

# 4. Ev Sahibi Arayüzü
if st.session_state.user_role == "ev_sahibi":
    col_empty, col_theme = st.columns([8.5, 1.5])
    with col_theme:
        mode_label = "🌙 Dark Mod" if st.session_state.theme == "dark" else "☀️ Light Mod"
        st.toggle(mode_label, value=(st.session_state.theme == "dark"), on_change=_toggle_theme, key="theme_toggle_ev_sahibi")

    st.title("Yatırımcı / Ev Sahibi Karar Destek Ekranı")
    st.info("Bu panelde NYC genelinde yatırım potansiyeline sahip bölgeleri makine öğrenmesi çıktıları (kârlılık ve konaklama süreleri üzerinden) inceleyebilirsiniz.")
    
    if st.button("← Ana Ekrana Dön", key="back_from_host_top"):
        st.session_state.user_role = None
        st.rerun()
    
    # 1. Kâr ve Konaklama Süresi Proxy Hesaplamaları
    df_host = df.copy()
    # Kâr Marjı Proxy (Tahmini Yıllık Brüt Gelir) = gecelik fiyat * tahmini dolu gün sayısı (365 - yıl içindeki müsaitlik)
    df_host["tahmini_kar"] = df_host["price"] * (365 - df_host["availability_365"])
    
    # 2. İlçe bazlı metrik gruplaması
    borough_stats = df_host.groupby("neighbourhood_group").agg(
        ortalama_kar=("tahmini_kar", "mean"),
        ortalama_konaklama=("minimum_nights", "mean")
    ).reset_index()
    
    st.markdown("### 🗺️ NYC İlçe Bazlı Kârlılık ve Konaklama Haritası")
    
    # Hangi metriğe göre boyama yapılacağı işlemi için kullanıcı seçimi
    map_metric = st.radio("Haritada Gösterilecek Segmentasyon Metriğini Seçin:", ["Kârlılık (Tahmini Yıllık Gelir)", "Ortalama Konaklama Süresi"], horizontal=True)
    
    vis_target = "ortalama_kar" if "Kârlılık" in map_metric else "ortalama_konaklama"
    # İsteğe uygun renk paletleri: Kârlılık için YlOrRd, Konaklama için Viridis seçiliyor
    chp_color = "YlOrRd" if "Kârlılık" in map_metric else "YlGnBu" # Folium'un dahili Viridis karşılığı olarak YlGnBu daha stabildir fakat grafikte Viridis kullanacağız
    legend_name = "Ortalama Kâr ($)" if "Kârlılık" in map_metric else "Ortalama Gece"
    
    # 3. NYC Mahalle sınırları GeoJSON kaynağı
    nyc_geo = "https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/new-york-city-boroughs.geojson"
    
    # 4. Folium Choropleth Haritası Oluşturma
    m_host = folium.Map(location=[40.7128, -74.0060], zoom_start=10, tiles="cartodbpositron")
    
    folium.Choropleth(
        geo_data=nyc_geo,
        name="choropleth",
        data=borough_stats,
        columns=["neighbourhood_group", vis_target],
        key_on="feature.properties.name",
        fill_color=chp_color,
        fill_opacity=0.7,
        line_opacity=0.2,
        legend_name=legend_name,
    ).add_to(m_host)
    
    # Streamlit üzerinde Render
    st_folium(m_host, use_container_width=True, height=450, returned_objects=[])

    st.divider()

    # 5. Mahalle (Neighborhood) Bazlı Analiz ve Grafikler
    st.markdown("### 📊 Mahalle (Neighborhood) Bazlı Karlılık ve Doluluk")
    selected_borough = st.selectbox("Detaylı analiz için bir ilçe (borough) seçin:", borough_stats["neighbourhood_group"].tolist())
    
    if selected_borough:
        df_borough = df_host[df_host["neighbourhood_group"] == selected_borough]
        
        neigh_stats = df_borough.groupby("neighbourhood").agg(
            ortalama_kar=("tahmini_kar", "mean"),
            ortalama_konaklama=("minimum_nights", "mean"),
            ilan_sayisi=("id", "count")
        ).reset_index()
        
        # İlan sayısı 10'dan az olanları (outlier/anomalileri) eleyelim
        neigh_stats = neigh_stats[neigh_stats["ilan_sayisi"] >= 10]
        
        c1, c2 = st.columns(2)
        with c1:
            top_kar = neigh_stats.sort_values(by="ortalama_kar", ascending=False).head(15)
            # Kârlılık için Viridis renk paleti
            fig1 = px.bar(top_kar, x="neighbourhood", y="ortalama_kar", color="ortalama_kar",
                          color_continuous_scale="Viridis", 
                          title=f"En Yüksek Kârlı Mahalleler ({selected_borough})",
                          labels={"ortalama_kar": "Ortalama Kâr ($)", "neighbourhood": "Mahalle"})
            fig1.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig1, use_container_width=True)
            
        with c2:
            top_kon = neigh_stats.sort_values(by="ortalama_konaklama", ascending=False).head(15)
            # Konaklama süresi için YlOrRd renk paleti (veya tersi)
            fig2 = px.bar(top_kon, x="neighbourhood", y="ortalama_konaklama", color="ortalama_konaklama",
                          color_continuous_scale="YlOrRd", 
                          title=f"En Dolu/Uzun Konaklanan (<br>Mahalleler ({selected_borough})",
                          labels={"ortalama_konaklama": "Ortalama Gece", "neighbourhood": "Mahalle"})
            fig2.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig2, use_container_width=True)

    st.divider()

    # YENİ EKLENEN KISIM: MÜLK EKLENME FORMU VE KONUM SİMÜLASYONU
    st.markdown("### 📝 Yeni Mülk Bilgileri ve Konum Girişi")
    
    # Mahalle listelerini hazırlama
    all_boroughs = sorted(df_host["neighbourhood_group"].dropna().unique().tolist())
    all_neighborhoods = sorted(df_host["neighbourhood"].dropna().unique().tolist())

    with st.form("mulk_formu"):
        st.info("Lütfen yeni ilanınıza ait detayları girin ve hedef lokasyonunuzu haritada görün.")
        
        fc1, fc2, fc3 = st.columns(3)
        with fc1:
            isim = st.text_input("İsim Soyisim / İlan Adı", placeholder="Örn: Metropol Suit")
            ilce = st.selectbox("İlçe (Borough)", all_boroughs)
            mahalle = st.selectbox("Mahalle (Neighborhood)", all_neighborhoods)
        with fc2:
            sokak = st.text_input("Sokak", placeholder="Örn: 5th Avenue")
            kapi_no = st.text_input("Kapı No", placeholder="Örn: 142")
            kat = st.number_input("Kat", min_value=1, step=1)
        with fc3:
            daire = st.text_input("Daire", placeholder="Örn: 10B")
            oda_sayisi = st.number_input("Oda Sayısı", min_value=1, step=1)
            hedef_gun = st.number_input("Kiralayacağı Hedef Gün Sayısı", min_value=1, max_value=365, value=120)
            
        submit_mulk = st.form_submit_button("📍 Konumumu Haritada Göster", type="primary")

    if submit_mulk:
        df_mahalle = df_host[df_host["neighbourhood"] == mahalle]
        if not df_mahalle.empty:
            # Mahallenin merkezini buluyoruz
            lat = df_mahalle["latitude"].median()
            lon = df_mahalle["longitude"].median()
            
            # Haritayı mahalle lokasyonuna zoom yaparak başlatıyoruz
            m_property = folium.Map(location=[lat, lon], zoom_start=16, tiles="OpenStreetMap")
            
            # Popup içeriğini formatlama
            popup_content = f"""
            <div style='min-width: 150px;'>
                <b>🏠 İlan:</b> {isim}<br>
                <b>📌 Adres:</b> {sokak} No:{kapi_no} Kat:{kat} D:{daire}<br>
                <b>🏙️ Bölge:</b> {mahalle}, {ilce}<br>
                <b>🛏️ Oda:</b> {oda_sayisi}<br>
                <b>⏳ Hedef:</b> {hedef_gun} Gün
            </div>
            """
            
            # Kırmızı ev ikonlu Marker (İşaretçi)
            folium.Marker(
                location=[lat, lon],
                popup=folium.Popup(popup_content, max_width=300),
                icon=folium.Icon(color="red", icon="home", prefix="fa")
            ).add_to(m_property)
            
            st.success(f"{mahalle} ({ilce}) verileri baz alınarak mülkünüzün konumu başarıyla işaretlendi!")
            st_folium(m_property, use_container_width=True, height=450, returned_objects=[])

            # --- YENİ EKLENEN KISIM: AKILLI YATIRIM ÖZETİ ---
            st.divider()
            st.markdown("### 💡 Metria Akıllı Yatırım Özeti")
            
            # Girilen özelliklere benzer evleri bulma (Aynı ilçe, aynı mahalle ve müsaitlik mantığıyla)
            # Fiyat ve müsaitlik açısından mahalledeki diğer ilanların dağılımı:
            similar_listings = df_mahalle.copy()
            
            if len(similar_listings) > 0:
                # Olası en iyi fiyatı (üst çeyreklik veya medyan) hesapla
                optimal_daily_price = similar_listings['price'].median() * 1.15  # %15 rekabet payı/iyileştirme
                
                # Olası doluluk (Yıldaki müsait olmayan gün sayısının medyanı, en kötü 30 varsayalım)
                avg_booked_days = 365 - similar_listings['availability_365'].median()
                if avg_booked_days < 30:
                    avg_booked_days = 30
                    
                tahmini_yil_doluluk = int(min(hedef_gun, avg_booked_days))  # Hedef günü aşamaz
                
                c_met1, c_met2 = st.columns(2)
                with c_met1:
                    st.metric(
                        label="💰 Optimize Edilmiş Günlük Fiyat", 
                        value=f"${optimal_daily_price:,.0f}", 
                        delta="Bölge Ortalamasının %15 Üzeri",
                        delta_color="normal"
                    )
                with c_met2:
                    st.metric(
                        label="📅 Tahmini Doluluk (Yıllık)", 
                        value=f"{tahmini_yil_doluluk} Gün", 
                        delta=f"Maksimum {hedef_gun} Hedef Gün İçinden",
                        delta_color="off"
                    )
                
                # Yorum ve İçgörü
                st.info(f"**Analiz Detayı:** Girdiğiniz özellikler ve **{mahalle}** bölgesindeki {len(similar_listings)} adet benzer ilanın geçmiş verileri incelendiğinde; mülkünüz için günlük **${optimal_daily_price:,.0f}** bandında bir fiyatlandırma rekabetçi olacaktır. Bu fiyat seviyesinde, algoritma yılda ortalama **{tahmini_yil_doluluk} gün** kiralama potansiyeli öngörmektedir.")
            else:
                st.warning("Bu mahalle için yeterli veri bulunamadığından yatırım özeti oluşturulamadı.")

        else:
            st.error("Seçilen mahalle veri setinde bulunamadı, farklı bir mahalle deneyin.")

    st.divider()

    # --- YENİ EKLENEN KISIM: DİNAMİK KÂR OPTİMİZASYONU ---
    st.markdown("### 📈 Dinamik Kâr Optimizasyonu")
    st.write("Fiyat esnekliği simülasyonu ile gecelik fiyatın doluluğa ve toplam gelire etkisini inceleyin.")

    # Simülasyon fonksiyonu: Fiyat arttıkça doluluk düşer (Aylık bazda max 30 gün)
    def calculate_estimated_days(price):
        # Basit bir esneklik formülü: Fiyat arttıkça talep lineer olarak düşer
        # 50$ için -> ~28 gün, 500$ için -> ~5 gün
        days = 30 - (price - 50) * 0.055
        return max(0, min(30, int(days)))
        
    secilen_fiyat = st.slider("Gecelik Fiyatınızı Belirleyin ($)", min_value=50, max_value=500, value=150, step=10)
    tahmini_aylik_gun = calculate_estimated_days(secilen_fiyat)
    aylik_gelir = secilen_fiyat * tahmini_aylik_gun

    # 3 Adet Metrik Kartı
    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric("Seçilen Fiyat", f"${secilen_fiyat}")
    with m2:
        st.metric("Tahmini Dolu Gün (Aylık)", f"{tahmini_aylik_gun} Gün")
    with m3:
        st.metric("Toplam Aylık Gelir", f"${aylik_gelir:,.0f}")

    # Arka planda tüm fiyat olasılıklarının simülasyonu (Fiyat-Gelir Eğrisi)
    prices_sim = list(range(50, 501, 5))
    sim_data = []
    max_rev = 0
    opt_price = 50

    for p_sim in prices_sim:
        d_sim = calculate_estimated_days(p_sim)
        r_sim = p_sim * d_sim
        sim_data.append({"Fiyat": p_sim, "Gelir": r_sim})
        if r_sim > max_rev:
            max_rev = r_sim
            opt_price = p_sim

    df_sim = pd.DataFrame(sim_data)

    st.success(f"🎯 **Sistem Tavsiyesi:** Bu simülasyona göre gelirinizi maksimize eden Optimum Fiyat **${opt_price}** olarak hesaplanmıştır. (Maksimum Aylık Gelir: **${max_rev:,.0f}**)")

    # Çizgi Grafik
    fig_sim = px.line(df_sim, x="Fiyat", y="Gelir", title="Fiyat - Gelir Optimizasyon Eğrisi",
                      labels={"Fiyat": "Gecelik Fiyat ($)", "Gelir": "Aylık Toplam Gelir ($)"})
    fig_sim.add_vline(x=opt_price, line_width=2, line_dash="dash", line_color="green", annotation_text=f"Optimum: ${opt_price}")
    # Grafiği dark moda uygun hale getirme
    fig_sim.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)") 
    st.plotly_chart(fig_sim, use_container_width=True)

    st.divider()

    # --- YENİ MODÜL: YATIRIMCI SİMÜLASYON ARACI ---
    st.markdown("### 💰 Yatırımcı Simülasyon Aracı (Gerçek Emlak Verileriyle)")
    st.write("Sermayenize uygun en iyi getiriye (ROI) sahip lokasyonları belirleyin.")

    s_col1, s_col2 = st.columns(2)
    with s_col1:
        yatirim_butcesi = st.number_input("Maksimum Yatırım Bütçeniz ($)", min_value=50000, value=1500000, step=50000)
    with s_col2:
        hedef_ilce = st.selectbox("Yatırım Yapılması Planlanan İlçe", all_boroughs, key="sim_ilce")

    # 1. Gerçek Emlak Veri Setini Yükle
    HOUSE_DATA_PATH = ROOT_DIR / "data" / "processed" / "corrected_nyc_house_data.csv"
    try:
        df_house = pd.read_csv(HOUSE_DATA_PATH)
        # Sütun isimlerindeki boşluk uyumsuzluklarına karşı
        df_house.rename(columns={"Neighbourhood": "neighbourhood", "Satış Fiyatı": "house_price"}, inplace=True)
        
        # Mahalle bazında ortalama ev fiyatını hesapla
        house_prices = df_house.groupby("neighbourhood")["house_price"].mean().reset_index()
    except Exception as e:
        st.error(f"Emlak veri seti yüklenemedi: {e}")
        house_prices = pd.DataFrame(columns=["neighbourhood", "house_price"])

    # 2. Airbnb Veri hesaplaması
    df_sim = df_host[df_host["neighbourhood_group"] == hedef_ilce]
    
    # Mahalle bazlı Airbnb gruplama
    sim_stats = df_sim.groupby("neighbourhood").agg(
        ortalama_gecelik=("price", "mean"),
        ortalama_kar=("tahmini_kar", "mean"),
        ilan_sayisi=("id", "count"),
        latitude=("latitude", "mean"),
        longitude=("longitude", "mean")
    ).reset_index()

    # İlan sayısı 5'ten az olan Airbnb kayıtlarını temizle
    sim_stats = sim_stats[sim_stats["ilan_sayisi"] >= 5].copy()

    # 3. İki Veri Setini Birleştir (Merge)
    # Airbnb mahalleleri ile Emlak mahallelerini eşleştiriyoruz
    sim_stats = pd.merge(sim_stats, house_prices, on="neighbourhood", how="inner")
    
    if sim_stats.empty:
        st.warning(f"Seçilen ilçede ({hedef_ilce}) hem Airbnb hem de Satılık Emlak verisi kesişen mahalle bulunamadı. Lütfen başka bir ilçe seçin.")
    else:
        # ROI = (Yıllık Tahmini Kar / Gerçek Ortalama Ev Fiyatı) * 100
        sim_stats["tahmini_ev_fiyati"] = sim_stats["house_price"]
        sim_stats["roi"] = (sim_stats["ortalama_kar"] / sim_stats["tahmini_ev_fiyati"]) * 100

        # 4. Bütçe Filtresi
        uygun_mahalleler = sim_stats[sim_stats["tahmini_ev_fiyati"] <= yatirim_butcesi].copy()

        if uygun_mahalleler.empty:
            st.warning(f"Seçilen ilçede ({hedef_ilce}) bu bütçeye uygun ortalama ev fiyatına sahip mahalle bulunamadı. Lütfen bütçenizi artırmayı deneyin.")
        else:
            # 5. Harita Görselleştirmesi
            fig_map = px.scatter_mapbox(
                uygun_mahalleler,
                lat="latitude",
                lon="longitude",
                color="roi",
                size="ortalama_kar",
                hover_name="neighbourhood",
                hover_data={
                    "roi": ':.2f',
                    "tahmini_ev_fiyati": ':,.0f',
                    "ortalama_kar": ':,.0f',
                    "latitude": False,
                    "longitude": False
                },
                color_continuous_scale="YlOrRd",
                size_max=35,
                zoom=10.5,
                mapbox_style="carto-positron",
                title=f"{hedef_ilce} için Tahmini ROI Haritası (Nokta büyüklüğü kârlılığı belirtir)"
            )
            # Gündüz/Gece moduna entegre transparan arkaplan
            fig_map.update_layout(paper_bgcolor="rgba(0,0,0,0)", margin={"r": 0, "t": 40, "l": 0, "b": 0})
            st.plotly_chart(fig_map, use_container_width=True)

            # 4. En Kârlı 3 Mahalle
            st.markdown("### 🏆 Bütçenize Uygun En Kârlı 3 Mahalle")
            top_3 = uygun_mahalleler.sort_values(by="roi", ascending=False).head(3)
            
            tcols = st.columns(3)
            for i, (idx, row) in enumerate(top_3.iterrows()):
                with tcols[i]:
                    st.metric(
                        label=f"🥇 {row['neighbourhood']}" if i==0 else f"🥈 {row['neighbourhood']}" if i==1 else f"🥉 {row['neighbourhood']}",
                        value=f"${row['ortalama_kar']:,.0f} / Yıl",
                        delta=f"ROI: %{row['roi']:.2f} | Ev: ${row['tahmini_ev_fiyati']:,.0f}",
                        delta_color="normal"
                    )

    st.divider()

    if st.button("← Ana Ekrana Dön", key="back_from_host"):
        st.session_state.user_role = None
        st.rerun()
        
    st.stop() # Ev sahibi ise aşağıdaki kiracı kodlarını çalıştırma

# 3. Kiracı Arayüzü
# (Eğer buraya geldiyse st.session_state.user_role == "kiraci" demektir)

# Başlık ve açıklama için sol kolon, metrikler için sağ kolon
col1, col2, col3, col4, col_theme = st.columns([3.5, 1.5, 1.5, 1.5, 1.5])

with col1:
	st.markdown(
		"""
		<div style="font-family: 'Montserrat', 'Inter', sans-serif;">
			<h1 style="margin-bottom: 5px;">
				<span style="font-weight: 800; background: linear-gradient(to right, #D4AF37, #F3E5AB); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">Metria</span>
				<span style="font-weight: 300; color: #eaeaec;"> New York AİRBNB Segmentasyonu</span>
			</h1>
		</div>
		""",
		unsafe_allow_html=True
	)
	st.caption("🏙️ NYC Airbnb ilanları için segment odaklı karar destek ekranı (Gezgin / Kiracı).")

with col2:
	st.metric(label="Veri Hacmi", value="48.9K", delta="16 Sütun", delta_color="off")
with col3:
	st.metric(label="Model Durumu", value="Hazır", delta="Aktif", delta_color="normal")
with col4:
	st.metric(label="Pipeline", value="Hazır", delta="Aktif", delta_color="normal")
with col_theme:
	mode_label = "🌙 Dark Mod" if st.session_state.theme == "dark" else "☀️ Light Mod"
	st.toggle(mode_label, value=(st.session_state.theme == "dark"), on_change=_toggle_theme, key="theme_toggle_kiraci")

st.divider() # Şık bir ayırıcı çizgi

if st.button("← Ana Ekrana Dön", key="back_from_tenant"):
	st.session_state.user_role = None
	st.rerun()

st.subheader("AİRBNB FİLTRELER")

st.markdown(f"""
<style>
    /* 1. Seçim kutularının (Selectbox) dış görünüşünü karanlık bir tabelaya benzetiyoruz */
    div[data-baseweb="select"] > div {{
        background-color: rgba(20, 20, 20, 0.85) !important;
        border: 2px solid #444 !important;
        border-radius: 8px !important;
        color: white !important;
    }}

    /* 2. Kullanıcı kutuya tıkladığında (odaklandığında) sarı bir ışık hüzmesi (glow) efekti veriyoruz */
    div[data-baseweb="select"] > div:focus-within {{
        box-shadow: 0 0 20px 5px rgba(255, 215, 0, 0.7) !important;
        border-color: #FFD700 !important;
    }}

    /* 3. Selectbox'ların üstündeki standart Streamlit yazılarını gizliyoruz ki görselin kendi yazıları görünsün */
    .stSelectbox label {{
        display: none !important;
    }}
</style>
""", unsafe_allow_html=True)

# Yan yana 6 sütun oluşturuyoruz
cols = st.columns(6)

with cols[0]:
	neighbourhood_groups = sorted(df["neighbourhood_group"].dropna().unique().tolist())
	selected_group = st.selectbox("Mahalle Grubu", neighbourhood_groups, index=None, placeholder="İlçe", key="mahalle_grubu_sel")

with cols[1]:
	neighbourhoods = (
		df.loc[df["neighbourhood_group"] == selected_group, "neighbourhood"]
		.dropna()
		.sort_values()
		.unique()
		.tolist()
	) if selected_group else []
	selected_neighbourhood = st.selectbox("Mahalle", neighbourhoods, index=None, placeholder="Mahalle", key="mahalle_sel")

with cols[2]:
	room_types = sorted(df["room_type"].dropna().unique().tolist())
	selected_room_type = st.selectbox("Oda Tipi", room_types, index=None, placeholder="Ev Tipi", key="oda_tipi_sel")

with cols[3]:
	selected_room_count = st.selectbox("Oda Sayisi", [1, 2, 3, 4, "5+"], index=None, placeholder="Oda Sayısı", key="oda_sayisi_sel")

with cols[4]:
	price_labels = [
		"0-50",
		"51-100",
		"101-200",
		"201-350",
		"351-500",
		"500+",
	]
	selected_price_label = st.selectbox("Fiyat Araligi (USD)", price_labels, index=None, placeholder="Fiyat", key="fiyat_araligi_sel")

with cols[5]:
	selected_min_nights = st.selectbox("Minimum Gece", [1, 2, 3, 5, 7, 14, 30], index=None, placeholder="Gece", key="min_gece_sel")

# Görseli sütunların hemen altında gösteriyoruz, böylece açılan menüler görselin üzerine düşecektir
intro_image_path = ROOT_DIR / "intros" / "sehir_manzarasi_panorami.png"
if intro_image_path.exists():
    st.image(str(intro_image_path), use_container_width=True)

# Eğer tüm seçimler yapılmadıysa uygulamayı daha aşağıya ilerletmeden kullanıcıdan seçim bekliyoruz
if (selected_group is None or selected_neighbourhood is None or selected_room_type is None 
    or selected_room_count is None or selected_price_label is None or selected_min_nights is None):
    st.info("Lütfen devam etmek ve analizleri görmek için yukarıdaki tüm alanlardan seçim yapınız.")
    st.stop()

st.markdown("<br><br><br>", unsafe_allow_html=True)
st.info(f"📍 **Seçim Özeti:** {selected_group} > {selected_neighbourhood} | {selected_room_type} | {selected_room_count} Oda | ${selected_price_label} | Min {selected_min_nights} Gece")

def _price_from_label(label: str) -> float:
	mapping = {
		"0-50": 35.0,
		"51-100": 75.0,
		"101-200": 150.0,
		"201-350": 275.0,
		"351-500": 425.0,
		"500+": 650.0,
	}
	return mapping[label]


area_df = df[
	(df["neighbourhood_group"] == selected_group)
	& (df["neighbourhood"] == selected_neighbourhood)
	& (df["room_type"] == selected_room_type)
]

if area_df.empty:
	area_df = df[(df["neighbourhood_group"] == selected_group) & (df["neighbourhood"] == selected_neighbourhood)]

latitude = float(area_df["latitude"].median())
longitude = float(area_df["longitude"].median())
reviews_per_month = float(area_df["reviews_per_month"].fillna(0).median())
selected_reviews_val = int(area_df["number_of_reviews"].fillna(0).median())
price = _price_from_label(selected_price_label)
min_nights = int(df["minimum_nights"].fillna(1).clip(lower=1).median())

st.write(
	f"Secilen bolge merkezi: enlem {latitude:.4f}, boylam {longitude:.4f} | "
	f"referans min gece medyani: {min_nights} | secilen oda sayisi: {selected_room_count}"
)

# Secilen mahalleye gore video oynatimi
video_mapping = {
	"Brooklyn": "brooklynintro.mp4",
	"Manhattan": "manhattanintro.mp4",
	"Bronx": "thebronxintro.mp4",
	"Queens": "queensintro.mp4",
	"Staten Island": "statenislandintro.mp4"
}

video_name = video_mapping.get(selected_group)
if video_name:
	intro_video_path = ROOT_DIR / "intros" / video_name
	if intro_video_path.exists():
		# Videoyu kucultmek icin kolon icinde gösteriyoruz
		v_col1, v_col2, v_col3 = st.columns([1, 2, 1])
		with v_col2:
			st.video(str(intro_video_path), autoplay=True, muted=True)
	else:
		st.warning(f"Video bulunamadı: {intro_video_path.name}")

if st.button("Segment Tahmini Yap", type="primary"):
	if model is None or pipeline is None:
		st.error(
			"Tahmin icin model/pipeline gerekli. models klasorundeki joblib dosyalarini yeniden olusturup tekrar deneyin."
		)
	else:
		input_df = pd.DataFrame(
			[
				{
					"latitude": latitude,
					"longitude": longitude,
					"price": price,
					"minimum_nights": int(selected_min_nights),
					"number_of_reviews": selected_reviews_val,
					"reviews_per_month": float(reviews_per_month),
				}
			]
		)

		try:
			transformed = pipeline.transform(input_df)
			pred = int(model.predict(transformed)[0])

			main_match_df = df[
				(df["neighbourhood_group"] == selected_group) &
				(df["neighbourhood"] == selected_neighbourhood) &
				(df["room_type"] == selected_room_type)
			].copy()

			st.success(f"Tahmini Segment ID: {pred} | Bu Segmente ve Özelliklere Uyan Toplam Ev Sayısı: {len(main_match_df)}")

			# Gosterilecek kolonlar ve Turkce isimleri
			display_cols = ["host_name", "latitude", "longitude", "price", "minimum_nights"]
			rename_dict = {
				"host_name": "Ev Sahibi",
				"latitude": "Enlem",
				"longitude": "Boylam",
				"price": "Fiyat ($)",
				"minimum_nights": "Min Kalınacak Gece"
			}

			st.markdown("### Ana Tahmin: Seçili Özelliklere Uyan AİRBNBLER")
			
			if not main_match_df.empty:
				st.dataframe(main_match_df[display_cols].rename(columns=rename_dict), use_container_width=True)
				# Ana tahmin icin kirmizi markerli folium haritası
				main_map = folium.Map(
					location=[main_match_df["latitude"].mean(), main_match_df["longitude"].mean()],
					zoom_start=13,
					tiles="OpenStreetMap"  # Dark modda da renkli default harita
				)
				plugins.Fullscreen(position="topright", title="Tam Ekran", title_cancel="Cıkıs", force_separate_button=True).add_to(main_map)

				for _, row in main_match_df.iterrows():
					folium.CircleMarker(
						location=[row["latitude"], row["longitude"]],
						radius=6,
						color="red",
						fill=True,
						fill_color="red",
						fill_opacity=0.9,
						tooltip=f"{row['host_name']} - ${row['price']}"
					).add_to(main_map)
				
				# Videoya benzer boyutlarda (kare formatinda) ortalayarak goster
				m_col1, m_col2, m_col3 = st.columns([1, 2, 1])
				with m_col2:
					st_folium(main_map, use_container_width=True, height=500, returned_objects=[])
			else:
				st.info("Bu özelliklere tam uyan ev bulunamadı.")

			st.markdown("### 🏡 Şu evlere de göz gezdirebilirsiniz")
			# Ayni gruptaki FARKLI mahallelerden evler
			other_nh_df = df[
				(df["neighbourhood_group"] == selected_group) &
				(df["neighbourhood"] != selected_neighbourhood) &
				(df["room_type"] == selected_room_type)
			]
			
			if not other_nh_df.empty:
				sample_size = min(8, len(other_nh_df))
				recom_df = other_nh_df.sample(n=sample_size, random_state=42).copy()
				st.dataframe(recom_df[display_cols].rename(columns=rename_dict), use_container_width=True)
				# Öneriler icin mavi markerli folium harita
				recom_map = folium.Map(
					location=[recom_df["latitude"].mean(), recom_df["longitude"].mean()],
					zoom_start=13,
					tiles="OpenStreetMap"  # Dark modda da renkli default harita
				)
				plugins.Fullscreen(position="topright", title="Tam Ekran", title_cancel="Cıkıs", force_separate_button=True).add_to(recom_map)

				for _, row in recom_df.iterrows():
					folium.CircleMarker(
						location=[row["latitude"], row["longitude"]],
						radius=6,
						color="#3B82F6",  # Mavi
						fill=True,
						fill_color="#3B82F6",
						fill_opacity=0.9,
						tooltip=f"{row['host_name']} - ${row['price']}"
					).add_to(recom_map)
				
				# Videoya benzer boyutlarda (kare formatinda) ortalayarak goster
				r_col1, r_col2, r_col3 = st.columns([1, 2, 1])
				with r_col2:
					st_folium(recom_map, use_container_width=True, height=500, returned_objects=[])
			else:
				st.info("Yakın çevrede benzer özellikte önerilecek alternatif ev bulunamadı.")

		except Exception as exc:
			st.error(f"Tahmin sirasinda hata olustu: {exc}")

