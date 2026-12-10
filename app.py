import streamlit as st
import pandas as pd
import requests
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

st.set_page_config(
    page_title="EnergyShield v3.0",
    page_icon="🛡️",
    layout="wide"
)

# KULLANICI VERILERINI KORUMA

varsayilan = {
    "kurulu_guc": 300,
    "isinim": 800,
    "gercek_uretim": 180,
    "saat": 12,
    "inverter_kapasitesi": 300,
    "basarisiz_giris": 0,
    "haberlesme": True,
    "sure": 2,
    "birim_fiyat": 3.0,
    "hava": "Güneşli",
    "gunes_suresi": 5,
    "batarya_kapasitesi": 200,
    "sarj": 80,
    "tuketim": 400,
    "beklenen_sarj": 50,
    "gercek_sarj": 30,
    "beklenen_desarj": 50,
    "gercek_desarj": 40
}

for anahtar, deger in varsayilan.items():
    if anahtar not in st.session_state:
        st.session_state[anahtar] = deger


def kaydet(anahtar):
    st.session_state[anahtar] = st.session_state["_" + anahtar]


def ayar(tur, baslik, anahtar, **secenekler):
    gecici = "_" + anahtar
    st.session_state[gecici] = st.session_state[anahtar]

    return tur(
        baslik,
        key=gecici,
        on_change=kaydet,
        args=(anahtar,),
        **secenekler
    )

# METEOROLOJI BAGLANTISI

sehirler = {
    "Antalya": (36.90, 30.70),
    "İstanbul": (41.01, 28.97),
    "Ankara": (39.93, 32.86),
    "İzmir": (38.42, 27.14),
    "Konya": (37.87, 32.48),
    "Gazipaşa": (36.27, 32.31)
}


@st.cache_data(ttl=1800)
@st.cache_data(ttl=900, show_spinner=False, max_entries=32)
def meteoroloji_al(sehir, tarih):

    enlem, boylam = sehirler[sehir]

    url = "https://api.open-meteo.com/v1/forecast"

    parametreler = {
        "latitude": enlem,
        "longitude": boylam,
        "current": "temperature_2m,cloud_cover",
        "daily": "shortwave_radiation_sum,temperature_2m_max",
        "timezone": "Europe/Istanbul",
        "forecast_days": 7
    }

    cevap = requests.get(
        url, params=parametreler, timeout=(3, 5), allow_redirects=False
    )

    cevap.raise_for_status()

    veri = cevap.json()

    yarin = (
        datetime.now(ZoneInfo("Europe/Istanbul"))
        + timedelta(days=1)
    ).date().isoformat()

    if veri["daily"]["time"][1] != yarin:
        raise ValueError("Tahmin tarihi güncel değil.")

    return veri
