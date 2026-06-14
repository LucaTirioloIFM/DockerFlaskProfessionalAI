# Docker Flask Professional

Progetto di esempio per eseguire un'applicazione **Flask** dentro **Docker**, usando:

* **Flask** come framework web;
* **Gunicorn** come application server Python;
* **NGINX** come reverse proxy;
* **Docker Compose** per avviare più container insieme.

---

# Struttura del progetto

```text
DockerFlaskProfessional/
├── app/
│   └── app.py
├── Dockerfile
├── docker-compose.yml
├── nginx.conf
└── requirements.txt
```

---

# Teoria generale

## Obiettivo dell'architettura

L'obiettivo è eseguire una piccola applicazione Flask in un ambiente più vicino a quello di produzione.

In sviluppo si potrebbe avviare Flask direttamente con:

```bash
python app.py
```

Tuttavia, in produzione questa non è la soluzione ideale.

Una struttura più corretta è:

```text
Client -> NGINX -> Gunicorn -> Flask App
```

---

# Ruolo dei componenti

## Flask

**Flask** è il framework web Python.

Nel nostro progetto contiene:

* gli endpoint HTTP;
* la logica applicativa;
* le risposte restituite al client.

Esempio:

```python
@app.route("/salutami")
def salutami():
    return "Ciao Andrea"
```

Flask però non dovrebbe essere esposto direttamente su Internet in produzione.

---

## Gunicorn

**Gunicorn** è un application server Python.

Serve per eseguire l'app Flask in modo più robusto rispetto al server di sviluppo integrato.

Nel nostro caso viene avviato dal container Python con questo comando:

```bash
gunicorn --bind 0.0.0.0:8000 app.app:app
```

La parte:

```text
app.app:app
```

significa:

```text
cartella app / file app.py / variabile Flask chiamata app
```

Quindi Gunicorn cerca:

```python
app = Flask(__name__)
```

dentro il file:

```text
app/app.py
```

---

## NGINX

**NGINX** è usato come reverse proxy.

Riceve le richieste HTTP dal browser o da Postman e le inoltra al container Flask/Gunicorn.

Il flusso è:

```text
Browser/Postman
    ↓
NGINX :80
    ↓
Gunicorn :8000
    ↓
Flask App
```

NGINX è utile perché può gestire:

* reverse proxy;
* file statici;
* caching;
* compressione;
* SSL/TLS;
* header HTTP;
* rate limiting;
* sicurezza;
* bilanciamento del carico.

Nel nostro progetto NGINX ascolta sulla porta `80` ed espone l'applicazione su:

```text
http://localhost/
```

---

## Docker

**Docker** permette di eseguire l'applicazione dentro container isolati.

Un container è un ambiente leggero che contiene tutto ciò che serve per eseguire un servizio.

Nel nostro caso abbiamo due container principali:

```text
flask_app
nginx
```

Il container `flask_app` contiene Python, Flask e Gunicorn.

Il container `nginx` contiene NGINX e inoltra le richieste verso `flask_app`.

---

## Dockerfile

Il `Dockerfile` descrive come costruire l'immagine Docker dell'app Flask.

Esempio:

```dockerfile
FROM python:3.12-slim

WORKDIR /project

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app.app:app"]
```

Significato delle istruzioni principali:

```text
FROM python:3.12-slim
```

Usa un'immagine Python leggera come base.

```text
WORKDIR /project
```

Imposta la cartella di lavoro interna al container.

```text
COPY requirements.txt .
```

Copia il file delle dipendenze dentro il container.

```text
RUN pip install --no-cache-dir -r requirements.txt
```

Installa Flask e Gunicorn.

```text
COPY app ./app
```

Copia il codice dell'applicazione.

```text
EXPOSE 8000
```

Documenta che il container usa la porta `8000`.

```text
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app.app:app"]
```

Comando eseguito quando parte il container.

---

## Docker Compose

Docker Compose serve per avviare più container con un solo comando.

Nel nostro caso avvia:

* il container Flask/Gunicorn;
* il container NGINX.

Esempio di `docker-compose.yml`:

```yaml
services:
  flask_app:
    build: .
    container_name: flask_app
    expose:
      - "8000"

  nginx:
    image: nginx:1.27-alpine
    container_name: nginx
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf:ro
    depends_on:
      - flask_app
```

La sezione:

```yaml
flask_app:
  build: .
```

dice a Docker Compose di costruire l'immagine Flask usando il `Dockerfile` presente nella cartella corrente.

La sezione:

```yaml
nginx:
  image: nginx:1.27-alpine
```

usa un'immagine già pronta di NGINX.

La parte:

```yaml
ports:
  - "80:80"
```

espone la porta `80` del container NGINX sulla porta `80` del PC.

La parte:

```yaml
depends_on:
  - flask_app
```

indica che NGINX deve partire dopo il container Flask.

---

## nginx.conf

Il file `nginx.conf` configura NGINX come reverse proxy.

Esempio:

