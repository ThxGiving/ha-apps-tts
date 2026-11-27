# Supertonic 3 Deutsch

Lokale deutsche Sprachausgabe mit [Supertonic 3](https://github.com/supertone-inc/supertonic)
über den Rust-Server von
[marco-taylor/supertonic3-tts-german-wyoming](https://github.com/marco-taylor/supertonic3-tts-german-wyoming).

Beim ersten Start lädt die App Modell und Stimmen (etwa 380 MiB) nach `/data`;
danach läuft sie ohne Internet. Sobald der Dienst bereit ist, meldet er sich
bei Home Assistant als Wyoming-Dienst an. Die Wiedergabe beginnt schon, während
der Rest noch berechnet wird (Streaming).

## Einstellungen

| Einstellung | Bedeutung |
|---|---|
| `voice` | Standardstimme: F1–F5 (weiblich), M1–M5 (männlich). |
| `speed` | Sprechtempo 0,8–1,2. |
| `steps` | Rechenschritte 5–12: mehr ist etwas sauberer, aber langsamer. |
| `threads` | Rechenkerne 1–4. |
| `streaming` | Ausgabe Satz für Satz, statt erst alles zu berechnen. |
| `prefill_ms` | So viel Audio (ms) wird gesammelt, bevor die Wiedergabe beginnt; kleiner = schneller. |
| `german_normalization` | Deutsche Aufbereitung von Zahlen, Uhrzeiten und Einheiten. |
| `log_level` | Ausführlichkeit des Protokolls. |

## Lizenzen

Server: MIT (Lizenztexte im Image unter
`/usr/share/doc/supertonic3-tts-german-wyoming/licenses`). Modell und Stimmen:
Supertone, [BigScience Open RAIL-M](https://huggingface.co/Supertone/supertonic-3/blob/3cadd1ee6394adea1bd021217a0e650ede09a323/LICENSE)
mit Nutzungsbeschränkungen – sie werden nicht mit der App ausgeliefert, sondern
beim ersten Start geladen.
