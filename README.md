# Officina del Romanzo

(Sorry guys, Italian only so far)

Utility per pianificare, tenere traccia e scrivere un racconto o un romanzo: progetto, personaggi, luoghi, oggetti, mondi, linee narrative, scene, scaletta, bacheca e, se vuoi, anche la prosa. Prepara i prompt per far scrivere, aggiornare e rivedere le scene da un'IA.

## Cosa fa

- **Scene e capitoli** in una scheda dettagliata, in **scaletta** o in **bacheca**.
- **Personaggi, luoghi, oggetti e mondi**, con lo stato di ogni personaggio che passa da una scena alla successiva.
- **Linee narrative**: le domande aperte per il lettore, dove si aprono e dove si chiudono.
- **Svolte e flashback**: il contesto che cambia da un punto della storia in poi, le scene ambientate nel passato.
- **Prompt per l'IA**: stesura della scena, scomposizione in attimi da sviluppare in prosa (o domande per scriverli da sé), aggiornamento delle schede dopo la stesura, revisione. Più i prompt per illustrare le scene (SDXL e Nano Banana).
- **Controlli**: segnala buchi e incoerenze, per esempio linee chiuse prima di aprirsi o stati da ricontrollare.
- **Prosa** (con il server locale): un file `.md` per scena, scrivibile anche con Obsidian, con lo storico delle versioni.

## Come usarla

### Nel browser, senza installare nulla

**[Apri l'Officina del Romanzo](https://baucettiii.github.io/Officina_del_romanzo/)** (CTRL+click per aprire in un nuovo TAB)

Oppure **[scarica il file](https://baucettiii.github.io/Officina_del_romanzo/scarica.html)** e aprilo dal tuo computer come una normale pagina web.

Hai tutto tranne la prosa: schede, scaletta, bacheca, prompt. Pensato per Chrome o Edge su computer.

### Con il server locale (Windows) puoi scrivere anche la prosa

**[Scarica Officina.zip](https://github.com/Baucettiii/Officina_del_romanzo/raw/main/Officina.zip)**, scompattalo dove vuoi e fai doppio clic su `avvia_officina.bat`. Serve Python 3; Git è facoltativo. Le istruzioni sono nel file `LEGGIMI.txt`.

- Ogni libro è una cartella dentro `libri/`: le schede in un file `.json`, la prosa in `manoscritto/`, **un file `.md` per scena**.
- Scrivi nella scheda **Stesura** di ogni scena, anche a schermo intero, oppure con **Obsidian** o qualsiasi editor: il programma si accorge delle modifiche in pochi secondi.
- Le parole si contano da sole.
- Con **Git** installato, uno **storico delle versioni** per ogni scena, da consultare e ripristinare.
- La cartella è portabile: nessun percorso fisso, la sposti dove vuoi.

Il server usa solo la libreria standard di Python, risponde solo al tuo computer (127.0.0.1), legge e scrive solo nella cartella `libri` e non si collega a internet.

## Primi passi

Non c'è ancora un manuale. Al primo avvio puoi caricare una **demo** liberamente tratta da *L'isola del tesoro*: scene in stati diversi, personaggi, linee, una svolta e un flashback già compilati. La cancelli quando vuoi con «Inizia il tuo libro».

Il percorso tipico:

1. **Progetto**: titolo, genere, narratore, tempo verbale, premessa, regole di stile.
2. **Personaggi, luoghi, oggetti**: quanto basta per cominciare, il resto si aggiunge strada facendo.
3. **Scene**: in breve, momenti dello svolgimento, come finisce. La scaletta e la bacheca servono a riordinarle.
4. **Prompt**: lo copi e lo dai alla tua IA, oppure scrivi tu nella scheda Stesura.
   **Attimi**: se vuoi scrivere tu, l'IA scompone la scena in attimi brevissimi (cosa vede, sente, pensa e fa il personaggio) da sviluppare in prosa; oppure ti fa le domande giuste per trovarli da solo.
5. **Aggiornamento**: dopo aver scritto, il prompt di aggiornamento aiuta a compilare riassunto, stati dei personaggi in uscita, linee aperte e chiuse.
6. **Revisione**: un parere da editor sulla scena, quando lo vuoi.

## Dove sono i tuoi dati

Sul tuo computer, e da nessun'altra parte.

- **Nel browser**: il programma salva nella memoria del browser. Da **Dati → File del libro** puoi salvare ogni libro in un file `.json` nella cartella che scegli, aggiornato a ogni modifica; per cambiare libro apri un altro file.
- **Con il server locale**: tutto nella cartella `libri`, schede e prosa, più lo storico in Git.
- **Backup**: da **Dati → Backup su file** il programma salva copie periodiche in `.md`, leggibili, in una cartella a scelta. Da **Dati → Esporta** scarichi un backup completo quando vuoi.

Il programma non usa server esterni, statistiche o cookie: i caratteri sono incorporati nel file e niente viene inviato in rete.

## Spostare un libro

Da una parte **Dati → Esporta backup (.md)**, dall'altra **Dati → Importa**. Il backup contiene tutto, prosa compresa: importandolo nella versione con il server, il programma ricrea un file per scena. Nella versione solo browser la prosa non si può salvare, e il programma lo segnala.

Da **Dati → Manoscritto (.md)** esporti tutto il testo in ordine di scaletta, con i capitoli.

## Limitazioni

- La UI è cresciuta a strati e non è ancora completamente ottimizzata.
- Leggete bene sopra dove e come sono memorizzati i dati: tutti i backup sono a carico vostro.
- Il server locale è pensato per Windows (lo script di avvio è un `.bat`); su Mac e Linux si avvia a mano con `python3 officina_server.py`.

## Licenza

[Creative Commons Attribuzione 4.0 (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/deed.it), vedi il file `LICENSE`.

Puoi usare, copiare, modificare e ridistribuire il programma liberamente, anche per scopi commerciali. Se lo ridistribuisci o ne pubblichi una versione modificata, devi citare l'autore in modo visibile, con il link all'originale, per esempio:

> Basato su [Officina del Romanzo](https://github.com/Baucettiii/Officina_del_romanzo) di Baucettiii, licenza CC BY 4.0.

Quello che scrivi con il programma è tuo. Il programma è fornito così com'è, senza garanzie: tieni sempre un backup del tuo libro.

## Licenze dei caratteri

Il file incorpora i caratteri IBM Plex Sans, IBM Plex Mono e Literata, distribuiti con licenza SIL Open Font License 1.1. I testi delle licenze sono nella cartella `licenze-caratteri`.
