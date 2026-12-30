# İzleme Altyapısı: Prometheus, Grafana, Loki

Bir Flask uygulamasının ve üzerinde çalıştığı ortamın metriklerini ve loglarını toplayıp tek ekranda gösteren, Docker Compose ile kurulan izleme altyapısı.

![Fal uygulaması dashboard'u](docs/red-dashboard.png)

![Hata logları paneli](docs/hata-loglari.png)

## Mimari

```mermaid
flowchart LR
    NE[node-exporter<br/>makine] --> P[Prometheus<br/>metrikler]
    CA[cAdvisor<br/>container'lar] --> P
    F[flask-app<br/>/metrics] --> P
    LOG[Container logları] --> A[Alloy] --> L[Loki<br/>loglar]
    P --> G[Grafana]
    L --> G
```

Metrik bir sorun olduğunu gösterir, log nedenini açıklar. İkisi aynı dashboard'da yan yana durur.

## Çalıştırma

```powershell
Copy-Item .env.example .env    # GRAFANA_ADMIN_PASSWORD değerini doldur
docker compose up -d --build
```

| Adres | İçerik |
|---|---|
| http://localhost:3000 | Grafana |
| http://localhost:9090/targets | Prometheus hedefleri |
| http://localhost:5000 | Örnek uygulama |
| http://localhost:12345 | Alloy |

Portlar yalnızca `127.0.0.1` üzerinden açılır. Loki ve cAdvisor'ın dışarı açık portu yoktur.

## Dashboard'lar

Dashboard'lar ve veri kaynakları dosyadan yüklenir, elle kurulum gerekmez.

- **Fal Uygulaması (RED):** istek hızı, hata oranı, p95 gecikme ve hata logları
- **Container İzleme:** container başına bellek, hata ve uyarı logları

## Tasarım kararları

| Karar | Neden | Olmasaydı |
|---|---|---|
| Image sürümleri sabit | Kurulum her seferinde aynı sonucu verir | `latest` bir gün farklı sürüm getirip kurulumu bozabilirdi |
| Parola boşsa Compose başlamaz | Varsayılan parolayla açılmayı engeller | Grafana `admin/admin` ile açık kalabilirdi |
| Metrik 15 gün veya 2 GB, log 7 gün saklanır | Disk kullanımı sınırlı kalır | Disk zamanla dolardı |
| Metrik etiketinde adres yerine yol şablonu | Zaman serisi sayısı sabit kalır | Her farklı adres yeni bir seri açar, Prometheus'un belleği şişerdi |
| Gunicorn tek worker | Sayaçlar process belleğinde tutulur | Her worker ayrı sayar, sonuçlar tutarsız olurdu |
| Histogram aralıkları uygulamaya göre | p95 gerçeğe yakın hesaplanır | 1,5 saniyeyi geçmeyen istekler 2,3 saniye görünüyordu |
| Uygulamada 256 MB bellek sınırı | Sızıntı diğer servisleri etkilemez | Bellek bitince ilgisiz bir container kapatılabilirdi |

## Karşılaşılan sorunlar

**Prometheus sürekli yeniden başlıyordu.** `docker compose logs prometheus` çıktısı 15. satırı gösteriyordu: yeni job, girinti hatası yüzünden bir önceki job'ın içine yazılmıştı. Ayar dosyası artık yeniden başlatmadan önce kontrol ediliyor:

```powershell
docker compose run --rm --no-deps --entrypoint promtool prometheus check config /etc/prometheus/prometheus.yml
```

Aynı hata Loki'de de görünür; kayıtlar arızanın ne zaman başlayıp bittiğini gösterir:

![Loki'de ayar hatasının incelenmesi](docs/loki-hata-incelemesi.png)

**Hata oranı paneli trafik kesilince son değerde takılı kalıyordu.** Panel son dolu değeri gösteriyordu. Son ölçümü gösterecek şekilde değiştirildi; istek yoksa "Trafik yok" yazar.

## Sınırlar

- Docker Desktop'ta node-exporter Windows'u değil, Docker'ın çalıştığı sanal makineyi ölçer.
- Alarm bildirimi (Alertmanager) kapsam dışıdır.
- Alloy ve cAdvisor Docker'a geniş erişimle çalışır; bu kurulum yerel kullanım içindir.
