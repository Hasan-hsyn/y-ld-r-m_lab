import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.linear_model import LinearRegression
from io import BytesIO
st.set_page_config(
    page_title="YıldırımLab Akıllı Model",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)
madde_yogunluklari = {
    "Su (Saf)": 1.0,
    "Zeytinyağı": 0.916,
    "Benzin": 0.74,
    "Dizel (Mazot)": 0.832,
    "Süt": 1.03,
    "Deniz Suyu": 1.025,
    "Bal": 1.42,
    "Demir / Çelik": 7.85,
    "Altın": 19.32,
    "Gümüş": 10.49,
    "Bakır": 8.96,
    "Alüminyum": 2.70,
    "Kurşun": 11.34,
    "Cıva": 13.53,
    "Beton": 2.40,
    "Hava (Oda Şartları)": 0.001225
}
birim_kutuphanesi = {
    "Uzunluk & Mesafe": {
        "Metre (m) [Temel]": 1.0,
        "Milimetre (mm)": 0.001,
        "Santimetre (cm)": 0.01,
        "Kilometre (km)": 1000.0,
        "İnç (inch)": 0.0254,
        "Foot (ft)": 0.3048,
        "Yard (yd)": 0.9144,
        "Deniz Mili (nmi)": 1852.0
    },
    "Fizik: Kütle & Hacim (Yoğunluk Hesabı)": {
        # Kütle Birimleri (Pozitif Değer)
        "Kilogram (kg) [Kütle]": 1.0,
        "Gram (gr) [Kütle]": 0.001,
        "Ton [Kütle]": 1000.0,
        "Pound (lb) [Kütle]": 0.453592,
        

        "Litre (L) [Hacim]": -1.0,
        "Mililitre (mL) [Hacim]": -0.001,
        "Metreküp (m³) [Hacim]": -1000.0,
        "Galon (US) [Hacim]": -3.78541,
        "Galon (UK) [Hacim]": -4.54609
    },
    "Fizik: Periyot & Frekans (f=1/T)": {
        # Zaman Birimleri (Pozitif Değer)
        "Saniye (sn) [Zaman]": 1.0,
        "Dakika (dk) [Zaman]": 60.0,
        "Milisaniye (ms) [Zaman]": 0.001,
        
        # Frekans Birimleri (Negatif Değer - Kodun Ayırması İçin)
        "Hertz (Hz) [Frekans]": -1.0, 
        "Kilohertz (kHz) [Frekans]": -1000.0,
        "Megahertz (MHz) [Frekans]": -1000000.0,
        "Gigahertz (GHz) [Frekans]": -1000000000.0
    },
    "Elektrik: Akım": {
        "Amper (A) [Temel]": 1.0,
        "Miliamper (mA)": 0.001,
        "Mikroamper (µA)": 0.000001,
        "Kiloamper (kA)": 1000.0
    },
    "Elektrik: Gerilim": {
        "Volt (V) [Temel]": 1.0,
        "Milivolt (mV)": 0.001,
        "Kilovolt (kV)": 1000.0
    },
    "Elektrik: Güç": {
        "Watt (W) [Temel]": 1.0,
        "Kilowatt (kW)": 1000.0,
        "Megawatt (MW)": 1000000.0,
        "Beygir Gücü (hp)": 745.7
    },
    "Elektrik: Direnç": {
        "Ohm (Ω) [Temel]": 1.0,
        "Kiloohm (kΩ)": 1000.0,
        "Megaohm (MΩ)": 1000000.0
    },
    "Enerji & İş": {
        "Joule (J) [Temel]": 1.0,
        "Kilojoule (kJ)": 1000.0,
        "Kalori (cal)": 4.184,
        "Kilokalori (kcal)": 4184.0,
        "Watt-Saat (Wh)": 3600.0,
        "Kilowatt-Saat (kWh)": 3600000.0,
        "Electronvolt (eV)": 1.60218e-19
    },
    "Kuvvet": {
        "Newton (N) [Temel]": 1.0,
        "Kilonewton (kN)": 1000.0,
        "Dyne": 0.00001,
        "Pound-force (lbf)": 4.44822
    },
    "Basınç": {
        "Pascal (Pa) [Temel]": 1.0,
        "Bar": 100000.0,
        "Atmosfer (atm)": 101325.0,
        "PSI": 6894.76
    },
    "Hız (Sürat)": {
        "Metre/Saniye (m/s) [Temel]": 1.0,
        "Kilometre/Saat (km/h)": 0.277778,
        "Mil/Saat (mph)": 0.44704,
        "Knot": 0.514444
    },
    "Sıcaklık (Özel Hesap)": {
        "Santigrat (°C)": 1.0,
        "Kelvin (K)": 1.0, 
        "Fahrenheit (°F)": 1.0
    },
    "Veri Boyutu": {
        "Byte (B) [Temel]": 1.0,
        "Kilobyte (KB)": 1024.0,
        "Megabyte (MB)": 1048576.0,
        "Gigabyte (GB)": 1073741824.0,
        "Terabyte (TB)": 1099511627776.0
    }
}
@st.cache_data
def veri_cevir(deger, kategori, giris_birim, cikis_birim, yogunluk=1.0):
    katsayi_giris = birim_kutuphanesi[kategori][giris_birim]
    katsayi_cikis = birim_kutuphanesi[kategori][cikis_birim]
    if kategori == "Sıcaklık (Özel Hesap)":
        c_val = deger
        if giris_birim == "Kelvin (K)": c_val = deger - 273.15
        elif giris_birim == "Fahrenheit (°F)": c_val = (deger - 32) * 5/9
        
        if cikis_birim == "Kelvin (K)": return c_val + 273.15
        elif cikis_birim == "Fahrenheit (°F)": return (c_val * 9/5) + 32
        else: return c_val

    elif kategori == "Fizik: Periyot & Frekans (f=1/T)":
        if (katsayi_giris > 0 and katsayi_cikis > 0) or (katsayi_giris < 0 and katsayi_cikis < 0):
            return (deger * abs(katsayi_giris)) / abs(katsayi_cikis)
        else:
            temel_deger = deger * abs(katsayi_giris) # Saniyeye çevir
            if temel_deger == 0: return 0.0
            donusmus_temel = 1 / temel_deger # Hz yap
            return donusmus_temel / abs(katsayi_cikis)

    elif kategori == "Fizik: Kütle & Hacim (Yoğunluk Hesabı)":
        if (katsayi_giris > 0 and katsayi_cikis > 0) or (katsayi_giris < 0 and katsayi_cikis < 0):
            return (deger * abs(katsayi_giris)) / abs(katsayi_cikis)

        elif katsayi_giris > 0 and katsayi_cikis < 0:
            temel_kutle_kg = deger * katsayi_giris # Kg'a çevir
            temel_hacim_L = temel_kutle_kg / yogunluk # Litreye çevir (V = m/d)
            return temel_hacim_L / abs(katsayi_cikis)

        else:
            temel_hacim_L = deger * abs(katsayi_giris) # Litreye çevir
            temel_kutle_kg = temel_hacim_L * yogunluk # Kg'a çevir (m = v*d)
            return temel_kutle_kg / katsayi_cikis

    else:
        return (deger * katsayi_giris) / katsayi_cikis
