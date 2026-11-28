## 1.2.3

- Der Klick zwischen den Sätzen ist wirklich weg: Er sitzt in den ersten 10 ms jeder Synthese (nicht am Ende). Der Proxy blendet jetzt den Anfang jeder Synthese über 60 ms ein, auch bei normalen (nicht gestreamten) Ansagen.

## 1.2.2

- Kein Klicken mehr zwischen den Sätzen: Der Pocket-TTS-Server hängt an jede Teilsynthese einen kurzen Tick an, der bei gestreamten Antworten nach jedem Satz zu hören war. Der Streaming-Proxy blendet das Ende jedes Satzes jetzt über 100 ms aus (in der Satzpause, die Sprache bleibt unverändert).

## 1.2.1

- Lautstärke-Anhebung standardmäßig aus (0 dB): Bei +14 dB greift der Begrenzer hörbar ein. Lautere Ansagen besser über die Ansage-Lautstärke des Lautsprechers einstellen.

## 1.2.0

- Lautere Sprachausgabe: Neue Einstellung „Lautstärke-Anhebung“ (Standard +14 dB). Ansagen und Antworten waren mit etwa −31 LUFS viel leiser als Musik; jetzt etwa −17 LUFS. Ein weicher Begrenzer hält die Spitzen unter −1 dBFS.

## 1.1.1

- Behebt den Start von 1.1.0: vollständiges Python statt python3-minimal (dort fehlt asyncio).

## 1.1.0

- Text-Streaming: Längere Antworten (z. B. von ChatGPT) werden Satz für Satz gesprochen, sobald der erste Satz da ist, statt erst nach der ganzen Antwort. Die App meldet sich bei Home Assistant als streamingfähig.

## 1.0.2

- Neues Icon auch in bestehenden Installationen.

## 1.0.1

- Meldet die Sprache als „de“ und „de-DE“: Pipelines und Automationen mit „de“ funktionieren jetzt (vorher blieb die Anfrage hängen).
- Eigenes Icon und Logo, gut erkennbar auch auf hellem Hintergrund.

## 1.0.0

- Erste Version: marco-taylor/pocket-tts-german-wyoming 550627d, deutsche Stimmen, Wyoming-Anmeldung bei Home Assistant.
