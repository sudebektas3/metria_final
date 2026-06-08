# 🏙️ Metria AI: NYC Airbnb Pazar Segmentasyonu ve Karar Destek Sistemi

Bu proje, New York City (NYC) 2019 Airbnb verilerini kullanarak; geleneksel ve sezgilere dayalı gayrimenkul yatırım kararlarını (PropTech), veri odaklı, matematiksel kanıtlara dayanan bir **Karar Destek Sistemine (DSS)** dönüştürmeyi amaçlamaktadır. 

Tüm gözetimsiz makine öğrenmesi süreçleri ve iş zekası (BI) analizleri `notebooks/final_analysis-checkpoint.ipynb` dosyası üzerinden gerçekleştirilmiş olup, elde edilen modeller bir Streamlit web uygulaması ile "üretim ortamına" (production) taşınmıştır.

## 📖 1. Veri Hikayesi ve Yönetim Bilişim Sistemleri (YBS) Vizyonu
* **Problem:** Yatırımcıların ve mülk yöneticilerinin, pazarın dinamiklerini göremeden yalnızca sezgisel kararlarla fiyatlandırma yapması, yanlış hedonik hedeflemelere neden olarak ciddi kar kaybına yol açmaktadır.
* **Çözüm (Metria AI):** Hedef değişkensiz veri (Unsupervised Learning) kullanılarak pazarın organik segmentlerini belirleyen K-Means ve DBSCAN gibi algoritmalar test edilmiştir. 
* **Sonuç:** Veri yığınları anlamlandırılarak pazardaki evler, yatırımcılar için nokta atışı fiyata ve lokasyon segmentine (**Premium Central / Short-stay** ve **Budget / Long-stay**) ayrıştırılmıştır.

## 📊 2. Keşifsel Veri Analizi (EDA) ve "Lokasyon Primi"
KDS'nin güvenilir olması için ilk aşamada verinin röntgeni çekilmiştir:
* **Fiyat Heterojenliği:** Aykırı değerler tespit edilerek (10,000$ üstü) analizin odağı ana akım pazar grubuna (1,000$ altı) çekilmiştir.
* **Korelasyon:** Boylam, lokasyon, minimum kalma (minimum_nights) ve yorum (number_of_reviews) gibi değişkenler arası doğrusal ilişki incelenmiş; fiyatlandırmanın salt basit formüllerle değil, komplike bir K-Means algoritması ile çözülmesi gerektiği ispatlanmıştır ("Lokasyon Primi").
* **Görselleştirmeler:** Tüm keşifsel veriler Plotly kullanılarak grafik ve haritalara dönüştürülmüş ve `figures/` klasörüne HTML olarak aktarılmıştır.

## ⚙️ 3. Veri Ön İşleme (Pipeline Entegrasyonu)
Modellerin tarafsız ve adil (Algorithmic Fairness) çalışması için sağlam bir "Boru Hattı" kuruldu:
* **Özellik Seçimi:** Modele `latitude`, `longitude`, `price`, `minimum_nights`, `number_of_reviews`, `reviews_per_month` özellikleriyle başlandı.
* **Data Leakage (Veri Sızıntısı) Koruması:** `SimpleImputer` (eksik değerler için) ve `StandardScaler` (fiyat ile lokasyonu aynı matematiksel düzleme getirmek için) Scikit-Learn `Pipeline` içine alındı ve sadece eğitim verisine uyumlandı (fit).

## 🧠 4. Gözetimsiz Öğrenme ve Model Şampiyonu Seçimi
* **K-Means Clustering:** Elbow (Dirsek) ve Silhouette Skoru ile değerlendirilip; pazarın net olarak iki kutba (K=2) bölündüğü tespit edildi.
* **Alternatifler:** DBSCAN (gürültüde/anormal tespitte yoğunlaştı, başarısız oldu) ve Agglomerative Clustering (yüksek işlem maliyeti) algoritması karşılaştırıldı.
* **Metrik Kanıtı:** K-Means en yüksek **Silhouette Skoru (0.370)** ve **Calinski-Harabasz Skoru (10,990)** ile "Şampiyon Model" seçildi.
* **PCA Doğrulaması:** 6 Boyutlu algoritma PCA (Temel Bileşenler Analizi) ile 2 Boyuta indirilerek, grafikte pazarın 2 dev kümeye (Koyu Mor ve Açık Mor) çok keskin bir şekilde ayrıştığı ispatlandı. 

## 🚀 5. Ürünleştirme: Streamlit Karar Destek Sistemi
Proje Jupyter'de bir kod dizini olarak kalmayıp, işlevsel Karar Destek Uygulamasına dönüştürüldü:
* `models/` klasöründe tutulan K-Means (`best_model.joblib`) ve dönüştürücü (`pipeline.joblib`) Streamlit (`app/streamlit_app.py`) içine yüklendi.
* Yatırımcı (Ev Sahibi) ve Kiracı odaklı çift katmanlı etkileşimli bir UI/UX süreci tasarlandı. Folium Haritaları ve eş zamanlı (Real-Time) makine öğrenmesi tahmini entegre edildi.

## 💻 Kurulum ve Tetikleme (Çalıştırma)
Projede kullanılan yardımcı paketleri yüklemek (varsa) ve uygulamayı açmak için:
```bash
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

## 📐 Proje Akış Mimarisi (CRISP-DM)
Aşağıda verinin içeri alınmasından, modellenmesine ve son uygulamaya nasıl aktarıldığına dair Mimarisi (Flow) haritası bulunmaktadır:

```mermaid
graph TD
    A[Raw Data: AB_NYC_2019.csv] -->|Jupyter Notebook| B(Keşifsel Analiz : EDA ve Aykırı Değer Filtresi)
    B --> C[Imputation & Scaling Pipeline]
    C -->|K=2 Segment: Premium / Budget| D[Algoritma: K-Means Clustering]
    D --> E[İhracat: models/best_model.joblib]
    C --> F[İhracat: models/pipeline.joblib]
    E & F --> G[app/streamlit_app.py - KDS Arayüzü]
    G -.->|Folium Harita & İş Zekası KPI'ları| H{Son Kullanıcı Kararı}
```