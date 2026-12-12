[English](README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [العربية](README.ar.md) · [Kurmancî](README.ku.md) · [Español](README.es.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

# NextRole

[Ablauf und Algorithmus (Englisch)](docs/WORKFLOW.md)

**NextLife-Modul.**

![NextRole: Definiert Berechtigungsgrenzen](assets/module-cover.webp)

## Rolle in NextLife

Legt fest, wer welche Handlungen in welchem Rahmen ausführen darf.

### Umfang und Schutzmaßnahmen

Berechtigungen gelten für bestimmte Ressourcen und Handlungen; sie können ablaufen oder widerrufen werden. Erstellung, Prüfung und Freigabe bei Bedarf trennen.

## Zugehörige Module

- [NextApproval](https://github.com/human-centered-computing/nextapproval/blob/main/README.de.md) · Dokumentiert die Entscheidung der befugten Person zur geprüften Projektfassung.
- [NextAI](https://github.com/human-centered-computing/nextai/blob/main/README.de.md) · Gemeinsame Infrastruktur für Modelle und Werkzeuge. Sie prüft vor einer Handlung die Berechtigung und die erforderliche Freigabe.
- [NextLog](https://github.com/human-centered-computing/nextlog/blob/main/README.de.md) · Protokolliert autorisierte Betriebs- und Sicherheitsereignisse. Ein Protokoll ist kein Nachweis eines Nutzens für Menschen.
- [NextEthics](https://github.com/human-centered-computing/nextethics/blob/main/README.de.md) · Dokumentiert die von befugten Personen festgelegten ethischen Regeln und Schutzmaßnahmen.

## Vorhandene Dokumentation

> Implementierung und lokales Compose-Projekt verbleiben derzeit im Framework; Quellcodeübertragung und Validierung sind gesonderte Arbeiten. Dieses Repository belegt keine lauffähige Bereitstellung.
>
> [Quellspezifikation](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextRole/README.de.md) · [Planung und Analyse](https://github.com/human-centered-computing/nextroadmap/tree/main/NextRole)

> **Lokalisierungsstandard:** Englisch ist die maßgebliche Standard- und Ausweichsprache; Deutsch, Türkisch und Arabisch sind obligatorische auswählbare Übersetzungen. Bestehende zusätzliche Sprachen können beibehalten werden. Siehe [HCC-Richtlinie](https://github.com/human-centered-computing/.github/blob/main/POLICIES.md#10-multilingual-and-universal-design).

## Rolle in NextLife

![NextRole: Definiert Berechtigungsgrenzen. Berechtigungsumfang zur Prüfung.](assets/module-relationships.de.svg)

## Repository und Modulabhängigkeiten

- **Eigenständiges Produkt-Repository:** [NextRole](https://github.com/human-centered-computing/nextrole)
- [Framework-Repository-Katalog](https://github.com/human-centered-computing/nextlife-framework/blob/main/README.de.md)

**Verbundene Module und Repositories (Entwurfsreferenzen, kein Nachweis laufender Integrationen):**

- [NextID](https://github.com/human-centered-computing/nextid) · [Framework-Spezifikation](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextID/README.de.md)
- [NextApproval](https://github.com/human-centered-computing/nextapproval) · [Framework-Spezifikation](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextApproval/README.de.md)
- [NextAudit](https://github.com/human-centered-computing/nextaudit) · [Framework-Spezifikation](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextAudit/README.de.md)
- [NextPerson](https://github.com/human-centered-computing/next-person) · [Framework-Spezifikation](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextPerson/README.de.md)

## Zweck

NextRole ist der NextLife-Anwendungsarbeitsbereich für Rollendefinitionen, Rollenzuweisung und rollenbasierte Zugriffskontrolle.

## Entwurfs- und Abnahmekriterien (vorgeschlagen)

Definieren Sie Rollenbereich, Zuweisungsgenehmigung, geringste Rechte, Widerruf und Funktionstrennung. Rollenzuweisungen müssen auditierbar sein.

## Architektur

Anwendungsspezifische Konfiguration, Schnittstellen und Integrationen gehören hierher. Gemeinsame Open-Source-Core-Komponenten bleiben unabhängig versioniert und werden über den zentralen [Core-Katalog](https://github.com/human-centered-computing/nextlife-framework/blob/main/Core/README.md) referenziert, statt in dieses Modul kopiert zu werden.

## Bestehende Arbeiten und lokale Implementierung

Der [persönliche NextLife-Anwendungsarbeitsbereich](https://github.com/muratdelen/NextLife/tree/main/apps/NextRole) bleibt als historische Referenz erhalten. Abhängigkeiten, Lizenzen, Datenschutz und Geheimnisse sind vor weiteren Migrationen zu prüfen.

Dieser Arbeitsbereich enthält nun ein eigenständiges Compose-Projekt. Die Oberfläche wird aus `../NextLife/frontend` mit modulspezifischer Laufzeitkonfiguration aus dem privaten NextConfig gebaut. Jede Bereitstellung hat ein eigenes Netzwerk und einen eigenen Lebenszyklus. NextID wird über eine URL statt einer modulübergreifenden Compose-Abhängigkeit erreicht.

Der NextRole-Dienstcode wurde aus der NextLife-Arbeitskopie des Nutzers nach `service/` migriert.

Die Harran-Konfiguration wird ausschließlich in [NextConfig](https://github.com/human-centered-computing/nextconfig/tree/main/harran.edu.tr) verwaltet. Verwenden Sie dessen `scripts/module.sh`. Siehe [Migrationsherkunft](https://github.com/human-centered-computing/nextlife-framework/blob/main/migration-provenance.json). Die lokalen SSO/API-Prüfungen vom 30. November 2026 wurden als erfolgreich gemeldet; keine Produktionsumstellung wird behauptet. Implementierung und lokales Compose-Projekt verbleiben derzeit im Framework; Quellcodeübertragung und Validierung sind gesonderte Arbeiten. Dieses Repository belegt keine lauffähige Bereitstellung.

## Institution-wide module and permission catalog

Der Katalog umfasst 36 Framework-Produkte und neun verwandte Arbeitsbereiche: 45 Module und 229 Berechtigungsdefinitionen. NextConfig stellt den schreibgeschützt eingebundenen Katalog über `NEXTROLE_AUTHORIZATION_CATALOG` bereit. Fünf Standardaktionen je Modul sowie explizite NextOrg-Bereichs-/Routing- und NextRole-Zuweisungs-/Widerrufsrechte sind definiert. Bestehende NextID-Rollen bleiben erhalten. Geplante Berechtigungen implementieren keine Aktion und aktivieren keinen Dienst. Keine automatische Rollenzuweisung.

Web-Clients werden kanonischen Modulen zugeordnet; tatsächliche Client-/Rollen-IDs bleiben für Änderungen erhalten. Portalrollen bedeuten keinen allgemeinen Modulzugriff. Modulabweichungen werden abgelehnt; Zuweisung und Widerruf sind getrennt. Freigabeworkflow und zeitliche Vergabe sind nicht implementiert. Start aus NextConfig: `bash harran.edu.tr/NextRole/run.sh up -d --build`. Elf Diensttests und 41 gemeinsame Frontendtests bestanden; Prüfung vor Main-Merge erforderlich.
