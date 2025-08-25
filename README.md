# PDF Fark Tespit Servisi

Bu proje, iki PDF dosyasındaki metin ve görsel farklarını tespit eden ve sonuçları API üzerinden sunan bir FastAPI servisidir.

## Özellikler
- PDF dosyalarından görselleri çıkarır ve klasöre kaydeder.
- PDF dosyalarındaki metinleri sayfa bazında karşılaştırır.
- Farklılık olan sayfaları ve metin farklarını dosyaya ve API yanıtına ekler.
- Görselleri başka bir API ile karşılaştırmak için endpoint sağlar.

## Kullanım

### 1. Servisi Başlatma
Öncelikle gerekli paketleri yükleyin:
```sh
pip install fastapi uvicorn pymupdf requests
```
Servisi başlatmak için:
```sh
python fastapi_service.py
```
veya
```sh
uvicorn fastapi_service:app --reload
```

### 2. PDF Karşılaştırma
`/upload_and_diff` endpointine iki PDF dosyasını yükleyin:
- `orj_pdf`: Orijinal PDF
- `edit_pdf`: Düzenlenmiş PDF
- `out_folder`: (isteğe bağlı) çıktı klasörü

Yanıt olarak:
- Görsellerin klasör yolları
- Sayfa bazlı metin farkları
- Farklılık olan sayfa listesi
- Fark dosyalarının yolları

### 3. Görsel Karşılaştırma
`/get_all_image_diff` endpointi ile iki klasördeki tüm görselleri başka bir API ile karşılaştırabilirsiniz.
- `orj_folder`: Orijinal görsellerin klasörü
- `edit_folder`: Düzenlenmiş görsellerin klasörü
- `diff_api_url`: Karşılaştırma yapan API adresi

### 4. Fark Formatı
- Metin farkları, diff formatında ve sayfa bazında döner.
- Diff çıktısı şöyle okunur:
    - `--- Differences: page N ---`: N. sayfada farklılık var.
    - `--- orj.pdf page N`: Orijinal PDF’nin N. sayfası.
    - `+++ edit.pdf page N`: Düzenlenmiş PDF’nin N. sayfası.
    - `@@ -X,Y +A,B @@`: Farkın olduğu satır aralığı.
    - Alt satırlarda:
        - Başında boşluk olanlar: Her iki dosyada ortak olan satırlar.
        - Başında `+` olanlar: Sadece yeni PDF’de (edit.pdf) olan, eklenmiş satırlar.
        - Başında `-` olanlar: Sadece eski PDF’de olan, silinmiş satırlar.
- Örneğin:
    ```
    --- Differences: page 1 ---
    --- orj.pdf page 1
    +++ edit.pdf page 1
    @@ -94,3 +94,6 @@
     2887,50 TRY
     1443,50 TRY
     Yıllık
    +ılgın doğan
    +1234567
    +05420202691
    ```
    Bu örnekte, 1. sayfada üç satır yeni PDF’ye eklenmiş.

### 5. Dosya Yapısı
- `pdf_diff_outputs/orj_images/`: Orijinal PDF'den çıkarılan görseller
- `pdf_diff_outputs/edit_images/`: Düzenlenmiş PDF'den çıkarılan görseller
- `pdf_diff_outputs/text_diff.txt`: Sayfa bazlı metin farkları
- `pdf_diff_outputs/changed_pages.txt`: Farklılık olan sayfa listesi

## Örnek API Yanıtı
```json
{
  "images_orj": "pdf_diff_outputs/orj_images",
  "images_edit": "pdf_diff_outputs/edit_images",
  "text_diff": ["--- Differences: page 1 ---\n..."],
  "changed_pages": ["page 1", "page 3"],
  "diff_file": "pdf_diff_outputs/text_diff.txt",
  "changed_pages_file": "pdf_diff_outputs/changed_pages.txt"
}
```

## Notlar
- PDF dosyalarındaki metinler sayfa bazında karşılaştırılır.
- Görsel karşılaştırma için harici bir API entegrasyonu gereklidir.
- Tüm dosya yolları ve sonuçlar çıktı klasöründe saklanır.

## Lisans
MIT
