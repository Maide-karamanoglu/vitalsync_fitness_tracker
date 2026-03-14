# VitalSync

Basit bir sağlık/egzersiz takip uygulaması.

## Nasıl Çalıştırılır

### 1) Streamlit (Tavsiye)
1. Sanal ortam oluşturun (opsiyonel ama önerilir).
2. Gerekli paketleri yükleyin:

```bash
pip install -r requirements.txt
```

3. Aşağıdaki komutu çalıştırın:

```bash
streamlit run dashboard.py
```

Tarayıcınızda interaktif bir panel açılacaktır.

### 2) CLI (Komut Satırı)
Eğer Streamlit yüklü değilse veya komut satırı ile çalışmak isterseniz:

```bash
python dashboard.py --cli
```

## Proje Yapısı

- `dashboard.py`: Web + CLI arayüzü
- `engine.py`: Hesaplamalar (kalori, MET, tavsiye)
- `models.py`: Veri modelleri

