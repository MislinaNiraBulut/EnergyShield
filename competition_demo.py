from datetime import datetime,timedelta
from math import isfinite
from zoneinfo import ZoneInfo
import streamlit as st
import altair as alt
import pandas as pd

def plot_daily(predicted,actual,title="Günlük üretim karşılaştırması",prediction_label="Tahmin",actual_label="Gerçekleşen"):
    st.subheader(title)
    labels=[prediction_label,actual_label]
    vals=[predicted,actual]
    colors=["#27C2AD","#8C92FF"]
    df=pd.DataFrame({"Seri":labels,"Enerji":vals,"Etiket":[f"{x:.2f}".replace(".",",")+" kWh" if x is not None else "Bekleniyor" for x in vals],
        "Etiket Konumu":[predicted, actual if actual is not None else 0]})
    hi=max(1.0,predicted,actual if actual is not None else 0)*1.23
    axis=alt.Y("Enerji:Q",title="Günlük üretim (kWh)",scale=alt.Scale(domain=[0,hi],nice=False))
    base=alt.Chart(df).encode(x=alt.X("Seri:N",sort=labels,title=None,
        axis=alt.Axis(labelAngle=0)),color=alt.Color("Seri:N",scale=alt.Scale(domain=labels,range=colors),legend=None))
    bars=base.transform_filter("isValid(datum.Enerji)").mark_bar(size=70,cornerRadiusTopLeft=5,cornerRadiusTopRight=5).encode(
        y=axis,tooltip=[alt.Tooltip("Seri:N"),alt.Tooltip("Etiket:N",title="Günlük üretim")])
    labels_layer=base.mark_text(dy=-11,fontSize=14,fontWeight="bold").encode(
        y=alt.Y("Etiket Konumu:Q",title="Günlük üretim (kWh)",scale=alt.Scale(domain=[0,hi],nice=False)),text="Etiket:N")
    st.altair_chart((bars+labels_layer).properties(height=230),width="stretch")

def production_alert(predicted, actual):
    from decimal import Decimal
    if actual is None or not isfinite(predicted) or not isfinite(actual) or predicted<=0 or actual<0:
        return False
    p=Decimal(str(predicted))
    gap=p-Decimal(str(actual))
    return gap > p*Decimal("0.20") and gap >= Decimal("3")

def demo_alarm():
    st.markdown("#### EnergyShield uyarı denemesi")
    st.caption("SİMÜLASYON • Bu değerler örnektir; Deye ölçümlerini ve gerçek tesis tahminini değiştirmez.")
    a,b=st.columns(2)
    pred=a.number_input("Örnek tahmin (kWh)",min_value=0.0,value=20.0,step=1.0,key="demo_alarm_pred")
    actual=b.number_input("Örnek gerçekleşen (kWh)",min_value=0.0,value=18.0,step=1.0,key="demo_alarm_actual")
    gap=pred-actual
    pct=100*gap/pred if pred>0 else None
    c,d=st.columns(2)
    c.metric("Tahmin eksi gerçekleşen",f"{gap:.1f} kWh")
    d.metric("Tahmine göre düşüş",f"%{pct:.1f}" if pct is not None else "Hesaplanmaz")
    st.caption("Uyarı koşulu: Tahminin %20’den fazla altında ve en az 3 kWh fark.")
    if production_alert(pred,actual):
        st.warning("EnergyShield uyarısı · SİMÜLASYON: Günlük üretim tahminin altında. Önce hava ve veri kaydını; sonra gölgelenmeyi, panel kirliliğini ve ekipman uyarılarını kontrol edin.")
    else:
        st.info("SİMÜLASYON: İki koşul birlikte oluşmadı; uyarı yok.")
    plot_daily(pred,actual,"Günlük üretim karşılaştırması · Simülasyon","Örnek tahmin","Örnek gerçekleşen")