```nginx
server {
    listen 80;

    server_name localhost;

    location / {
        proxy_pass http://flask_app:8000;

        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

La parte più importante è:

```nginx
proxy_pass http://flask_app:8000;
```

Significa che NGINX inoltra le richieste al servizio Docker chiamato `flask_app`, sulla porta `8000`.

Docker Compose crea automaticamente una rete interna, quindi NGINX può raggiungere il container Flask usando il nome del servizio:

```text
flask_app
```

---

# Avvio dell'applicazione

Dalla cartella principale del progetto, dove si trova `docker-compose.yml`, eseguire:

```bash
docker compose up --build
```

Questo comando:

* costruisce l'immagine Docker dell'app Flask;
* installa le dipendenze Python;
* avvia Gunicorn;
* avvia NGINX;
* collega NGINX al container Flask;
* espone l'applicazione su `http://localhost`.

---

# Avvio in background

Per avviare i container senza tenere occupato il terminale:

```bash
docker compose up --build -d
```

L'opzione `-d` significa detached mode, cioè esecuzione in background.

---

# Verifica dei container attivi

```bash
docker ps
```

Dovresti vedere almeno due container:

```text
flask_app
nginx
```

---

# Test dell'applicazione

Aprire il browser o Postman e chiamare:

```text
http://localhost/
```

```text
http://localhost/salutami
```

```text
http://localhost/provanuovo
```

Il flusso della richiesta è:

```text
Browser/Postman
    ↓
NGINX
    ↓
Gunicorn
    ↓
Flask
```

---

# Visualizzare i log

Per vedere tutti i log:

```bash
docker compose logs
```

Per vedere i log in tempo reale:

```bash
docker compose logs -f
```

Per vedere solo i log dell'app Flask:

```bash
docker compose logs flask_app
```

Per vedere solo i log di NGINX:

```bash
docker compose logs nginx
```

---

# Fermare i container

```bash
docker compose down
```

Questo comando ferma e rimuove i container creati dal compose.

---

# Ricostruire tutto da zero

Se vengono modificati `Dockerfile`, `requirements.txt` o il codice Python, eseguire:

```bash
docker compose down
docker compose up --build
```

Oppure direttamente:

```bash
docker compose up --build
```

---

# Entrare nel container Flask

```bash
docker exec -it flask_app sh
```

Questo comando apre una shell dentro il container Flask.

È utile per controllare file, dipendenze o configurazioni interne.

---

# Entrare nel container NGINX

```bash
docker exec -it nginx sh
```

---

# Verificare le immagini Docker create

```bash
docker images
```

---

# Rimuovere container, rete e risorse create dal compose

```bash
docker compose down
```

---

# Rimuovere anche le immagini create

```bash
docker compose down --rmi all
```

---

# Pulizia completa

Per rimuovere container, immagini e volumi non più utilizzati:

```bash
docker system prune
```

Attenzione: questo comando rimuove risorse Docker inutilizzate, quindi va usato con prudenza.

---

# Porta 80 occupata

Se la porta `80` è già occupata, modifica il file `docker-compose.yml`.

Da:

```yaml
ports:
  - "80:80"
```

a:

```yaml
ports:
  - "8080:80"
```

A quel punto l'app sarà raggiungibile da:

```text
http://localhost:8080/
```

---

# Differenza tra expose e ports

Nel file `docker-compose.yml` trovi:

```yaml
expose:
  - "8000"
```

e:

```yaml
ports:
  - "80:80"
```

La differenza è importante.

## expose

```yaml
expose:
  - "8000"
```

Espone la porta solo all'interno della rete Docker.

Quindi NGINX può raggiungere Flask sulla porta `8000`, ma il browser del PC non accede direttamente a quella porta.

## ports

```yaml
ports:
  - "80:80"
```

Espone una porta del container verso il computer host.

Quindi il browser può raggiungere NGINX su:

```text
http://localhost/
```

---

# Perché non esponiamo direttamente Flask

Tecnicamente potremmo fare:

```yaml
ports:
  - "8000:8000"
```

sul container Flask.

Però in una struttura più simile alla produzione è meglio esporre solo NGINX.

Quindi:

```text
Client -> NGINX -> Gunicorn -> Flask
```

invece di:

```text
Client -> Flask
```

NGINX diventa il punto di ingresso unico dell'applicazione.

---

# Comandi principali riassunti

```bash
docker compose up --build
docker compose up --build -d
docker ps
docker compose logs
docker compose logs -f
docker compose logs flask_app
docker compose logs nginx
docker compose down
docker compose down --rmi all
docker exec -it flask_app sh
docker exec -it nginx sh
docker images
```

---

# Schema finale

```text
Client / Browser / Postman
        |
        | HTTP
        v
NGINX container
        |
        | proxy_pass http://flask_app:8000
        v
Flask container
        |
        | gunicorn --bind 0.0.0.0:8000 app.app:app
        v
Flask application
```

---

# Concetto chiave

Questa architettura separa i ruoli:

```text
Flask      -> logica applicativa
Gunicorn   -> esecuzione dell'app Python
NGINX      -> reverse proxy HTTP
Docker     -> isolamento dei servizi
Compose    -> orchestrazione locale dei container
```

In questo modo l'applicazione è più ordinata, più vicina a un deployment reale e più semplice da avviare su qualsiasi macchina con Docker installato.
