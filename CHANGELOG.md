# Changelog

Alle bemerkenswerten Änderungen dieses Projekts werden in dieser Datei dokumentiert.


## [Unreleased]
### Sicherheit (2026-12-06)
- Konfigurations-Log maskiert Passwörter, Schlüssel und Benutzernamen (vorher Klartext in jedem Lauf).

### Geändert (2026-12-05)
- Nachrichten werden mit `preview=true` abgerufen: Der Bilderkanal wird in der Hermine-App **nicht mehr als gelesen markiert**. Verifiziert: Ungelesen-Zähler bleibt unverändert, Dateischlüssel und Downloads in voller Auflösung funktionieren weiter. Altes Verhalten per `HERMINE_MARK_READ=true`.

### Fixed
- Kein neues Gerät mehr pro Woche: Die `device_id` wird dauerhaft gespeichert und nie
  mehr verworfen. Abgelaufene `client_key`s werden mit derselben `device_id` erneuert
  (höchstens 1 Re-Login pro Lauf). Altes Sessionformat (v1 mit `expires_at`) wird übernommen.
- Optional `HERMINE_DEVICE_ID` zum Festpinnen der Geräte-ID.
- Session-Datei wird mit Rechten 0600 geschrieben.
- Gemeinsame Session mit hermine-assist (`HERMINE_SESSION_FILE`, Verzeichnis-Mount): Der Server akzeptiert
  pro Gerät nur den neuesten client_key. Vor einem Re-Login wird ein neuerer Key aus der Datei übernommen.
  Fremde Felder bleiben beim Speichern erhalten, Schreiben atomar.

## [1.2.0] - 2026-01-18

### Dokumentation
- Vollständige Dokumentation der Verschlüsselungsfunktionalität (HERMINE_ENCRYPTION_KEY)
- Vollständige Liste aller CLI-Befehle inkl. `show-template-help`
- Erweiterter Troubleshooting-Bereich für verschlüsselte Dateien
- Aktualisierte Projektstruktur mit crypto-Modul
- Verbesserte Dokumentation der Pfad-Templates

### Verbesserungen
- Verbessertes docker-compose.yml:
  - Named Volumes für bessere Persistenz
  - Healthcheck für Container-Monitoring
  - Resource Limits (CPU/Memory)
  - Dedicated Network
  - PYTHONUNBUFFERED für besseres Logging

### Wartung
- Aktualisierung der Version auf 1.2.0
- Datum auf 2026-01-18 aktualisiert

## [1.1.0] - 2026-01-16

### Hinzugefügt
- Intelligente Duplikat-Erkennung (File-ID + SHA256-Hash)
- Parallele/asynchrone Downloads mit konfigurierbarer Concurrency
- SQLite-Manifest für Download-Tracking und Statistiken
- Konfigurierbare Pfad-Templates mit Platzhaltern
- Nextcloud WebDAV Auto-Upload Integration
- CLI-Tools: list-channels, list-senders, stats, show-template-help
- Exponential-Backoff Retry-Logik mit Fehlerlogging
- Docker- und Docker Compose-Unterstützung
- Umfangreiche Dokumentation (README, INSTALL, Makefile)

### Verbesserungen
- Robustes Error-Handling und Graceful Degradation
- Memory-effiziente Chunk-basierte Downloads
- Metadata-Extraktion (Sender, Timestamps)
- Strukturierte Logging-Ausgabe mit Farbcodierung
- MIME-Type Filterung und Dateisize-Limits
- SSL-Verifikation optional

### Sicherheit
- Environment-Variable basierte Konfiguration (keine hartcodierten Credentials)
- Sichere Dateioperationen mit Sanitization
- Validierung von Eingaben

## [1.0.0] - 2026-01-01

### Hinzugefügt
- Initial Release
- Basis Download-Funktionalität
- Hermine API Client
- Konfigurationsmanagement
