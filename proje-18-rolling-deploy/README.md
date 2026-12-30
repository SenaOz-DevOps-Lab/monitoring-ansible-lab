# Proje 18: Ansible ile sıralı dağıtım (rolling deploy)

Üç sunucuda çalışan bir Flask uygulamasını kesinti olmadan günceller. Yeni sürüm sunuculara tek tek kurulur; sağlık kontrolünü geçemezse o sunucu önceki sürüme döner ve dağıtım durur.

```
                        ┌─► web1
istek ─► nginx (lb) ────┼─► web2      ◄─SSH─ kontrol (Ansible)
         :8090          └─► web3
```

## Çalıştırma

```bash
docker compose up -d --build
docker compose exec kontrol ansible-playbook kurulum.yml
docker compose exec kontrol ansible-playbook deploy.yml -e surum=1.0.0
docker compose exec kontrol ansible-playbook deploy.yml -e surum=1.1.0
```

Uygulama `http://localhost:8090` adresindedir. Cevapta isteği hangi sunucunun ve hangi sürümün karşıladığı yazar.

`1.2.0` bilerek bozuktur: sunucuda tanımlı olmayan bir ortam değişkeni bekler ve açılırken çöker. Geri dönüşü görmek için:

```bash
docker compose exec kontrol ansible-playbook deploy.yml -e surum=1.2.0
```

## Deneme sonuçları

Dağıtım sürerken yük dengeleyiciye art arda istek gönderildi.

| Dağıtım | İstek | Başarısız | Sonuç |
|---|---|---|---|
| 1.0.0 → 1.1.0 | 42 | 0 | Üç sunucu da 1.1.0 |
| 1.1.0 → 1.2.0 (bozuk) | 51 | 0 | web1 1.1.0'a döndü, web2 ve web3'e dokunulmadı |

Yeni sürüme geçiş, yük dengeleyiciden görünüşü. Önce web1, sonra web2, en son web3 güncelleniyor:

![Sunucuların sırayla 1.1.0 sürümüne geçişi](docs/sirali-gecis.png)

Bozuk sürümün sağlık kontrolünde yakalanıp geri alınması:

![1.2.0 dağıtımının durdurulması ve geri dönüş](docs/geri-donus.png)

## Tasarım kararları

| Karar | Neden | Olmasaydı |
|---|---|---|
| `serial: 1` | Bir sunucu güncellenirken diğer ikisi hizmet verir | Bütün sunucular aynı anda yeniden başlar, kesinti olurdu |
| `any_errors_fatal: true` | İlk hatada dağıtım durur | Bozuk sürüm sıradaki sunucuya da giderdi |
| Her sürüm ayrı klasörde, `aktif` kısayolu | Geri dönmek için kısayolu çevirmek yeter | Eski dosyaları yeniden kopyalamak gerekirdi |
| Sağlık kontrolünde sürüm karşılaştırması | Cevabın yeni sürümden geldiğini kanıtlar | Eski süreç açık kalsa dağıtım başarılı sanılırdı |
| `proxy_next_upstream` | Kapalı sunucuya giden istek sıradakine aktarılır | Yeniden başlatma sırasında bazı kullanıcılar 502 görürdü |
| Geri dönüşten sonra `fail` | Dağıtımın olmadığı açıkça bildirilir | Pipeline yeşil görünür, herkes yeni sürüm yayında sanırdı |

## Sınırlar

- Sunucu, güncellenmeden önce yük dengeleyiciden çıkarılmaz. Yeniden başlatma anında işlenmekte olan uzun bir istek kesilebilir; gerçek ortamda önce trafik boşaltılır (connection draining).
- Eski sürüm klasörleri kendiliğinden silinmez.
- Dağıtım sırasında iki sürüm kısa süre birlikte çalışır. Veritabanı değişiklikleri her iki sürümle de uyumlu olmalıdır.
