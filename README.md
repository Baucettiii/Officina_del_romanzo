# Officina del Romanzo

(Sorry guys, Italian only so far)

Strumento in un solo file HTML per pianificare e tenere traccia di un racconto o romanzo: progetto, personaggi, luoghi, oggetti, mondi, linee narrative, scene, scaletta e bacheca. Genera i prompt per far scrivere, aggiornare e rivedere le scene da un'IA. La prosa resta fuori dallo strumento.

## Installazione, si fa per dire

**[Apri l'Officina del Romanzo](https://baucettiii.github.io/Officina_del_romanzo/)** (CTRL+click per aprire in un nuovo TAB)

Oppure **[scarica il file](https://baucettiii.github.io/Officina_del_romanzo/scarica.html)** e aprilo dal tuo computer come una normale pagina web.

Pensato per Chrome o Edge su computer.

## Versione con server locale (Windows): anche la prosa

Con un piccolo server Python che gira sul tuo computer, l'Officina gestisce anche il testo delle scene:

- ogni libro è una cartella dentro `libri/`, con le schede in un file `.json` e la prosa in `manoscritto/`, **un file `.md` per scena**;
- scrivi nella scheda **Testo** di ogni scena (anche a schermo intero) oppure con **Obsidian** o qualsiasi editor: il programma si accorge delle modifiche;
- le parole si contano da sole;
- con **Git** installato, uno **storico delle versioni** per ogni scena, da consultare e ripristinare.
- per spostare un libro, prosa compresa, tra questa versione e un'altra: **Dati → Esporta backup**, poi **Importa** dall'altra parte.

**[Scarica Officina.zip](https://github.com/Baucettiii/Officina_del_romanzo/raw/main/Officina.zip)**, scompattalo dove vuoi e fai doppio clic su `avvia_officina.bat`. Serve Python 3; Git è facoltativo. Le istruzioni sono nel file `LEGGIMI.txt`.

Il server usa solo la libreria standard di Python, risponde solo al tuo computer (127.0.0.1), legge e scrive solo nella cartella `libri` e non si collega a internet.

## Uso

Non c'è ancora un manuale, ma per avere qualche indizio su come funziona, al primo avvio si può scegliere di caricare dei dati di prova (DEMO) liberamente tratti da "L'Isola del Tesoro"

## Limitazioni

- La UI è cresciuta a strati e non è ancora completamente ottimizzata
- Leggete bene qua sotto dove e come sono memorizzati i dati: tutti i backup sono a carico vostro

## Dove sono memorizzati i tuoi dati

I dati sono salvati sul tuo computer, e da nessun'altra parte.

- Il programma salva nella memoria del tuo browser.
- Da Dati → File del libro puoi salvare ogni libro in un file `.json` nella cartella che scegli: si aggiorna da solo a ogni modifica. Per cambiare libro apri un altro file.
- Da Dati → Backup su file puoi far salvare copie periodiche in `.md`, leggibili, in una cartella a scelta.

Il programma è tutto contenuto in un file: una volta caricato nel tuo browser come una normale pagina web e lì rimane: niente server, niente statistiche o cookies.

## Licenza

[Creative Commons Attribuzione 4.0 (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/deed.it), vedi il file `LICENSE`.

Puoi usare, copiare, modificare e ridistribuire il programma liberamente, anche per scopi commerciali. Se lo ridistribuisci o ne pubblichi una versione modificata, devi citare l'autore in modo visibile, con il link all'originale, per esempio:

> Basato su [Officina del Romanzo](https://github.com/Baucettiii/Officina_del_romanzo) di Baucettiii, licenza CC BY 4.0.

Quello che scrivi con il programma è tuo. Il programma è fornito così com'è, senza garanzie: tieni sempre un backup del tuo libro.

## Licenze dei caratteri

Il file incorpora i caratteri IBM Plex Sans, IBM Plex Mono e Literata, distribuiti con licenza SIL Open Font License 1.1. I testi delle licenze sono nella cartella `licenze-caratteri`.