def excel_indir(df):
    output = BytesIO()
    writer = pd.ExcelWriter(output, engine='xlsxwriter')
    df.to_excel(writer, index=False, sheet_name='Analiz Sonucu')
    writer.close()
    processed_data = output.getvalue()
    return processed_data
with st.sidebar:
    st.title("⚡YıldırımLab")
    st.markdown("Veri Analiz, Grafik, Hesaplama Modeli")
    secilen_sayfa = st.radio("Menü", ["Ana Sayfa", "Analiz ve Grafik", "Hızlı Çevirici"])
    st.info("Kullanıcıyı Rahatlatan, Dertten Kurtaran, Hesaplamalarını Kolaylaştıran Mühendislik Modeli")
if secilen_sayfa=="Ana Sayfa":
    st.title("Veri Analiz, Hesaplama, Grafik Çizme Modeline Hoşgeldinizz. Yapmak İstediğiniz İşlemi Menü Bölümünden Seçerek Yapabilirsiniz.")
    col1,col2,col3=st.columns(3)
    with col1:
        st.success("Veri Girişi")
        st.write("Hem excel dosyası yükleyerek hemde manuel verileri girerek işleminizi kolaylıkla  halledebilirsiniz.")
    with col2:
        st.info("Akıllı Dönüşüm")
        st.write("Onlarca niceliği birimleri arasında veya birbirleri arasında elinizdeki verileri girerek saniyeler içerisinde dönüşüm yapabilirsiniz.")
    with col3:
        st.warning("İnteraktif Analiz")
        st.write("Akıllı modelimize çizdirdiğiniz herhangi çeşit grafiğinize rahatlıkla Zoom yapılabilir ve daha detaylıca analiz edebilirsiniz. Aynı zamanda grafiğin yanında oluşan excel tablonuzu da detaylı bir şekilde inceleyebilirsiniz.")
    st.divider()
    st.caption("Geliştirici: Hasan Hüseyin YILDIRIM | Sürüm: 3.6 MBGOv.")
