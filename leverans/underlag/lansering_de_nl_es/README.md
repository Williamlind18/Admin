# Verktyg: lanseringen på tyska, nederländska och spanska (2026-12-21)

Hur de 15 prisfria lanseringsannonserna i `leverans/lansering_de/`, `lansering_nl/` och `lansering_es/` byggdes. Skripten
pekar på arbetsmappen `launch/` i sessionens scratchpad; byt sökvägen `W` om de körs igen.

## Röst (ElevenLabs `eleven_v4`, ett flöde med en nod per stycke)

- `paras.json`: meningarna i varje stycke (5–8 meningar, samma indelning som den svenska) per annons.
- `voices.json`: röst per språk och typ, och vilken typ varje annons har.
- `predict.py`: förutsäger styckets längd mot det svenska från stavelser och röstens uppmätta takt
  (stavelser/s: kvinna de 4,91, nl 4,69, es 5,72; man de 4,45, nl 4,72, es 6,06).
- `mkupdates.py`, `relabels.py`: uppdateringslistor för noderna (prompt = styckets text, full `model_parameters`).
- `fetch.py STATUS.json`: hämtar tagningarna ur ett `creative_get_flow_run_status`-svar och känner igen dem på texten.
- `voice.py LANG KEY [--build]`: delar tagningen i meningar, lägger varje mening på den svenska meningens start och kör
  spärren `check_vo_flow` (ingen överlappning, högst 0,5 s från bilden, pauser som i svenskan, tempo 1,00–1,075).
- `needs.py`, `compact.py`, `reest.py`, `setlines.py`: hittar meningar som är för långa eller korta mot den svenska
  platsen, skriver om dem och uppskattar det nya stycket innan det spelas in igen. Fem omgångar behövdes innan alla 45
  klarade spärren (`gate_lines.txt`).

## Bild

- `added.py`, `labscan.py`: vad den svenska leveransen lade till ovanpå releasefilmen (skyltar utanför undertextbandet).
- `relabel.py`, `retext.py`: bygger om en svensk vit skylt på ett annat språk, bildruta för bildruta.
- `fmap.py`: vilken originalbild varje svensk bild motsvarar (A3 C1: `video5` med 3,77 s bortklippt vid 155,5 s).
- `lama_fast.py`: LaMa på halv upplösning i undertextbandet (cirka 5 gånger snabbare; de nya undertexterna hamnar på
  samma plats). Användes för att ta bort de svenska undertexterna ur A5 C2 och A5 C5.
- `a5c5_detect_sv_spans.py`: hittar när varje svensk grafik syns i A5 C5 genom att jämföra bilden med den svenska PNG:n.
- `a5c5_build_overlays.py` + `a5c5_texts.json`: A5 C5:s grafik på tyska, nederländska och spanska (samma geometri som
  den svenska och norska byggaren `video33_build_ov33*.py` @ `claude/focused-hamilton-930j6d`).
- `a5c5_spec.py`: lägger grafiken på de svenska tiderna; erbjudandekorten byter på det egna språkets meningsstarter.
- `a5c5_capshift.py`: flyttar undertexterna till höjd 0,78 medan sms:et syns, som i den svenska.
- `card_a2c4.py`: A2 C4:s slutkort.

## Ljud och rendering

- `bed_align.py`: lägger musiken i samma läge som i den svenska annonsen (loopar: A1 C3 53,058 s, A3 C2 53,325 s,
  A3 C3 55,577 s, A5 C5 136,0 s).
- `finish_audio.sh LANG KEY BED Y`: röst → undertexter (1–3 ord, Montserrat ExtraBold) → mix med musiken i svensk nivå,
  ljudstyrka matchad mot den svenska.
- `render_ov.py LANG KEY BASE`: ren film + grafik + undertexter, x264 med ett tak så att filen blir under cirka 92 MB.
