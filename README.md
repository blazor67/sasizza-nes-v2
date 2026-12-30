# A Sasizza · NES · V2

Videoclip per NES ispirato ad *A Sasizza* di Brigantony. La console mostra le scene, sintetizza la voce e suona l’accompagnamento in tempo reale. Il video parte da solo e va in ciclo.

**[Releases](https://github.com/blazor67/sasizza-nes-v2/releases)** · [Compilazione](#compilazione) · [Grafica](#grafica) · [Audio e tempi](#audio-e-tempi)

Scegli la versione PAL per un NES europeo o NTSC per un NES americano. La cartuccia richiede MMC3 (mapper 4), 512 KiB di PRG ROM e 256 KiB di CHR ROM.

| Versione | Durata | NTSC | PAL |
|---|---|---|---|
| Completa | 3 min 36 s | `A-Sasizza-v2.nes` | `A-Sasizza-v2-PAL.nes` |
| No Intro | 3 min 31 s | `A-Sasizza-v2-No-Intro.nes` | `A-Sasizza-v2-No-Intro-PAL.nes` |

La variante **No Intro** si apre in macelleria alla prima nota del solo e conserva i titoli di coda. Per seguirla nella tabella delle scene, sottrai circa 4,44 secondi ai tempi indicati.

## Compilazione

Il repository contiene i sorgenti, il testo dei sottotitoli e le tabelle vocali `phonemes.npz`. Puoi compilare da una copia pulita del progetto, senza la V1, registrazioni audio o file video. La cartella `.work/` viene creata durante l’installazione degli strumenti o la compilazione. Puoi usare la stessa cartella per tutte le varianti, una alla volta.

### Preparazione

Usa **Python 3.10** e un assemblatore cc65. Se hai già `ca65` e `ld65` nel PATH, salta il comando `npm`. Altrimenti installa **Node.js 24 o successivo** con npm per usare la versione WebAssembly tramite `asm.mjs`.

Esegui i comandi dalla radice del progetto. Su Windows con PowerShell puoi usare l’interprete dell’ambiente virtuale direttamente.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd install --prefix .work --ignore-scripts --no-audit --no-fund romdev-toolchain-cc65@0.1.7
$env:OPENBLAS_NUM_THREADS = '1'
```

### Generare le ROM

Ogni comando genera una ROM nella cartella principale. Esegui solo quelli per le versioni che ti interessano.

```powershell
.\.venv\Scripts\python.exe -B build.py
.\.venv\Scripts\python.exe -B build.py --pal
.\.venv\Scripts\python.exe -B build.py --no-intro
.\.venv\Scripts\python.exe -B build.py --no-intro --pal
```

Su Linux e macOS usa `python3.10` per creare l’ambiente, `.venv/bin/python` per i comandi successivi, `npm` al posto di `npm.cmd` e `export OPENBLAS_NUM_THREADS=1` per impostare la variabile.

### Controlli facoltativi

Per eseguire tutti i test seguenti, genera prima le quattro ROM.

```powershell
.\.venv\Scripts\python.exe -B timing.py
.\.venv\Scripts\python.exe -B audit.py
.\.venv\Scripts\python.exe -B timing.py --no-intro
.\.venv\Scripts\python.exe -B audit.py --no-intro
```

La variante No Intro riparte ogni 12.688 quadri NTSC o 10.560 quadri PAL. Precarica la prima scena e abilita lo schermo dopo aver impostato i suoi banchi grafici. L’ultima scrittura PPU arriva al ciclo 2.125 per NTSC e 2.085 per PAL. Il margine di calcolo è lo stesso della versione completa.

## Dove guardare

| Tempo indicativo | Sequenza |
|---|---|
| 0:28 | Presa della salsiccia, polso e manica sollevata |
| 0:34 | Apertura delle braccia |
| 0:37 | Testa inclinata di tre quarti |
| 0:39 | I due macellai e la mannaia |
| 0:48 | Rotazione del volto durante il canto |
| 1:02 | Primo piano del tagliere |
| 1:35 | Passaggio dalle braccia aperte alle mani giunte |
| 1:46 | Nuova rotazione in primo piano |

## Grafica

Le scene sono un adattamento disegnato sulla griglia del NES. Le 59 mappe includono il nero, il cartello, i due macellai, le pose al banco, i dettagli della carne e i primi piani. Le pose si ripetono e alcuni stacchi sono interpretati liberamente. Il codice non richiede il file MP4 per ricostruire la grafica.

- `face.py` descrive mandibola, guance, orecchie, naso, palpebre, sopracciglia e copricapo. In primo piano ci sono nove angolazioni. La proiezione accorcia l'occhio lontano e inclina il volto intorno al collo.
- Le cinque forme delle labbra hanno uno sfondo trasparente. Il compilatore parte dal viso intatto per ciascuna forma, modifica solo i punti coperti dal disegno delle labbra e conserva il resto di ogni tile 8 × 8. La sagoma del naso viene verificata separatamente.
- `costume.py` disegna i contorni delle maniche dalla spalla al polsino, le pieghe dei gomiti e le mani in pose diverse. `market.py` disegna il negozio, i tagli di carne, la lama e le file di salsicce. `art.py` compone i vari piani. `build.py` stabilisce tempi e gesti.
- `tiles.py` sceglie una delle quattro palette per ogni cella 16 × 16 e raccoglie i motivi in 253 pagine CHR da 1 KiB. I gruppi di tile riutilizzano i disegni più frequenti. Dove lo spazio termina vengono approssimati i dettagli meno importanti. Questo si nota soprattutto sulle pieghe, sui contorni piccoli e nei colori adiacenti.
- La CPU aggiorna 128 byte a quadro nella nametable nascosta e la mostra dopo otto quadri. Il labiale ha una cadenza distinta. I cambi di banco nel corso del quadro consentono di usare tre insiemi di tile per inquadratura. Le righe di passaggio 72–79 e 152–159 conservano gli stessi motivi prima e dopo la commutazione. In basso il banco della bocca lascia posto ai caratteri dei sottotitoli.

## Audio e tempi

La partitura di `band.py`, gli eventi di `phonemes.npz`, la sintesi in `voice.py` e il testo in `lyrics.txt` provengono dalla V1. Il 6502 sintetizza la voce in tempo reale con impulsi, code sovrapposte, controllo del guadagno e rumore. Scrive il risultato nel DAC a 7 bit tramite `$4011`. I due pulse, il triangolo e il noise suonano la base. Gli aggiornamenti MMC3 occupano parte delle attese tra scritture al DAC. Le ROM funzionano senza traccia audio registrata, DPCM o chip sonori aggiuntivi.

| Misura | NTSC | PAL |
|---|---:|---:|
| Quadri per giro | 12.960 | 10.784 |
| Scritture DAC per quadro | 118 | 132 |
| Cicli CPU massimi stimati per quadro | 29.763 | 33.226 |
| Ultima scrittura ai registri PPU, ciclo massimo | 2.112 | 2.072 |
| Margine minimo stimato in cicli | 17 | 21 |

Il margine è stretto. Le prove sono state eseguite in emulazione. Resta da verificare su console e cartuccia fisiche il comportamento della commutazione video e dell'uscita analogica.

## Come funzionano le verifiche

`timing.py` esegue il codice macchina dell'NMI con py65 in 120 combinazioni per regione e controlla che i cambi di banco rimangano nelle due fasce previste. `audit.py` decodifica le ROM e verifica tutte le 48 pose cantate con cinque aperture della bocca in ciascuna regione. Controlla i pixel del naso e quelli esterni al labiale. Se le ROM della V1 sono presenti nella cartella accanto, confronta anche i comandi APU e vocali e i dati di sintesi.

### Prove facoltative con Libretro

Per queste prove servono i core esterni di FCEUmm o Nestopia. Su Windows, copia la DLL del core scelto in `.work/` e lancia solo i comandi corrispondenti. La compilazione e i controlli precedenti funzionano senza emulatori. `check.py` confronta il cursore e i comandi in RAM con quelli della ROM a ogni quadro dopo l'avvio. Con `--verify` confronta anche i pixel con la decodifica della ROM, usando la palette di default di FCEUmm e omettendo solo le righe di ritorno in fondo allo schermo dovute allo scorrimento verticale, da zero a tre. Con `--capture` scrive il video RGB e il WAV in `.work` e richiede circa 2,5 GB liberi.

```powershell
.\.venv\Scripts\python.exe -B check.py .work/fceumm_libretro.dll --verify --frames 12980
.\.venv\Scripts\python.exe -B check.py .work/fceumm_libretro.dll --verify --pal --frames 10800
.\.venv\Scripts\python.exe -B check.py .work/nestopia_libretro.dll --frames 12980
.\.venv\Scripts\python.exe -B check.py .work/nestopia_libretro.dll --pal --frames 10800
.\.venv\Scripts\python.exe -B check.py .work/fceumm_libretro.dll --no-intro --verify --frames 12708
.\.venv\Scripts\python.exe -B check.py .work/fceumm_libretro.dll --no-intro --verify --pal --frames 10580
```

Se hai anche le ROM della V1 nella cartella accanto, puoi ripetere il confronto sonoro. Esegui solo i primi quattro comandi del blocco precedente, sostituendo `--verify` con `--baseline` per FCEUmm e aggiungendo `--baseline` per Nestopia. La V1 deve trovarsi in `../sasizza-nes/` con i nomi `A-Sasizza.nes` e `A-Sasizza-PAL.nes`. Questa opzione legge le ROM della V1 e salva i risultati nella cartella di lavoro della V2. A parità di nucleo, regione e numero di quadri, gli hash SHA-256 dei campioni audio delle due versioni coincidono in tutti e quattro i confronti.