elif secilen_sayfa == "Hızlı Çevirici":
    st.header("Pratik Birim  Ve Nicelik Dönüştürücü")
    
    col_c1, col_c2 = st.columns(2)
    with col_c1:
        cat_select = st.selectbox("Kategori Seçin", list(birim_kutuphanesi.keys()))
        val_input = st.number_input("Değer Girin", value=1.0)
        
        secilen_yogunluk = 1.0 # Varsayılan (Su)
        if cat_select == "Fizik: Kütle & Hacim (Yoğunluk Hesabı)":
            st.info("Kütle-Hacim dönüşümü için madde seçmelisiniz.")
            madde_ismi = st.selectbox("Hangi Madde?", list(madde_yogunluklari.keys()))
            secilen_yogunluk = madde_yogunluklari[madde_ismi]
            st.caption(f"Seçilen Yoğunluk: {secilen_yogunluk} kg/L")
    
    with col_c2:
        units = list(birim_kutuphanesi[cat_select].keys())
        u_in = st.selectbox("Giriş Birimi", units)
        u_out = st.selectbox("Çıkış Birimi", units)
        
    sonuc = veri_cevir(val_input, cat_select, u_in, u_out, secilen_yogunluk)
    
    st.markdown("---")
    st.metric(label="Sonuç", value=f"{sonuc:.4f} {u_out}")
