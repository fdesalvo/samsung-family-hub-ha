# Samsung Family Hub Extended

Integrazione Home Assistant sperimentale per frigoriferi Samsung Family Hub,
basata sulle API cloud SmartThings.

> Stato: sperimentale. Provata inizialmente con Samsung RS90F66BEF.

## Funzioni

- Temperatura frigorifero e freezer
- Setpoint frigorifero e freezer
- Stato separato delle porte
- Power Cool e Power Freeze
- Fabbricatori di ghiaccio esposti da SmartThings
- Energia mensile e potenza istantanea
- Stato filtro acqua

## Installazione tramite HACS

1. Aprire HACS.
2. Aprire il menu con i tre puntini.
3. Selezionare **Repository personalizzati**.
4. Inserire `https://github.com/fdesalvo/samsung-family-hub-ha`.
5. Selezionare la categoria **Integrazione**.
6. Installare **Samsung Family Hub Extended**.
7. Riavviare Home Assistant.
8. Aprire **Impostazioni → Dispositivi e servizi → Aggiungi integrazione**.
9. Cercare **Samsung Family Hub Extended**.

## Token SmartThings

La configurazione richiede un Personal Access Token SmartThings capace di leggere
i dispositivi, leggerne lo stato ed eseguire comandi. Non pubblicare mai il token.

## Limitazioni note

- Versione iniziale costruita sul profilo del Samsung RS90F66BEF.
- Alcune capability possono cambiare tra modelli o regioni.
- View Inside e apertura automatica delle porte non sono ancora implementati.
