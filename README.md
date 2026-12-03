# Esempi d'uso dei "Large Language Model" (LLM)

Esempi didattici che mostrano come utilizzare i "modelli di linguaggi" istanziati localmente con [Ollama](https://docs.ollama.com/), per mezzo della libreria Python ufficiale.

## Contenuti

Questa repository contiene due notebook, che illustrano altrettanti tipologie di LLM.

- [**Decision Models**](/decision_models.ipynb)
    - Tipi di domande:
        - Noul;
        - Choice;
        - Score.
    - Impiegare le risposte di un modello decisionale in un'applicazione;
    - Tradurre input testuali in chiamate di funzioni.
- [**Text Generation**](/text_generation.ipynb)
    - Inviare prompt a un modello;
    - Impostare un prompt di sistema;
    - Conversare col modello;
    - Output strutturati;
    - Esporre "tool" al modello;
    - Loop "agentico".

## Utilizzo

Il modo più conveniente di eseguire questi esempi è di creare un [Codespace](https://github.com/codespaces/).

1. Installare e aprire [VSCode](https://code.visualstudio.com/);
2. Premere `Ctrl+Shift+P` su Linux/Windows, oppure `Cmd+Shift+P` su MacOS;
3. Cercare e selezionare "*Codespaces: Create New Codespace...*";
4. Cercare e selezionare la repository `GianmarcoTurchiano/LLM-Examples`;
5. Selezionare il branch `main`;
6. Selezionare la macchina con `4 cores, 16 GB RAM, 32 GB storage`;
7. Attendere per qualche minuto che terminino i preparativi;
8. Aprire un notebook (`decision_models.ipynb` o `text_generation.ipynb`);
9. Quando viene chiesto di selezionare un "kernel", scegliere "*Python Environments...*" e poi "*Python 3.15.2*" (in `/usr/local/bin/python`).

Il tempo d'uso del Codespace è limitato (vengono concesse mensilmente 30 ore gratuite con la macchina da 4 core).
Ricordarsi di uscire dal Codespace quando non è in uso.

1. In VSCode, premere `Ctrl+Shift+P` su Linux/Windows, oppure `Cmd+Shift+P` su MacOS;
2. Cercare e selezionare "*Codespaces: Stop Current Codespace*";

Per ricollegarsi ai Codespace precedentemente creati:

1. Aprire VSCode;
2. Premere `Ctrl+Shift+P` su Linux/Windows, oppure `Cmd+Shift+P` su MacOS;
3. Cercare e selezionare "*Codespaces: Connect to Codespace...*";
4. Selezionare il Codespace desiderato.