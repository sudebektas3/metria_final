# Görsel Çıktılar ve Analiz Açıklamaları (Figures & Explanations)

Bu dizin (`figures/`), notebook analizlerinde (`final_analysis.ipynb`) veri seti üzerinden çıkartılan görsel çıktıları (plot, harita vb.) muhafaza etmek içindir. Analiz süresince elde edilen grafiklerin anlamları, amaçları ve ne ifade ettikleri aşağıda listelenmiştir.

## 1. Fiyat Dağılım Histogramı (Price Distribution)
* **İçerik:** `[price <= 10000]` filtresi uygulanmış, uç değerlerden arındırılmış ilan fiyat dağılımını (Histogram) gösterir. Altında bir "Box" (kutu) grafiği de marjinal dağılım için bulunur.
* **Ne Anlatır:** Airbnb NYC pazarındaki ağırlıklı fiyat bandını, bütçe dostu ilanlar veya lüks segment yığılmalarının hangi fiyat aralıklarına yoğunlaştığını tespit etmeyi sağlar.

## 2. Lokasyon Bazlı Fiyat Haritası (Listings Map)
* **İçerik:** `latitude` ve `longitude` kullanılarak oluşturulan, noktaların fiyatlara (`price`) göre renk skalasıyla (`Viridis`) derecelendirildiği interaktif Scatter Mapbox haritası. Açık kaynaklı (Open-Street-Map) altlığını kullanır.
* **Ne Anlatır:** Fiyatın coğrafi dağılımını ortaya koyar. Pahalı ilanların (örneğin Manhattan bölgesi) ve bütçeye uygun olanların harita üzerindeki yığılmalarını coğrafi açıdan analiz eder.

## 3. Korelasyon Matrisi (Correlation Heatmap)
* **İçerik:** Seçili sayısal değişkenlerin (`price`, minimum gece, aylık yorum sayıları vb.) birbirleriyle olan ilişkilerini çapraz olarak gösteren ısı haritasıdır (`Heatmap / imshow`).
* **Ne Anlatır:** Öğrenme algoritmalarına girmeden önce **özelliklerin ilişki güçlerini** gösterir. Özellikle fiyata en yüksek pozitif ve negatif etki yapan faktörler tespit edilerek pazar dinamikleri (gayrimenkul metriği) yorumlanabilir. (Örn: Gecelik fiyat ile minimum konaklama arasındaki zıt ilişki vb.) 

## 4. Kümeleme Doğrulama (KMeans Elbow & Silhouette Plots)
* **İçerik:** K-Means algoritması için en stabil $k$ küme sayısının belirlenmesi adına farklı $k$ değerlerinde (2'den 10'a kadar) hesaplanan `Inertia` (küme içi varyans/Wcss) ve `Silhouette` skorlarının (ayrışma metriği) çizgi grafikleridir.
* **Ne Anlatır:** Elbow (dirsek) noktası ve Silhouette skorunun zirveye ulaştığı nokta, veri setinin matematiğine göre kaç tane sağlıklı müşteri / ilan segmentine (Niche, Budget, Premium vb.) ayrılabileceğini matematiksel olarak kanıtlar.

## 5. K-Means (PCA-2D) Segment Dağılım Scatter Grafiği
* **İçerik:** Çok boyutlu olan girdi özelliklerini (enlem, boylam, fiyat, yorum vb.) Temel Bileşen Analizi (PCA) ile yapay iki boyuta (PC1 ve PC2) indirgeyip kümelerin sınırlarını (renkli Clusterlar) resmettiğimiz dağılım haritasıdır.
* **Ne Anlatır:** K-Means modelinin ne kadar homojen gruplar oluşturduğunu, veri gruplarının birbiri içerisine geçip geçmediğini net şekilde görüntülememize yarar. Pazardaki ana segmentlerin boyut düzleminde nasıl örtüştüğünü görselleştirir. 

---
_Not: Jupyter Notebook'unuz (`final_analysis.ipynb`) çalıştırıldığı an üretilen `plotly` interaktif HTML veya PNG çıktılarınızı (`fig.write_image()` ya da `fig.write_html()`) saklamak için bu klasörü güvenle kullanabilirsiniz._
