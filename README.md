# Lokale deutsche Sprachausgabe für Home Assistant

Zwei Home-Assistant-Apps für lokale, deutsche Sprachausgabe über das
[Wyoming-Protokoll](https://github.com/rhasspy/wyoming) – so eingebunden wie
Piper oder Whisper. Beide laufen nur auf dem Prozessor (keine Grafikkarte) und
bereiten Zahlen, Uhrzeiten und Einheiten deutsch auf („21,3 Grad“ wird
„einundzwanzig Komma drei Grad“).

| App | Engine | Stimmen |
|---|---|---|
| [Pocket TTS Deutsch](pocket_tts_de) | [Kyutai Pocket TTS](https://kyutai.org/pocket-tts), Rust-Server von [marco-taylor/pocket-tts-german-wyoming](https://github.com/marco-taylor/pocket-tts-german-wyoming) | 27 offizielle deutsche Stimmen |
| [Supertonic 3 Deutsch](supertonic3_de) | [Supertonic 3](https://github.com/supertone-inc/supertonic), Rust-Server von [marco-taylor/supertonic3-tts-german-wyoming](https://github.com/marco-taylor/supertonic3-tts-german-wyoming) | 10 Stimmen (F1–F5, M1–M5) |

## Installation

1. In Home Assistant **Einstellungen → Apps → App-Store → ⋮ → Repositories**
   öffnen und `https://github.com/ThxGiving/ha-apps-tts` hinzufügen.
2. Eine der Apps installieren und starten. Beim ersten Start werden die Modelle
   heruntergeladen (einige hundert MB), das dauert ein paar Minuten.
3. Home Assistant meldet den neuen Wyoming-Dienst unter **Einstellungen →
   Geräte & Dienste**; nach dem Bestätigen steht die Sprachausgabe in den
   Sprachassistenten zur Auswahl.

## Voraussetzungen

- **amd64** mit AVX2. **Pocket TTS Deutsch** ist für Intel N100/N150 und neuere
  Prozessoren mit dem Befehlssatz der Gracemont-Kerne gebaut (u. a. AVX-VNNI);
  auf älteren Prozessoren startet es nicht. In einer VM muss der CPU-Typ diese
  Befehle durchreichen (Proxmox: `host`).
- Etwa 0,5 GB Arbeitsspeicher je App.

## Updates

Die Images werden hier mit GitHub Actions gebaut. Ein täglicher Lauf prüft, ob
es neue Versionen der Originalprojekte gibt; dann steigt die App-Version und
Home Assistant bietet das Update an.

## Lizenzen und Quellen

- Dieses Repository (App-Hüllen, Startskripte, Workflows): [MIT](LICENSE).
- Die Server-Programme gehören ihren Autoren und stehen unter ihren eigenen
  Lizenzen (MIT bzw. Apache-2.0); die Lizenztexte liegen in den Images unter
  `/usr/share/licenses` bzw. `/usr/share/doc/supertonic3-tts-german-wyoming/licenses`.
- **Modelle und Stimmen sind nicht in den Images enthalten.** Sie werden beim
  ersten Start direkt von den Originalquellen geladen und stehen unter deren
  Lizenzen:
  - Pocket TTS: Kyutai,
    [CC BY 4.0](https://huggingface.co/kyutai/pocket-tts-without-voice-cloning).
  - Supertonic 3: Supertone,
    [BigScience Open RAIL-M](https://huggingface.co/Supertone/supertonic-3/blob/3cadd1ee6394adea1bd021217a0e650ede09a323/LICENSE)
    – einschließlich seiner Nutzungsbeschränkungen.

Die Icons stammen aus den Projekten von Marco Taylor (MIT).

Dank an Kyutai, Supertone und Marco Taylor, auf deren Arbeit diese Apps nur
aufsetzen.
