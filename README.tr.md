[English](README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [العربية](README.ar.md) · [Kurmancî](README.ku.md) · [Español](README.es.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

# NextRole

[İş akışı ve algoritma](docs/WORKFLOW.tr.md)

**NextLife modülü.**

![NextRole: Yetkinin kapsamını tanımlar](assets/module-cover.webp)

## NextLife’taki görevi

Kimin, hangi işlemi, hangi yetki sınırları içinde yapabileceğini tanımlar.

### Kapsam ve güvenceler

Yetki belirli kaynak ve işlemlerle sınırlıdır; süresi dolabilir veya geri alınabilir. Gerektiğinde hazırlayan, inceleyen ve onaylayan kişiler farklı olmalıdır.

## İlgili modüller

- [NextApproval](https://github.com/human-centered-computing/nextapproval/blob/main/README.tr.md) · Yetkili insanın kararını incelenen proje sürümüyle ilişkilendirerek kaydeder.
- [NextAI](https://github.com/human-centered-computing/nextai/blob/main/README.tr.md) · Ortak model ve araç altyapısıdır. İşlem öncesinde yetkiyi ve gereken onayı denetler.
- [NextLog](https://github.com/human-centered-computing/nextlog/blob/main/README.tr.md) · İzin verilen işlem ve güvenlik olaylarını kaydeder. Kayıt, tek başına insan faydasının kanıtı değildir.
- [NextEthics](https://github.com/human-centered-computing/nextethics/blob/main/README.tr.md) · Yetkili insanların belirlediği etik kuralları ve koruyucu önlemleri belgeler.

## Mevcut dokümantasyon

> Uygulama kodu ve Docker dosyaları bu bağımsız ürün deposundadır. NextRole yerel olarak https://nextrole.harran.edu.tr adresinde çalışır; ortak NextID girişi ve korumalı servis erişimi doğrulanmıştır.
>
> [Kaynak tanım](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextRole/README.tr.md) · [Planlama ve analiz](https://github.com/human-centered-computing/nextroadmap/tree/main/NextRole)

> **Yerelleştirme standardı:** İngilizce esas, varsayılan ve yedek dildir; Almanca, Türkçe ve Arapça zorunlu seçilebilir çevirilerdir. Mevcut ek diller korunabilir. Bkz. [HCC politikası](https://github.com/human-centered-computing/.github/blob/main/POLICIES.md#10-multilingual-and-universal-design).

## NextLife içindeki konumu

![NextRole: Yetkinin kapsamını tanımlar. Denetlenecek yetki kapsamı.](assets/module-relationships.tr.svg)

## Depo ve modül bağımlılıkları

- **Bağımsız ürün deposu:** [NextRole](https://github.com/human-centered-computing/nextrole)
- [Framework depo kataloğu](https://github.com/human-centered-computing/nextlife-framework/blob/main/README.tr.md)

**İlgili modüller ve depolar (tasarım bağlantılarıdır; çalışan entegrasyon kanıtı değildir):**

- [NextID](https://github.com/human-centered-computing/nextid) · [Framework tanımı](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextID/README.tr.md)
- [NextApproval](https://github.com/human-centered-computing/nextapproval) · [Framework tanımı](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextApproval/README.tr.md)
- [NextAudit](https://github.com/human-centered-computing/nextaudit) · [Framework tanımı](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextAudit/README.tr.md)
- [NextPerson](https://github.com/human-centered-computing/next-person) · [Framework tanımı](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextPerson/README.tr.md)

## Amaç

NextRole, NextLife platformunda rol tanımları, rol atamaları ve rol tabanlı erişim kontrolü için planlanan uygulama çalışma alanıdır.

## Tasarım ve kabul ölçütleri (önerilen)

Rol kapsamını, atama onayını, asgari yetkiyi, iptali ve görevler ayrılığını tanımlayın. Rol atamaları denetlenebilir olmalıdır.

## Mimari

Uygulamaya özgü ayarlar, arayüzler ve entegrasyonlar burada bulunur. Ortak açık kaynak Core bileşenlerini buraya kopyalamak yerine [merkezî Core kataloğundan](https://github.com/human-centered-computing/nextlife-framework/blob/main/Core/README.tr.md) sürümleri belirlenerek kullanırız.

## Mevcut çalışma ve yerel uygulama

[Kişisel NextLife uygulama klasörü](https://github.com/muratdelen/NextLife/tree/main/apps/NextRole) tarihsel referans olarak korunur. Sonraki taşımalardan önce bağımlılıklar, lisanslar, gizlilik ve sır niteliğindeki veriler gözden geçirilmelidir.

Bu çalışma alanı artık bağımsız bir Compose projesi içerir. Arayüz bağımsız HCC NextLife ürün kaynağından, özel NextConfig tarafından sağlanan modüle özgü çalışma zamanı ayarlarıyla derlenir. Her kurulum kendi ağına ve yaşam döngüsüne sahiptir. NextID'ye modüller arası Compose bağımlılığı yerine URL üzerinden erişilir.

NextRole servis kodu, kullanıcıya ait NextLife çalışma kopyasından `service/` klasörüne taşındı.

Harran ayarları yalnızca [NextConfig](https://github.com/human-centered-computing/nextconfig/tree/main/harran.edu.tr) içinde tutulur. `scripts/module.sh` başlatıcısını kullanın. Bkz. [taşıma kaynak bilgisi](https://github.com/human-centered-computing/nextlife-framework/blob/main/migration-provenance.json). 30 Kasım 2026 yerel SSO/API kontrollerinin başarılı olduğu raporlandı; canlı sisteme geçiş iddiası yoktur. Uygulama kodu ve Docker dosyaları bu bağımsız ürün deposundadır. NextRole yerel olarak https://nextrole.harran.edu.tr adresinde çalışır; ortak NextID girişi ve korumalı servis erişimi doğrulanmıştır.

## Kaynak ve Docker komutları

Ürün kaynağı bu bağımsız depodadır. Framework tanım ve mimari başvurusudur. Harran ayarları NextConfig altından alınır.

```bash
docker build -t hcc/nextrole:local .
cd ../nextconfig/harran.edu.tr/NextRole
./run.sh up -d --build
# Hazırlık sonrası eşdeğer Docker komutu:
docker compose --env-file .runtime/deployment.env -f docker-compose.yml up -d --build
```

Parolalar ve TLS anahtarları Git'e veya imaja yazılmaz. Her modül ayrı proje/veritabanı yaşam döngüsüne sahiptir; ortak giriş NextID üzerinden yapılır.

## Alan adıyla yerel çalıştırma

```bash
cd ../nextconfig/harran.edu.tr/NextRole
./run.sh up -d --build
```

Tüm kaynaklar sabitlenmiş HCC depo sürümlerinden alınır; eski NETXLIFE klasörü çalışma bağımlılığı değildir. Yerel alan adı ve sertifika kurulumundaki yönetici adımı NextConfig içinde açıklanır. Yeni adresler https://nextlife.harran.edu.tr ve https://nextid.harran.edu.tr olacaktır.

## Institution-wide module and permission catalog

Katalog 36 Framework ürünü ve dokuz ilişkili çalışma alanını kapsar: 45 modül, 229 izin tanımı. Kuruma ait katalog NextConfig içinde tutulur ve `NEXTROLE_AUTHORIZATION_CATALOG` ile salt okunur bağlanır. Her modülde beş temel işlem; ayrıca NextOrg kapsam/hedef okuma ve NextRole atama/kaldırma izinleri tanımlıdır. Mevcut NextID rolleri korunur. Planlanan izin, işlemin uygulandığı veya servisin aktif olduğu anlamına gelmez. Otomatik rol ataması yapılmaz.

Web istemcileri tek modül altında gruplanır; atama/kaldırma için gerçek istemci ve rol kimliği korunur. Portal rolü diğer bütün modüllere erişim sayılmaz. Yanlış modül/rol eşleşmesi reddedilir; atama ve kaldırma ayrı izinlerdir. Onay iş akışı ve süreli yetki bu kapsamda uygulanmadı. NextConfig içinden `bash harran.edu.tr/NextRole/run.sh up -d --build` ile çalıştırılır. 11 servis testi ve ortak arayüzde 41 test geçti; ana dal öncesi inceleme bekler.
