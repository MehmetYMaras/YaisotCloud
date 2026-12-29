# YaisotCloud | Berber randevu sistemi

Bir berberin saç kesimi ve sakal tıraşı randevularını yöneten sisteminde hangi bileşenin kaybı ağı parçalar?

## Çalıştırma

Proje klasöründe PowerShell aç. Mevcut kurulumda son komut yeterli. Yeni kurulum için Python 3.14 ile üç komutu sırayla çalıştır.

~~~powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
~~~

### Görsel uygulama

Windows'ta `.\.venv\Scripts\python.exe uygulama.py` ile etkileşimli analizi aç. F11 tam ekranı açar, Esc pencereye döner.

Bileşeni taşımak için sol tuşla sürükle. Başka bir kutunun üzerine bırakırsan ikisi yer değiştirir. Konumlar analiz sonucunu etkilemez. Değişen düzeni saklamak için **Dışa aktar** seçeneğini kullan. ZIP içindeki iki PNG ve `mimari.json` yeni konumları içerir.

1. Diyagramda **Veritabanı** kutusunu seç ve **Devre dışı bırak** düğmesine bas. Ağ iki parçaya ayrılır. Yeniden etkinleştirince bağlantılar geri gelir.
2. **Yedekleme** kutusunu seç. Sağdaki **Hizmet görselleri** satırında **+ Ekle** seçeneğine bas. Yeni bağlantı, veritabanının kritik düğüm olma durumunu kaldırır. **− Kaldır** ile geri al.
3. Yedeğin ülkesini Türkiye yap veya kişisel veri düğmesini kapat. Uyarı kalkar. Bu deney yalnızca etkin bileşenlerin beyan edilen konum ve veri bilgilerini inceler. Bir sunucuyu kapatmak depolanan veriyi silmez.
4. **Dışa aktar** etkin mimariyi, iki diyagramı, iki JSON raporunu ve arıza CSV’sini ayrı bir ZIP dosyasına kaydeder. **Sıfırla** açılış durumunu geri getirir.

Değişiklikler bellekte kalır. Ana JSON dosyası ve teslim çıktıları etkilenmez. Ağa yeni bir yol eklemek, hizmetin kesintisiz çalışacağını garanti etmez.

- `main.py` grafı kurar, kritik düğümleri ve KVKK ön uyarılarını bulur. `diyagram.py` aynı klasörde bulunmalıdır.
- `diyagram.py` bağlantıları, simgeleri ve iki renk temasını çizer.
- `uygulama.py` Tkinter ile senaryoları düzenler ve analiz sonuçlarını anında gösterir. Penceresiz kullanım için `main.py` yeterlidir.
- `deneyler.py` üç senaryoda tek tek düğüm çıkarma sonuçlarını NetworkX ile karşılaştırır.

[Arıza etkisi tablosu](outputs/ariza_etkisi.csv) her satırda bir düğümün kaldırılmasını gösterir. Veritabanı satırındaki 5 + 1, beş düğümlük ana grup ile tek başına kalan yedeği ifade eder. Program bu CSV ile birlikte iki PNG ve iki JSON dosyası üretir.

## Modeli okuma

[Sentetik mimari](mimari.json) bu proje için oluşturuldu. Gerçek müşteri kaydı içermez. Yük dengeleyici gelen isteği iki web sunucusundan birine iletir. İkisi de aynı randevu veritabanına ve kişilerin görünmediği hizmet görsellerine erişir. YZ geliştirme ortamı, saat başına toplam talep gibi anonim sayılarla yoğunluk tahmini çalışmasını temsil eder. Model eğitimi ve bulut kurulumu simülasyonun dışındadır.