def demo_station_panel():
    st.subheader("Santral izleme · Yarışma demosu")
    st.info("Gerçek tesis bağlantısı bu herkese açık sürümde kapalıdır. Aşağıdaki değerler kurgu örnektir; canlı ölçüm değildir.")
    a,b,c=st.columns(3)
    a.metric("Örnek güneş gücü","7,4 kW")
    b.metric("Örnek batarya doluluğu","%62")
    c.metric("Örnek tüketim gücü","4,8 kW")
    st.caption("Örnek görüntü • Deye Cloud’a istek gönderilmez.")

def panel():
    st.subheader("Tesis Tahmini ve Gerçekleşen · Örnek tesis")
    st.info("Yarışma demosu: Bu ekrandaki tesis, tahmin ve ölçümler örnektir; bir gerçek tesise ait değildir.")
    today=datetime.now(ZoneInfo("Europe/Istanbul")).date()
    days={"Yarın · Tahmin örneği":today+timedelta(days=1),
          "Dün · Karşılaştırma örneği":today-timedelta(days=1)}
    chosen=st.selectbox("Örnek gün",list(days),key="public_sample_day")
    target=days[chosen]
    st.caption(f"Tarih: {target:%d.%m.%Y} · Türkiye saati")
    profile=[0,0,0,0,0,0,0,0.2,0.7,1.3,2.0,2.6,3.0,3.0,2.7,2.1,1.5,0.9,0,0,0,0,0,0]
    total=sum(profile)
    st.subheader("Saatlik üretim tahmini")
    labels=[f"{i:02d}:00–{i+1:02d}:00" for i in range(24)]
    df=pd.DataFrame({"Saat aralığı":labels,"Örnek tahmin (kWh)":profile})
    chart=alt.Chart(df).mark_bar(color="#26BFAA",cornerRadiusTopLeft=3,cornerRadiusTopRight=3).encode(
        x=alt.X("Saat aralığı:O",sort=labels,axis=alt.Axis(labelAngle=-45,title="Saat aralığı (TSİ)")),
        y=alt.Y("Örnek tahmin (kWh):Q",scale=alt.Scale(zero=True)),
        tooltip=[alt.Tooltip("Saat aralığı:N"),alt.Tooltip("Örnek tahmin (kWh):Q",format=".2f")]).properties(height=260)
    st.altair_chart(chart,width="stretch")
    with st.expander("Saatlik örnek tablo"):
        st.dataframe(df,hide_index=True,width="stretch")
    st.metric("Örnek günlük tahmin",f"{total:.2f}".replace(".",",")+" kWh")
    actual=None
    if target<today:
        actual=st.number_input("Örnek gerçekleşen (kWh)",min_value=0.0,value=15.0,step=0.1,key="public_demo_actual")
    plot_daily(total,actual,"Günlük üretim karşılaştırması · Örnek","Örnek tahmin","Örnek gerçekleşen")
    if actual is None:
        st.caption("Örnekte gerçekleşen toplam gün bitene kadar gösterilmez.")
    else:
        gap=total-actual
        a,b=st.columns(2)
        a.metric("Tahmin eksi gerçekleşen",f"{gap:.2f} kWh")
        b.metric("Tahmine göre düşüş",f"{100*gap/total:.1f}%")
        if production_alert(total,actual):
            st.warning("EnergyShield · SİMÜLASYON: İki uyarı eşiği aşıldı; önce hava ve ölçüm kaydını, ardından panel ve ekipmanı kontrol edin. Bu bir arıza teşhisi değildir.")
        else:
            st.info("SİMÜLASYON: İki koşul birlikte oluşmadı; uyarı yok.")
    with st.expander("Tesis bilgileri ve tahmin ayarları · Örnek"):
        st.caption("Bu temsili tesis bilgileri yalnızca arayüzü gösterir.")
        st.write("Kurulu güç: 12,0 kWp · İnverter: 10 kW AC")
        st.write("24 panel × 500 Wp · 12 doğu / 12 batı · 12° eğim")
        st.caption("Gerçek tesis konumu ve hesap bilgileri bu pakete dahil değildir.")
