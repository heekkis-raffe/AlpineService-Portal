# Persönliches Arbeitsjournal

- Name: Esma Deniz Altun
- Rolle: Person 7 – Monitoring, Betrieb und Fehlersuche
- Modul: 169

## Arbeitseinträge


| Datum | Aufgabe | Vorgehen | Ergebnis | Zeitaufwand |
|---|---|---|---|---|
| 12.12.2026 | Doku der anderen lesen und mit der Aufgabenverteilung vergleichen | Dokumentation und Nachweise von Martin (Netzwerk, Sicherheit), Tamara (Datenbank) und Okubay (API) gelesen. Meine Aufgaben mit der offiziellen Aufgabenverteilung (PDF) abgeglichen. | Liste, was in Betrieb, Troubleshooting und Störungsprotokoll gehört. Offene Punkte gesammelt.
| 12.12.2026 und 14.12.2026 | Gerüst der Betriebsdokumentation erstellt: Eigenen Branch feature/person-7-monitoring von dev erstellt. Die Dateien docs/07-monitoring-betrieb.md, docs/troubleshooting.md und docs/stoerungsprotokoll.md angelegt und mit den zum jeweiligen Zeitpunkt verfügbaren Informationen vorbereitet. Offene Punkte wurden dokumentiert und werden nach Vorliegen weiterer Informationen ergänzt. | Entwurf am 12.12. erstellt, Commit `ca1367b` am 13.12. auf GitHub gepusht. 
| 13.12.2026 | Einzeltest API (Teil von Okubay) | Image `alpineservice/api:1.0.0` aus `api/Dockerfile` gebaut. Container mit `--read-only`, `--cap-drop ALL`, `no-new-privileges`, `--memory 256m`, `--cpus 0.5` gestartet. `/health`, `/ready`, Healthcheck, Benutzer, `docker stats` und Log geprüft. | `evidence/monitoring/einzeltest-api-01-health-limits.txt`: `(healthy)`, `/health` 200, `/ready` 503 ohne Datenbank, Benutzer `appuser`, 54.6 MiB im Leerlauf. 
| 14.12.2026 | Nachweise und Doku ergänzt | Nachweisdateien mit `git add` und `git commit` gesichert. Danach Doku mit den Messwerten und Verweisen auf die Nachweise ergänzt, `compose.yaml` aus `main` geprüft (enthält erst `db`). | Commits `187764a` (Nachweise) und `46c1e82` (Doku mit Messwerten), beide gepusht. 

## Probleme und Lösungen

| Problem | Lösung |
|---|---|
| `git push` fragte nach einem Passwort und lehnte es ab. | GitHub verlangt einen Personal Access Token (Scope `repo`) statt des Passworts. Neuen Token erstellt und beim `Password`-Prompt eingegeben. |
| Meine Limit-Datei für `docker compose` meldete `additional properties 'deploy', 'resources', 'limits' not allowed`. | Beim Einfügen ins Terminal ging die Einrückung der YAML-Datei verloren. Datei stattdessen mit `printf` in einer Zeile erzeugt und mit `cat` kontrolliert. |
| Ein mehrzeiliger Befehl in Klammern blieb hängen (Prompt `>`). | Beim Einfügen fehlte die letzte Zeile mit `)`. Zeile von Hand eingetippt, Befehl lief durch. |
| In der Kopfzeile meiner Doku stand noch ein Platzhalter für den Namen. | Mit `sed` ersetzt. Vor dem Push `git commit --amend --no-edit`, danach auf GitHub geprüft. |
| Ich ordnete die `compose.yaml` in `main` der falschen Person zu. | Mit `git log` den Autor und den Commit geprüft (`96b01f5`, `kurkirman`) und die Doku korrigiert. Aussagen nur noch aus Belegen übernehmen. |

## Reflexion

Während dieser Arbeit konnte ich praktische Erfahrungen im Bereich Monitoring, Betrieb und Fehlersuche sammeln. Ich habe gelernt, mit Docker-Containern zu arbeiten und deren Zustand mit Healthchecks, Logs und Monitoring-Befehlen zu überwachen. Durch die Tests an der Datenbank und der API konnte ich den CPU- und Speicherverbrauch analysieren, Limits prüfen sowie Backup- und Restore-Vorgänge durchführen und dokumentieren. Zudem habe ich gelernt, Nachweise strukturiert zu erfassen und die Ergebnisse nachvollziehbar festzuhalten.

Auch der Umgang mit Git und GitHub wurde für mich verständlicher. Ich habe auf einem eigenen Branch gearbeitet, Commits erstellt, Änderungen auf GitHub hochgeladen und die Nachweise für meine Tests im Repository dokumentiert. Eine Herausforderung war, dass einige Aufgaben voneinander abhängig waren. Dadurch konnten gewisse Arbeiten nicht vollständig abgeschlossen werden, weil nicht alle benötigten Komponenten oder Informationen rechtzeitig verfügbar waren. Aus diesem Grund konnte ich die Frontend-Tests sowie den vollständigen Systemtest mit allen Services nicht durchführen. Ich habe deshalb die Teile umgesetzt und dokumentiert, die mit den vorhandenen Informationen und Services möglich waren, und offene Punkte entsprechend festgehalten.

Insgesamt habe ich gelernt, wie wichtig eine gute Zusammenarbeit und die rechtzeitige Bereitstellung von Komponenten in einem Teamprojekt sind. Gleichzeitig konnte ich mein Verständnis für Monitoring, Ressourcenüberwachung, Backup und Restore sowie die Analyse von Fehlern und Logdateien verbessern. Durch die praktischen Tests habe ich die theoretischen Inhalte des Moduls besser verstanden und angewendet.