elif secilen_sayfa == "Analiz ve Grafik":
    st.title("Gelişmiş Grafik Çizim Motoru")
    with st.expander("Grafik ve Birim Ayarları", expanded=True):
        col_set1, col_set2 = st.columns(2)
        with col_set1:
            st.subheader("X Ekseni (Yatay)")
            x_cat = st.selectbox("X Veri Türü", list(birim_kutuphanesi.keys()), key="xt")
            x_units = list(birim_kutuphanesi[x_cat].keys())
            x_in = st.selectbox("Giriş Birimi (X)", x_units, key="xi")
            x_out = st.selectbox("Grafik Birimi (X)", x_units, key="xo")
        with col_set2:
            st.subheader("Y Ekseni (Dikey)")
            y_cat = st.selectbox("Y Veri Türü", list(birim_kutuphanesi.keys()), key="yt")
            y_units = list(birim_kutuphanesi[y_cat].keys())
            y_in = st.selectbox("Giriş Birimi (Y)", y_units, key="yi")
            y_out = st.selectbox("Grafik Birimi (Y)", y_units, key="yo")
    st.write("Veri Kaynağı")
    tab_upload, tab_manual = st.tabs(["Excel/CSV Dosyası Girişi", " Manuel Veri Girişi"])
    
    df_final = None
    with tab_upload:
        uploaded = st.file_uploader("Dosyayı buraya bırakın", type=["xlsx", "csv"])
        if uploaded:
            if uploaded.name.endswith(".csv"): df_raw = pd.read_csv(uploaded)
            else: df_raw = pd.read_excel(uploaded)
            
            c1, c2 = st.columns(2)
            col_x_name = c1.selectbox("X Sütunu Hangisi?", df_raw.columns)
            col_y_name = c2.selectbox("Y Sütunu Hangisi?", df_raw.columns)
            
            df_final = pd.DataFrame({"X": df_raw[col_x_name], "Y": df_raw[col_y_name]})
    with tab_manual:
        st.info("Verileri tabloya manuel girebilirsiniz.(Dikkat verilerin ondalıklı sayıysa nokta kullan!)")
        df_edit = st.data_editor(pd.DataFrame({"X": [1.0, 2.0, 3.0, 4.0], "Y": [10.0, 22.0, 35.0, 58.0]}), num_rows="dynamic")
        if df_final is None:
            df_final = df_edit
    st.write("Analiz Yöntemi")
    c_analiz1, c_analiz2 = st.columns(2)
    with c_analiz1:
        analiz_tipi = st.radio("Hesaplama Modu", ["Regresyon (Trend Çizgisi)", "Noktaları Birleştir (Interpolasyon)"])
    with c_analiz2:
        grafik_tipi = st.selectbox("Grafik Görünümü", ["Saçılım ve Çizgi (Scatter)", "Alan Grafiği (Area)", "Çubuk Grafik (Bar)"])
    if st.button("Analizi Başlat", type="primary"):
        if df_final is not None and len(df_final) > 1:
            try:
                df_final["X_Converted"] = df_final["X"].apply(lambda x: veri_cevir(x, x_cat, x_in, x_out))
                df_final["Y_Converted"] = df_final["Y"].apply(lambda y: veri_cevir(y, y_cat, y_in, y_out))
                df_final = df_final.sort_values(by="X_Converted")
                fig = go.Figure()
                if grafik_tipi == "Çubuk Grafik (Bar)":
                    fig.add_trace(go.Bar(x=df_final["X_Converted"], y=df_final["Y_Converted"], name="Veriler", marker_color='orange'))
                elif grafik_tipi == "Alan Grafiği (Area)":
                    fig.add_trace(go.Scatter(x=df_final["X_Converted"], y=df_final["Y_Converted"], fill='tozeroy', name="Veriler", line=dict(color='cyan')))
                else:
                    fig.add_trace(go.Scatter(x=df_final["X_Converted"], y=df_final["Y_Converted"], mode='markers', name="Ölçülen Veri", marker=dict(size=10, color='red')))
                trend_msg = ""
                if analiz_tipi == "Regresyon (Trend Çizgisi)":
                    X_arr = df_final["X_Converted"].values.reshape(-1, 1)
                    Y_arr = df_final["Y_Converted"].values
                    model = LinearRegression()
                    model.fit(X_arr, Y_arr)
                    trend_y = model.predict(X_arr)
                    r2 = model.score(X_arr, Y_arr)
                    fig.add_trace(go.Scatter(x=df_final["X_Converted"], y=trend_y, mode='lines', name="Trend Hattı", line=dict(color='blue', width=3, dash='dash')))
                    trend_msg = f"Denklem: y = {model.coef_[0]:.2f}x + {model.intercept_:.2f} | R²: {r2:.2f}"
                
                elif analiz_tipi == "Noktaları Birleştir (Interpolasyon)" and grafik_tipi == "Saçılım ve Çizgi (Scatter)":
                    fig.add_trace(go.Scatter(x=df_final["X_Converted"], y=df_final["Y_Converted"], mode='lines', name="Bağlantı", line=dict(color='gray')))
                    trend_msg = "Noktalar doğrudan birleştirildi."
                fig.update_layout(
                    title=f"Analiz: {x_cat} vs {y_cat}",
                    xaxis_title=f"{x_cat.split()[1]} ({x_out})",
                    yaxis_title=f"{y_cat.split()[1]} ({y_out})",
                    template="plotly_dark",
                    hovermode="x unified",
                    height=500
                )
                st.success("Analiz Başarıyla Tamamlandı!")
                if trend_msg: st.info(trend_msg)
                
                st.plotly_chart(fig, use_container_width=True)

                st.write("Raporlama")
                col_d1, col_d2 = st.columns(2)
                
                with col_d1:
                    st.write("Oluşturulan Veri Seti:")
                    st.dataframe(df_final[["X_Converted", "Y_Converted"]], height=200)
                with col_d2:
                    st.write("Bu analizi kaydetmek ister misiniz?")
                    excel_data = excel_indir(df_final)
                    st.download_button(
                        label="Excel Raporunu İndir",
                        data=excel_data,
                        file_name=f"analiz_raporu_{x_out}_{y_out}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )

            except Exception as e:
                st.error(f"Bir hata oluştu: {e}")
        else:
            st.warning("Lütfen en az 2 veri noktası girin.")