Her bileşenin tur alanı, urunler sözlüğünde üç sağlayıcının örneklerini gösterir. İki sunucu aynı ürün grubunu kullanır. Ülkeler senaryo varsayımıdır. Ürünlerin o ülkelerde sunulduğu varsayılmaz. [Google Cloud resmî karşılaştırması](https://docs.cloud.google.com/docs/get-started/aws-azure-gcp-service-comparison), erişim 20.12.2026.

## Bulgular

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="outputs/mimari_diyagrami_koyu.png">
  <img alt="YaisotCloud mimarisinde veritabanı kritik düğümdür ve Hollanda’daki yedek inceleme gerektirir." src="outputs/mimari_diyagrami.png">
</picture>

[Açık tema](outputs/mimari_diyagrami.png) · [Koyu tema](outputs/mimari_diyagrami_koyu.png)

Her çalıştırmada NetworkX ağı bir kez analiz eder. Matplotlib bağlantıları, Pillow ise simgeleri ve metinleri çizer. İki PNG de 3840 × 2160 piksel olarak kaydedilir. Kırmızı kritik düğümü, turuncu yurt dışı veri uyarısını gösterir.

7 bileşen ve 9 bağlantı içinde yalnızca [veritabanı](outputs/tek_hata_noktalari.json) kaldırıldığında ağ iki parçaya ayrıldı. Yedekleme düğümü tek başına kaldı, diğer beş bileşen birbirine bağlı kaldı. İki web sunucusundan biri kaldırıldığında diğeri bağlantıları korudu. [KVKK ön kontrolü](outputs/kvkk_raporu.json) yalnızca Hollanda'daki yedeği işaretledi. Almanya'daki görsel deposu kişisel veri saklamıyor, kişisel veri saklayan veritabanı ise Türkiye'de.

## Sınırlılıklar ve prova

- Yönsüz bağlantılar istek yönünü ve hizmetin gerçekten çalışıp çalışmadığını ölçmez.
- Dış kullanıcı grafın dışında kalır. Tek yük dengeleyici arızası müşteri erişimini kesebilir.
- Yedek canlı veritabanı yerine geçmez. Kurtarma süresi ölçülmez.
- Kontrol yalnızca kalıcı saklama işareti ile ülke koduna bakar. Hukuki uygunluk değerlendirmesi yapmaz.
- Başlangıç düzeni yedi bileşene göre tasarlandı. Serbest yerleşimde bazı bağlantılar kesişebilir.

Canlı denemede yedek ülkesini NL yerine TR yap. Kritik nokta aynı kalırken uyarı listesi boşalır. Denemeden sonra NL değerini geri yükle ve yeniden çalıştır. Yalnızca `python main.py` komutu `outputs/` içindeki teslim dosyalarını yeniler. Arayüzde aynı deneyi yaptıysan **Sıfırla** düğmesiyle başlangıca dön.

## Veritabanı kapalıyken

![Veritabanı devre dışıyken iki parçaya ayrılan ağ](sunum/veritabani_kapali.png)

Veritabanını kapatınca altı etkin bileşen iki parça oluşturur. Kritik düğüm sayacı artık sıfırdır. Kalan düğümlerden hiçbiri çıkarıldığında parça sayısı ikinin üzerine çıkmaz.

## Deneyler ve belgeler

[Akış şeması](docs/akis_semasi.png) · [Geliştirme notları](NOTLAR.md) · [PDF raporu](docs/YaisotCloud.pdf) · [Sunum](sunum/YaisotCloud.pptx)

`python deneyler.py` komutu aşağıdaki üç durumu bellekte karşılaştırır. Giriş dosyasını ve teslim çıktılarını değiştirmez.

| Senaryo | Bağlantı | Kritik düğüm | KVKK ön uyarısı |
|---|---:|---|---|
| Başlangıç | 9 | Veritabanı | Yedekleme |
| Yalnızca depo ve yedek arasına ek bağlantı | 10 | Yok | Yedekleme |
| Yalnızca yedeğin ülkesini TR yapma | 9 | Veritabanı | Yok |

Ek bağlantı bir graf deneyidir. Yedeğe yeni bir yol açmak, veritabanının işlevini diğer bileşenlere kazandırmaz.
