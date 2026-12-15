# EnergyShield v3.0 · Yarışma demosu

## Demo ekran görüntüleri

[Canlı demoyu aç](https://energyshield-v2.streamlit.app/) · Tüm ekranlar örnek veri ve simülasyon gösterir.

| Genel Bakış | Saatlik Üretim Tahmini |
| --- | --- |
| ![Örnek santral göstergeleri](01-genel-bakis.jpg) | ![Saatlik güneş enerjisi üretim tahmini](02-uretim-tahmini.jpg) |

| Erken Uyarı | Siber Güvenlik |
| --- | --- |
| ![Örnek üretim sapması ve kontrol uyarısı](04-erken-uyari.jpg) | ![Siber güvenlik simülasyon paneli](03-siber-guvenlik.jpg) |

Yayın kopyası gerçek tesis adı, konumu, üretim kayıtları, yerel tahmin veritabanı ve Deye oturum/başlatma dosyalarını içermez. Canlı tesis bağlantısı bu kopyada bilinçli olarak kapalıdır. Gerçek veri doğrulaması yalnızca ayrı yerel prototipte yapılmıştır. Bu paketteki tesis kartları, saatlik üretim, günlük karşılaştırma ve çift eşikli uyarı etiketli örnek verilerle çalışır. Şehir bazlı hava tahmini Open-Meteo kullanır; hizmet erişilemezse uygulama manuel tahmine döner.

## Yerelde açma

Python 3.12 veya 3.13 önerilir. Depo kökünde:

```shell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## GitHub ve Streamlit Community Cloud

Bu klasör bağımsız bir yayın paketidir. Mevcut deponun bağlı olduğu uygulamayı istemeden değiştirmemek için doğrudan mevcut ana dala yüklemeyin. Yayın kararı sonrasında yalnızca bu klasördeki dosyaları ayrı bir dal veya depoya ekleyin. Streamlit Community Cloud’da o dalı seçin, giriş dosyasını `app.py` ve Python sürümünü 3.12 yapın. Bu demo için Secrets alanı boş kalır. Gerçek tesis verilerini, yerel SQLite dosyasını veya anahtarları yayın sürümüne eklemeyin.

- [Streamlit Cloud dosya düzeni](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization)
- [Streamlit Cloud yayınlama](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

## Jüri demosu

Üretim Tahmini → Tesis Tahmini ve Gerçekleşen: yarının örnek saatlik profilini, dünün örnek gününde ise iki sütun ve sapmayı gösterin. Simülasyon Tahmini → soldan Manuel simülasyon: 20 kWh tahmin ve 18 kWh örnek gerçekleşenle başlayın, 14 kWh yapınca uyarı çıkar. Kural, %20’den fazla düşüş ve en az 3 kWh farkın birlikte oluşmasıdır. Sert eşik bir bakım kontrolü önerisidir, arıza teşhisi değildir.
