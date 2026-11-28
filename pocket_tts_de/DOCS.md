# Pocket TTS Deutsch

Lokale deutsche Sprachausgabe mit [Kyutai Pocket TTS](https://kyutai.org/pocket-tts)
über den Rust-Server von
[marco-taylor/pocket-tts-german-wyoming](https://github.com/marco-taylor/pocket-tts-german-wyoming).

Beim ersten Start lädt die App das deutsche Modell und die Stimmen (einige
hundert MB) nach `/data`; danach läuft sie ohne Internet. Sobald der Dienst
bereit ist, meldet er sich bei Home Assistant als Wyoming-Dienst an.

## Streaming

Der Pocket-TTS-Server streamt seinen Ton, nimmt Text aber nur am Stück an. Ein
kleines Zwischenstück in der App (`stream_proxy.py`) nimmt den Text von Home
Assistant stückweise entgegen, gibt jeden fertigen Satz sofort an den Server
weiter und reicht den Ton als einen durchgehenden Strom zurück. So beginnt eine
lange Antwort eines Sprachmodells schon nach dem ersten Satz.

## Einstellungen

| Einstellung | Bedeutung |
|---|---|
| `voice` | Standardstimme (Standard: `juergen`). Jede Pipeline kann eine andere wählen. |
| `speed` | Sprechtempo 0,8–1,2. |
| `threads` | Rechenkerne 1–4; 2 ist auf einem N100/N150 ein guter Wert. |
| `quantize` | Kleineres Q8-Modell: schneller, kaum hörbarer Unterschied. |
| `normalize` | Deutsche Aufbereitung von Zahlen, Uhrzeiten und Einheiten. |
| `volume_db` | Lautstärke-Anhebung 0–20 dB (Standard 0). Pocket TTS spricht von sich aus leise (etwa −31 LUFS). Eine Anhebung macht die Stimme lauter, der weiche Begrenzer greift bei hohen Werten aber hörbar ein. Für lautere Ansagen ist meist die Ansage-Lautstärke des Lautsprechers (z. B. in Music Assistant) die sauberere Wahl. |
| `log_level` | Ausführlichkeit des Protokolls. |

## Voraussetzung

Ein Prozessor mit dem Befehlssatz der Intel-Gracemont-Kerne (N100, N150 und
neuer). In einer VM muss der CPU-Typ diese Befehle durchreichen (Proxmox:
`host`), sonst bricht das Programm mit „illegal instruction“ ab.

## Lizenzen

Server: MIT/Apache-2.0 (Lizenztexte im Image unter `/usr/share/licenses`).
Modell und Stimmen: Kyutai, CC BY 4.0 – sie werden nicht mit der App
ausgeliefert, sondern beim ersten Start geladen.
