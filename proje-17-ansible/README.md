# Ansible ile Sunucu Hazırlama

Boş Ubuntu sunucularını tek komutla web sunucusuna dönüştüren Ansible rolleri. Geçersiz bir Nginx ayarı canlıya alınmaz, sunucu kendiliğinden önceki ayara döner.

## Yapı

```mermaid
flowchart LR
    K[kontrol<br/>Ansible] -- SSH --> W1[web1<br/>localhost:8081]
    K -- SSH --> W2[web2<br/>localhost:8082]
```

| Dosya | Görevi |
|---|---|
| `inventory.ini` | Yönetilen sunucular |
| `site.yml` | Hangi sunucuya hangi roller uygulanacak |
| `roles/temel` | Ortak araçlar ve saat dilimi |
| `roles/nginx` | Nginx kurulumu, ayarı ve karşılama sayfası |
| `lab/` | Yerel laboratuvarın Docker image'ları |

## Çalıştırma

```powershell
docker compose up -d
docker compose exec kontrol ansible all -m ping
docker compose exec kontrol ansible-playbook site.yml
```

Değişiklikleri uygulamadan görmek için:

```powershell
docker compose exec kontrol ansible-playbook site.yml --check --diff
```

## Doğrulama

| Senaryo | Beklenen sonuç |
|---|---|
| Playbook ikinci kez çalıştırılır | `changed=0` |
| Nginx elle durdurulur, playbook çalıştırılır | Yalnızca servis yeniden başlatılır |
| `-e nginx_yukleme_siniri=20m` | Ayar değişir, Nginx yeniden yüklenir |
| `-e nginx_port=abc` | `rescued=1 failed=1`; eski ayar geri gelir, site çalışmaya devam eder |

Geçersiz port gönderildiğinde `nginx -t` hatayı canlıya alınmadan yakalar:

![Geçersiz ayarın yakalanması](docs/gecersiz-ayar.png)

## Tasarım kararları

| Karar | Neden | Olmasaydı |
|---|---|---|
| Yeni ayar `nginx -t` ile kontrol edilir | Hata canlıya alınmadan yakalanır | Bozuk ayar bir sonraki yeniden başlatmada siteyi kapatırdı |
| `block/rescue` ile yedeğe dönüş | Ansible'da otomatik geri alma yoktur | Sunucuda bozuk ayar dosyası kalırdı |
| Geri dönüşten sonra playbook yine hata verir | İstenen değişikliğin yapılmadığı görünür | Başarısız değişiklik başarılı sanılırdı |
| Yeniden yükleme handler ile | Yalnızca ayar değişince çalışır | Her çalıştırmada gereksiz yeniden yükleme olurdu |
| `restarted` yerine `reloaded` | Açık bağlantılar kopmaz | Her ayar değişikliği kısa bir kesinti yaratırdı |
| `root` yerine `deploy` kullanıcısı ve SSH anahtarı | Parolayla ve root ile giriş kapalıdır | Parola deneme saldırılarına açık olurdu |
| SSH anahtarı ilk açılışta üretilir | Repoda gizli bilgi bulunmaz | Anahtar Git geçmişinde kalırdı |

## Sınırlar

- Sunucular Docker container'ıdır; systemd, güvenlik duvarı ve çekirdek ayarları kapsam dışıdır.
- `sudo` parolasızdır; bu kurulum yalnızca yerel kullanım içindir.
