# NextRole · Kapsamlı rol ataması ve işlem denetimi

[English](WORKFLOW.md) · [Türkçe](WORKFLOW.tr.md) · [Modül sayfası](../README.tr.md)

Yetki kataloğu kullanılabilir ya da planlanmış izinleri tanımlar. Katalog kaydı, talep ve geçerli atama ayrı kayıtlardır; planlanan izin servisi etkinleştirmez.

![İş akışı adımları ve durma koşulu](../assets/workflow.tr.svg)

## Algoritma

1. **İstenen işlemi tanımla.** Özne, kaynak, eylem, kurum, süre ve karar yetkilisini kaydet. Bir modülün yetkisini başka modüle taşıma.
2. **Rol politikasına göre incele.** En az yetkiyi uygula; gereken yerde hazırlayan, inceleyen ve onaylayan ayrımını koru. Kararları ve çelişkileri kontrol et.
3. **Yalnız yetkili atamayı kaydet.** Onaylı atamayı ve yetkili NextID eşlemesini kullan. Eksik, süresi bitmiş veya iptal edilmiş izin geçerli sayılmaz.
4. **Hedef serviste kontrol et.** Güncel kimliği, kurumu, kaynak kapsamını, işlemi ve etkili izni doğrula. Çalışan servisin kararı, menü işaretinden üstündür.
5. **Süreyi ve geri almayı değerlendir.** İptal edilmiş veya süresi dolmuş yetkiyi politikaya göre kaldır ya da kullanma; asgari gerekçe ve sonucu denetlenebilir tut.

## Durma koşulları

Atama yetkisi, kapsam, geçerli izin veya canlı uygulama belirsizse reddet ya da çözümsüz olarak işaretle. Belge incelemesi rol atama yetkisi değildir.

## Önerilen kabul kontrolleri

- Katalogda olan fakat atanmamış rol bir işleme izin vermesin.
- Bir kurumdaki geçerli rol aynı işlemi başka kurum için açmasın.
- Geri alınan ya da süresi biten kurgusal izin hedef serviste reddedilsin.

Bu dokümantasyon değişikliği yeni bir çalışma zamanı testi veya dağıtım kanıtı değildir.

## Kaynak ve kapsam

- İncelenen `main` commit’i: `266160ed9d023da14a18fd3e20bd199b8220b586`.
- [NextID](https://github.com/human-centered-computing/nextid)
- [NextRole planlaması](https://github.com/human-centered-computing/nextroadmap/tree/main/NextRole)