# SOL MENU
st.markdown("""
<style>
[data-testid="stSidebar"] button {
    justify-content: flex-start !important;
    text-align: left !important;
    padding-left: 16px !important;
}

[data-testid="stSidebar"] button div {
    width: 100% !important;
    text-align: left !important;
    justify-content: flex-start !important;
}

[data-testid="stSidebar"] button p {
    text-align: left !important;
    width: 100% !important;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🛡️ EnergyShield")
st.sidebar.caption("Akıllı Enerji Koruma Sistemi")
st.sidebar.divider()

if "aktif_menu" not in st.session_state:
    st.session_state["aktif_menu"] = "🏠 Genel Bakış"

if "tahmin_modu" not in st.session_state:
    st.session_state["tahmin_modu"] = "Otomatik meteoroloji"

menuler = [
    "🏠 Genel Bakış",
    "☀️ Enerji Üretimi",
    "🛡️ Siber Güvenlik",
    "💰 Kayıp Analizi",
    "🌤️ Üretim Tahmini",
    "🔋 Batarya Yönetimi",
    "🌱 Karbon ve Çevresel Etki",
    "📋 Raporlar"
]

st.sidebar.caption("Kontrol Merkezi")

for secenek in menuler:

    aktif = st.session_state["aktif_menu"] == secenek

    if st.sidebar.button(
        secenek,
        key="menu_" + secenek,
        use_container_width=True,
        type="primary" if aktif else "secondary"
    ):
        st.session_state["aktif_menu"] = secenek
        st.rerun()

    if secenek == "🌤️ Üretim Tahmini" and aktif:
        st.session_state["tahmin_modu"] = st.sidebar.radio(
            "Tahmin yöntemi",
            ["Otomatik meteoroloji", "Manuel simülasyon"],
                        format_func=lambda x: "🌍 " + x if x == "Otomatik meteoroloji" else "⚙️ " + x,
            index=0 if st.session_state["tahmin_modu"] == "Otomatik meteoroloji" else 1
        )

menu = st.session_state["aktif_menu"]
tahmin_modu = st.session_state["tahmin_modu"]

st.sidebar.divider()
st.sidebar.info("Yarışma Demosu – Örnek Veri ve Simülasyon")
st.sidebar.caption("EnergyShield v3.0")
st.sidebar.caption("Enerji • Güvenlik • Sürdürülebilirlik")
# HESAPLAMA MOTORU

v = st.session_state

beklenen = v.kurulu_guc * v.isinim / 1000
fark = beklenen - v.gercek_uretim
if beklenen > 0 and v.haberlesme:
    performans_yuzdesi = (v.gercek_uretim / beklenen) * 100
else:
    performans_yuzdesi = None
enerji_kaybi = max(0, fark) * v.sure
maddi_kayip = enerji_kaybi * v.birim_fiyat

katsayilar = {
    "Güneşli": 0.90,
    "Parçalı bulutlu": 0.60,
    "Bulutlu": 0.30,
    "Yağmurlu": 0.10
}

yarin_uretim = (
    v.kurulu_guc
    * katsayilar[v.hava]
    * v.gunes_suresi
)
if tahmin_modu == "Otomatik meteoroloji":
    try:
        sehir = st.session_state.get(
            "meteoroloji_sehir", "Antalya"
        )

        guncel_veri = meteoroloji_al(
            sehir,
            datetime.now(ZoneInfo("Europe/Istanbul")).date().isoformat()
        )

        isinim_tahmini = guncel_veri["daily"]["shortwave_radiation_sum"][1]

        yarin_uretim = v.kurulu_guc * isinim_tahmini / 3.6 * 0.80

        st.sidebar.success("🌍 Meteoroloji verisi hazır")

    except Exception:
        st.sidebar.warning(
            "Meteoroloji verisi alınamadı. Manuel tahmin kullanılıyor."
        )
depolanan = v.batarya_kapasitesi * v.sarj / 100
toplam = yarin_uretim + depolanan
acik = max(0, v.tuketim - toplam)


# OLAY ALGILAMA MOTORU

olaylar = []

if not v.haberlesme:
    olaylar.append([
        "Haberleşme", "Bağlantı kesintisi", "Yüksek"
    ])

else:
    if fark > 20:
        olaylar.append([
            "Enerji", "Üretim kaybı", "Yüksek"
        ])

    if (v.saat >= 22 or v.saat < 5) and v.gercek_uretim > 0:
        olaylar.append([
            "Veri güvenliği", "Gece şüpheli üretim", "Yüksek"
        ])

    if v.gercek_uretim > v.inverter_kapasitesi:
        olaylar.append([
            "Teknik / Veri", "Kapasite aşımı", "Yüksek"
        ])

if v.basarisiz_giris >= 5:
    olaylar.append([
        "Siber güvenlik", "Şüpheli giriş", "Yüksek"
    ])

if acik > 0:
    olaylar.append([
        "Batarya", "Enerji yetersizliği", "Orta"
    ])

if v.sarj < 20:
    olaylar.append([
        "Batarya", "Düşük doluluk", "Orta"
    ])

if v.beklenen_sarj > 0 and v.gercek_sarj < v.beklenen_sarj * 0.8:
    olaylar.append([
        "Batarya", "Düşük şarj performansı", "Orta"
    ])

if v.beklenen_desarj > 0 and v.gercek_desarj < v.beklenen_desarj * 0.8:
    olaylar.append([
        "Batarya", "Düşük deşarj performansı", "Orta"
    ])

rapor = pd.DataFrame(
    olaylar,
    columns=["Kategori", "Olay", "Risk seviyesi"]
)

yuksek_risk = len(rapor[rapor["Risk seviyesi"] == "Yüksek"])
orta_risk = len(rapor[rapor["Risk seviyesi"] == "Orta"])


# MODERN BASLIK

st.markdown("""
<div style="
    background: linear-gradient(120deg, #0F766E, #132337);
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #14B8A6;
">
    <h1 style="color:white;">🛡️ EnergyShield</h1>
    <p style="color:#5EEAD4;">
        Akıllı Enerji Koruma Sistemi
    </p>
    <p style="color:#CBD5E1;">
        Enerjiyi izle. Riskleri keşfet. Geleceği koru.
    </p>
</div>
""", unsafe_allow_html=True)

st.caption("EnergyShield v3.0 | Yarışma Demosu – Örnek Veri ve Simülasyon")


def uretim_grafigi():
    if not v.haberlesme:
        st.warning("Güncel üretim verisi doğrulanamıyor.")
        return

    grafik = pd.DataFrame({
        "Beklenen": [beklenen],
        "Gerçek": [v.gercek_uretim]
    }, index=["Üretim gücü (kW)"])

    st.bar_chart(
        grafik,
        color=["#38BDF8", "#14B8A6"],
        stack=False
    )


def olay_tablosu():

    a, b, c = st.columns(3)

    a.metric("Aktif olaylar", len(olaylar), border=True)
    b.metric("🔴 Yüksek risk", yuksek_risk, border=True)
    c.metric("🟡 Orta risk", orta_risk, border=True)

    if len(olaylar) == 0:
        st.success("Aktif olay bulunamadı.")

    for kategori, olay, risk in olaylar:

        if risk == "Yüksek":
            renk = "#F87171"
        else:
            renk = "#FBBF24"

        st.html(f"""
<div style="
    background:#132337;
    border-left:5px solid {renk};
    border-radius:10px;
    padding:18px;
    margin-bottom:12px;
">
    <span style="color:{renk}; font-weight:bold;">
        ● {risk.upper()} RİSK
    </span>
    <h3 style="color:#F1F5F9;">{olay}</h3>
    <span style="color:#94A3B8;">{kategori}</span>
</div>
""")

    if v.haberlesme:
        st.success("Haberleşme bağlantısı aktif.")
    else:
        st.error("Haberleşme bağlantısı kesildi.")

def batarya_gorseli(sarj):
    if sarj < 20:
        renk = "#EF4444"
    elif sarj < 50:
        renk = "#F59E0B"
    else:
        renk = "#14B8A6"

    st.html(f"""
<div style="padding:20px;">
<div style="display:flex; align-items:center;">
<div style="width:95%; height:100px; border:3px solid {renk}; border-radius:15px; position:relative; overflow:hidden; background:#132337;">
<div style="width:{sarj}%; height:100%; background:{renk};"></div>
<div style="position:absolute; top:25px; width:100%; text-align:center; color:white; font-size:35px; font-weight:bold;">
%{sarj}
</div>
</div>
<div style="width:12px; height:40px; background:{renk}; border-radius:4px;"></div>
</div>
<p style="text-align:center; color:#94A3B8; margin-top:15px;">
Batarya doluluk seviyesi
</p>
</div>
""")
def performans_gostergesi(yuzde):

    if yuzde is None:
        st.info("Performans hesaplanamıyor.")
        return

    if yuzde < 50:
        renk = "#EF4444"
    elif yuzde < 80:
        renk = "#F59E0B"
    else:
        renk = "#14B8A6"

    doluluk = min(100, max(0, yuzde))

    st.html(f"""
<div style="display:flex; justify-content:center; padding:20px;">
<div style="width:220px; height:220px;
border-radius:50%;
background:conic-gradient({renk} {doluluk}%, #132337 0);
display:flex; align-items:center; justify-content:center;">

<div style="width:165px; height:165px;
border-radius:50%; background:#081321;
display:flex; flex-direction:column;
align-items:center; justify-content:center;">

<div style="color:#94A3B8;">Üretim performansı</div>
<div style="font-size:42px; color:{renk}; font-weight:bold;">
%{yuzde:.0f}
</div>

</div>
</div>
</div>
""")
# GENEL BAKIS

if menu == "🏠 Genel Bakış":

    st.header("Genel Bakış")

    from competition_demo import demo_station_panel
    demo_station_panel()

    st.markdown("#### Simülasyon ve tahmin göstergeleri")
    st.caption("Aşağıdaki göstergeler yalnızca örnek senaryoyu gösterir.")


    ozet_enerji = st.session_state.get(
        "karbon_gunluk_enerji", 1000.0
    )

    ozet_karbon = ozet_enerji * 0.6242

    st.metric(
        "🌱 Bugünkü tahmini önlenen emisyon",
        f"{ozet_karbon:.2f} kg CO₂",
        border=True
    )

    st.caption("Günlük simülasyon üretimine göre hesaplanır.")
    a, b, c, d = st.columns(4)

    a.metric("Beklenen üretim", f"{beklenen:.1f} kW", border=True)

    if v.haberlesme:
        b.metric("Simüle üretim", f"{v.gercek_uretim} kW", border=True)
    else:
        b.metric("Simüle üretim", "Veri yok", border=True)

    c.metric("Batarya doluluk", f"%{v.sarj}", border=True)
    d.metric("Aktif olay", len(olaylar), border=True)

    sol, sag = st.columns(2)

    with sol:
        st.subheader("📊 Üretim analizi")
        uretim_grafigi()

    with sag:
        st.subheader("🔋 Batarya durumu")
        batarya_gorseli(v.sarj)
        st.metric("Depolanan enerji", f"{depolanan:.1f} kWh")
        st.metric("Yarın tahmini üretim", f"{yarin_uretim:.1f} kWh")
    st.subheader("🎯 Üretim Performansı")
    performans_gostergesi(performans_yuzdesi)
    st.subheader("🚨 Aktif olaylar")
    olay_tablosu()


# ENERJI URETIMI

elif menu == "☀️ Enerji Üretimi":

    st.header("☀️ Santral Kontrol Paneli")
    st.caption("Veri türü: Simülasyon. Bu ekrandaki ayarlar gerçek tesisi kontrol etmez.")

    a, b, c = st.columns(3)

    with a:
        ayar(
            st.slider, "Kurulu güç (kW)", "kurulu_guc",
            min_value=1, max_value=1000
        )

    with b:
        ayar(
            st.slider, "Güneş ışınımı (W/m²)", "isinim",
            min_value=0, max_value=1200
        )

    with c:
        ayar(
            st.slider, "Gerçek üretim (kW)", "gercek_uretim",
            min_value=0, max_value=1000
        )

    a, b, c = st.columns(3)

    a.metric("Beklenen üretim", f"{beklenen:.1f} kW", border=True)

    if v.haberlesme:
        b.metric("Simüle üretim", f"{v.gercek_uretim} kW", border=True)
        c.metric("Üretim farkı", f"{fark:.1f} kW", border=True)

        if fark > 20:
            st.error("Üretim kaybı tespit edildi!")
        elif fark == 20:
            st.warning("Sınır değer!")
        else:
            st.success("Üretim kaybı eşiği aşılmadı.")
    else:
        st.warning("Haberleşme kesintisi: Üretim verisi doğrulanamıyor.")

    uretim_grafigi()


# SIBER GUVENLIK

elif menu == "🛡️ Siber Güvenlik":

    st.header("🛡️ Siber Güvenlik Merkezi")
    st.caption("Veri türü: Simülasyon. Gerçek tesisin güvenlik olayları izlenmez.")

    a, b = st.columns(2)

    with a:
        ayar(
            st.slider, "Saat", "saat",
            min_value=0, max_value=23
        )

        ayar(
            st.slider, "Başarısız giriş sayısı", "basarisiz_giris",
            min_value=0, max_value=20
        )

    with b:
        ayar(
            st.number_input, "İnverter kapasitesi (kW)",
            "inverter_kapasitesi",
            min_value=1, max_value=2000
        )

        ayar(
            st.checkbox, "Haberleşme bağlantısı aktif",
            "haberlesme"
        )

    if v.haberlesme:
        st.success("Haberleşme bağlantısı aktif.")

        if (v.saat >= 22 or v.saat < 5) and v.gercek_uretim > 0:
            st.error("Gece şüpheli üretim!")

        if v.gercek_uretim > v.inverter_kapasitesi:
            st.error("İnverter kapasitesi aşıldı!")
    else:
        st.error("Haberleşme kesintisi!")

    if v.basarisiz_giris >= 5:
        st.warning("Şüpheli giriş denemeleri!")

    st.info(
        "Anormal durumlar kesin siber saldırı anlamına gelmez. "
        "Teknik arıza ve veri hataları da araştırılmalıdır."
    )


# KAYIP ANALIZI

elif menu == "💰 Kayıp Analizi":

    st.header("💰 Enerji ve Kayıp Analizi")
    st.caption("Veri türü: Simülasyon. Kayıp hesabı senaryo girdilerini kullanır.")

    ayar(
        st.slider, "Kayıp süresi (saat)", "sure",
        min_value=1, max_value=24
    )

    ayar(
        st.number_input, "Elektrik birim değeri (TL/kWh)",
        "birim_fiyat", min_value=0.0
    )

    if v.haberlesme:
        a, b = st.columns(2)
        a.metric("Tahmini enerji kaybı",
                 f"{enerji_kaybi:.2f} kWh", border=True)
        b.metric("Tahmini maddi kayıp",
                 f"{maddi_kayip:.2f} TL", border=True)
    else:
        st.warning("Güncel üretim verisi olmadan kayıp doğrulanamaz.")

    st.caption("Güç farkının seçilen süre boyunca sabit kaldığı varsayılır.")


# URETIM TAHMINI

elif menu == "🌤️ Üretim Tahmini":

    st.header("🌤️ Yarın İçin Üretim Tahmini")
    site_tab, forecast_tab = st.tabs(["Tesis Tahmini ve Gerçekleşen", "Simülasyon Tahmini"])
    with site_tab:
        from competition_demo import panel as site_forecast_panel
        site_forecast_panel()
    with forecast_tab:
        st.info("Bu tahmin örnek simülasyon girdileri içindir; gerçek tesise ait değildir.")
        st.caption("Veri türü: Tahmin. Meteoroloji verisi veya manuel senaryo kullanılır; sonuç tesis ölçümü değildir.")

        if tahmin_modu == "Otomatik meteoroloji":

            st.subheader("🌍 Meteoroloji Verileri")

            secilen_sehir = st.selectbox(
                "Şehir seçiniz",
                list(sehirler.keys()),
                index=list(sehirler.keys()).index(
                    st.session_state.get("meteoroloji_sehir", "Antalya")
                )
            )

            try:
                veri = meteoroloji_al(
                    secilen_sehir,
                    datetime.now(ZoneInfo("Europe/Istanbul")).date().isoformat()
                )

                sicaklik = veri["current"]["temperature_2m"]
                bulutluluk = veri["current"]["cloud_cover"]

                yarin_isinim = veri["daily"]["shortwave_radiation_sum"][1]
                gunes_enerjisi = yarin_isinim / 3.6

                otomatik_uretim = v.kurulu_guc * gunes_enerjisi * 0.80

                st.session_state["meteoroloji_isinim"] = gunes_enerjisi
                st.session_state["meteoroloji_sehir"] = secilen_sehir

                a, b = st.columns(2)

                a.metric("🌡️ Sıcaklık", f"{sicaklik} °C")
                b.metric("☁️ Bulutluluk", f"%{bulutluluk}")

                st.metric(
                    "☀️ Yarın tahmini enerji üretimi",
                    f"{otomatik_uretim:.1f} kWh"
                )

                st.caption("Meteoroloji destekli yaklaşık üretim tahmini.")

                st.subheader("📊 7 Günlük Üretim Tahmini")

                gunler = veri["daily"]["time"]

                uretimler = [
                    v.kurulu_guc * isinim / 3.6 * 0.80
                    for isinim in veri["daily"]["shortwave_radiation_sum"]
                ]

                tahmin_tablosu = pd.DataFrame({
                    "Tarih": gunler,
                    "Tahmini üretim (kWh)": uretimler
                })

                st.bar_chart(
                    tahmin_tablosu.set_index("Tarih"),
                    color="#14B8A6"
                )

                st.success("Meteoroloji bağlantısı başarılı!")
                st.caption("Veri kaynağı: Open-Meteo")
                st.caption(f"Tahmin tarihi: {gunler[1]}")

            except Exception:
                st.session_state.pop("meteoroloji_isinim", None)
                st.warning("Canlı meteorolojiye erişilemedi. Aşağıdaki değer manuel senaryo tahminidir.")
                st.metric("Manuel senaryo üretimi", f"{yarin_uretim:.1f} kWh")

        else:

            st.subheader("⚙️ Manuel Simülasyon")
            from competition_demo import demo_alarm
            demo_alarm()
            st.divider()

            ayar(
                st.selectbox,
                "Yarın beklenen hava durumu",
                "hava",
                options=list(katsayilar.keys())
            )

            ayar(
                st.slider,
                "Tahmini üretim süresi (saat)",
                "gunes_suresi",
                min_value=1,
                max_value=12
            )

            st.metric(
                "Yarın tahmini enerji üretimi",
                f"{yarin_uretim:.1f} kWh",
                border=True
            )

            if katsayilar[v.hava] <= 0.30:
                st.warning("Düşük üretim bekleniyor!")
            else:
                st.success("Üretim beklentisi olumlu.")

            st.caption("Manuel simülasyon verileri kullanılır.")
    # BATARYA YONETIMI

elif menu == "🔋 Batarya Yönetimi":

    st.header("🔋 Akıllı Batarya Yönetimi")
    st.caption("Veri türü: Simülasyon. Gerçek tesis batarya verileri bu yayın paketine dahil değildir.")

    a, b = st.columns(2)

    with a:
        ayar(
            st.number_input, "Batarya kapasitesi (kWh)",
            "batarya_kapasitesi",
            min_value=1, max_value=5000
        )

        ayar(
            st.slider, "Batarya doluluk oranı (%)", "sarj",
            min_value=0, max_value=100
        )

        ayar(
            st.number_input, "Yarın tahmini tüketim (kWh)",
            "tuketim", min_value=0, max_value=10000
        )

    with b:
        st.subheader("Batarya doluluk durumu")
        batarya_gorseli(v.sarj)

        st.metric("Şarj seviyesi", f"%{v.sarj}", border=True)
        st.metric("Depolanan enerji", f"{depolanan:.1f} kWh", border=True)
        st.metric("Toplam mevcut enerji", f"{toplam:.1f} kWh", border=True)
        st.metric("Enerji açığı", f"{acik:.1f} kWh", border=True)

    if acik > 0:
        st.error("Enerji yetersizliği bekleniyor!")
        st.warning("Batarya ve tüketim planını kontrol edin.")
    else:
        st.success("Tahmini günlük enerji ihtiyacı karşılanabilir.")

    if v.sarj < 20:
        st.warning("Batarya doluluk seviyesi düşük!")

    st.caption("Basit enerji dengesi modeli; batarya kayıpları dahil değildir.")

    st.divider()
    st.subheader("⚡ Batarya Performans Kontrolü")

    a, b = st.columns(2)

    with a:
        ayar(
            st.number_input, "Beklenen şarj gücü (kW)",
            "beklenen_sarj", min_value=0, max_value=1000
        )

        ayar(
            st.number_input, "Ölçülen şarj gücü (kW)",
            "gercek_sarj", min_value=0, max_value=1000
        )

        if v.beklenen_sarj > 0:
            oran = v.gercek_sarj / v.beklenen_sarj
            st.metric("Şarj performansı", f"%{oran * 100:.0f}")

            if oran < 0.8:
                st.warning("Şarj performansı düşük!")

    with b:
        ayar(
            st.number_input, "Beklenen deşarj gücü (kW)",
            "beklenen_desarj", min_value=0, max_value=1000
        )

        ayar(
            st.number_input, "Ölçülen deşarj gücü (kW)",
            "gercek_desarj", min_value=0, max_value=1000
        )

        if v.beklenen_desarj > 0:
            oran = v.gercek_desarj / v.beklenen_desarj
            st.metric("Deşarj performansı", f"%{oran * 100:.0f}")

            if oran < 0.8:
                st.warning("Deşarj performansı düşük!")

    st.caption("Şarj ve deşarj ayrı simülasyon senaryolarıdır.")


# RAPORLAR
elif menu == "🌱 Karbon ve Çevresel Etki":

    st.header("🌱 Karbon ve Çevresel Etki Analizi")

    st.info("Veri türü: Simülasyon ve tahmin. Karbon hesapları Deye Cloud ölçümlerini kullanmaz.")

    emisyon_faktoru = 0.6242

    with st.expander("⚙️ Günlük Üretim Verileri", expanded=False):

        gunluk_enerji = st.number_input(
            "Bugünkü enerji üretimi (kWh)",
            min_value=0.0,
            value=st.session_state.get(
                "karbon_gunluk_enerji", 1000.0
            ),
            step=10.0
        )

        beklenen_enerji = st.number_input(
            "Beklenen günlük enerji (kWh)",
            min_value=0.0,
            value=1200.0,
            step=10.0
        )
    st.session_state["karbon_gunluk_enerji"] = gunluk_enerji
    karbon_tasarrufu = gunluk_enerji * emisyon_faktoru

    enerji_kaybi = max(0, beklenen_enerji - gunluk_enerji)

    karbon_kaybi = enerji_kaybi * emisyon_faktoru
    yarin_karbon = yarin_uretim * emisyon_faktoru
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Günlük enerji üretimi",
        f"{gunluk_enerji:.2f} kWh",
        border=True
    )

    col2.metric(
        "Tahmini önlenen emisyon",
        f"{karbon_tasarrufu:.2f} kg CO₂",
        border=True
    )

    col3.metric(
        "Kaçırılan karbon tasarrufu",
        f"{karbon_kaybi:.2f} kg CO₂",
        border=True
    )
    st.subheader("🌤️ Yarınki Çevresel Etki Tahmini")

    st.caption(
        "Mevcut üretim tahmini kullanılarak hesaplanır."
    )

    k1, k2 = st.columns(2)

    k1.metric(
        "Yarınki tahmini enerji üretimi",
        f"{yarin_uretim:.2f} kWh", border=True
    )

    k2.metric(
        "Yarın önlenmesi beklenen emisyon",
        f"{yarin_karbon:.2f} kg CO₂", border=True
    )

    st.divider()

    st.subheader("📊 7 Günlük Karbon Tasarrufu Tahmini")

    if tahmin_modu == "Otomatik meteoroloji":

        try:
            karbon_sehir = st.session_state.get(
                "meteoroloji_sehir", "Antalya"
            )

            karbon_veri = meteoroloji_al(
                karbon_sehir,
                datetime.now(
                    ZoneInfo("Europe/Istanbul")
                ).date().isoformat()
            )

            karbon_gunler = karbon_veri["daily"]["time"]

            karbon_degerleri = [
                v.kurulu_guc * isinim / 3.6
                * 0.80 * emisyon_faktoru
                for isinim in karbon_veri["daily"][
                    "shortwave_radiation_sum"
                ]
            ]

            karbon_tablosu = pd.DataFrame({
                "Tarih": karbon_gunler,
                "Önlenen CO₂ (kg)": karbon_degerleri
            })

            st.bar_chart(
                karbon_tablosu.set_index("Tarih"),
                color="#22C55E"
            )

            st.metric(
                "7 günlük toplam tahmini karbon tasarrufu",
                f"{sum(karbon_degerleri):.2f} kg CO₂"
            )

            st.caption(
                f"Meteoroloji kaynağı: Open-Meteo | "
                f"Şehir: {karbon_sehir}"
            )

        except Exception:
            st.warning(
                "Haftalık meteoroloji tahmini alınamadı."
            )

    else:
        st.info(
            "Haftalık karbon grafiği için "
            "otomatik meteoroloji modunu seçiniz."
        )


    st.divider()
    st.subheader("📅 Aylık ve Yıllık Karbon Analizi")

    st.info("Geçmiş üretim verileri - Manuel simülasyon")
    with st.expander("⚙️ Aylık ve Yıllık Üretim Verileri", expanded=False):
        aylik_enerji = st.number_input(
            "Ay başından bugüne toplam üretim (kWh)",
            min_value=0.0,
            value=7000.0,
            step=100.0
        )

        yillik_enerji = st.number_input(
            "Yılbaşından bugüne toplam üretim (kWh)",
            min_value=0.0,
            value=300000.0,
            step=1000.0
        )
        yil_tahmin_modu = st.radio(
            "Yıl sonu tahmin yöntemi",
            ["Otomatik tahmin", "Manuel tahmin"]
        )

        bugun = datetime.now(ZoneInfo("Europe/Istanbul")).date()
        gecen_gun = bugun.timetuple().tm_yday
        yil_sonu = bugun.replace(month=12, day=31)
        kalan_gun = (yil_sonu - bugun).days

        gunluk_ortalama = yillik_enerji / gecen_gun

        if yil_tahmin_modu == "Otomatik tahmin":
            kalan_enerji = gunluk_ortalama * kalan_gun

            st.info(
                f"Günlük ortalama: {gunluk_ortalama:.2f} kWh | "
                f"Kalan gün: {kalan_gun} | "
                f"Tahmini üretim: {kalan_enerji:.2f} kWh"
            )
        else:
            kalan_enerji = st.number_input(
                "Yılın kalan günleri için tahmini üretim (kWh)",
                min_value=0.0,
                value=15000.0,
                step=100.0
            )

        st.caption(
            "Otomatik tahmin geçmiş üretim ortalamasına dayanır. "
            "Mevsimsel değişimler hesaba katılmaz."
        )
    aylik_karbon = aylik_enerji * emisyon_faktoru

    yillik_karbon = yillik_enerji * emisyon_faktoru

    yil_sonu_karbon = (
        yillik_enerji + kalan_enerji
    ) * emisyon_faktoru

    a1, a2, a3 = st.columns(3)

    a1.metric(
        "Bu ay önlenen emisyon",
        f"{aylik_karbon / 1000:.2f} ton CO₂", border=True
    )

    a2.metric(
        "Yılbaşından bugüne",
         f"{yillik_karbon / 1000:.2f} ton CO₂", border=True
    )

    a3.metric(
        "Yıl sonu tahmini",
        f"{yil_sonu_karbon / 1000:.2f} ton CO₂", border=True
    )

    st.caption(
        "Sonuçlar manuel simülasyon verilerine dayanır. "
        "Yıl sonu tahmini, birikmiş üretim ile "
        "kalan günlerin tahmini üretiminin toplamıdır."
    )

    st.divider()
    st.subheader("🌳 Çevresel Katkı Eşdeğerleri")

    agac_faktoru = 60.0
    arac_faktoru = 4290.0

    agac_esdegeri = yillik_karbon / agac_faktoru
    arac_esdegeri = yillik_karbon / arac_faktoru
    karbon_raporu = pd.DataFrame({
        "Gösterge": [
            "Günlük enerji üretimi",
            "Günlük önlenen emisyon",
            "Yarınki karbon tahmini",
            "Kaçırılan karbon tasarrufu",
            "Aylık karbon tasarrufu",
            "Yılbaşından bugüne",
            "Yıl sonu tahmini",
            "Ağaç eşdeğeri",
            "Araç eşdeğeri"
        ],
        "Değer": [
            gunluk_enerji,
            karbon_tasarrufu,
            yarin_karbon,
            karbon_kaybi,
            aylik_karbon / 1000,
            yillik_karbon / 1000,
            yil_sonu_karbon / 1000,
            agac_esdegeri,
            arac_esdegeri
        ],
        "Birim": [
            "kWh",
            "kg CO2",
            "kg CO2",
            "kg CO2",
            "ton CO2",
            "ton CO2",
            "ton CO2",
            "ağaç",
            "araç"
        ]
    })

    karbon_raporu["Değer"] = karbon_raporu["Değer"].round(2)

    karbon_raporu["Veri türü"] = "Simülasyon / Tahmin"

    karbon_csv = karbon_raporu.to_csv(
        index=False,
        sep=";",
        decimal=","
    ).encode("utf-8-sig")

    st.download_button(
        label="📥 Karbon raporunu indir",
        data=karbon_csv,
        file_name="EnergyShield_Karbon_Raporu.csv",
        mime="text/csv"
    )
    e1, e2 = st.columns(2)

    e1.metric(
        "🌳 Yıllık ağaç eşdeğeri",
        f"{agac_esdegeri:.1f} ağaç", border=True
    )

    e2.metric(
        "🚗 Yıllık araç emisyonu eşdeğeri",
        f"{arac_esdegeri:.1f} araç", border=True
    )

    st.caption(
        "Bu değerler tahmini çevresel eşdeğerlerdir. "
        "Gerçekte dikilen ağaç veya trafikten çekilen "
        "araç sayısını göstermez. Hesaplamalarda "
        "ABD EPA referansları esas alınmıştır."
    )
    st.divider()

    st.success(
        f"Bu simülasyon senaryosunda "
        f"tahmini {karbon_tasarrufu:.2f} kg CO₂ "
        f"emisyonunun önlenebileceği hesaplanmıştır."
    )

    st.caption(
        "Hesaplamalar tahminidir. "
        "Emisyon faktörü: 0.6242 kg CO₂/kWh. "
        "Referans: ETKB, 2023 güneş ve rüzgâr "
        "birleşik marj emisyon faktörü."
    )
elif menu == "📋 Raporlar":

    st.header("📋 Olay Kayıtları ve Raporlama")
    st.caption("Veri türü: Simülasyon. Bu rapor gerçek tesis olaylarını içermez.")



    olay_tablosu()

    csv = rapor.to_csv(
        index=False, sep=";"
    ).encode("utf-8-sig")

    st.download_button(
        label="📥 Olay raporunu indir",
        data=csv,
        file_name="EnergyShield_Rapor.csv",
        mime="text/csv"
    )

    st.caption("Rapor mevcut simülasyon olaylarını içerir.")


# ALT BILGI

st.divider()

st.caption(
    "EnergyShield v3.0 Yenilenebilir Enerji ve Siber Güvenlik "
    "| Eğitim ve Yarışma Prototipi"
)
