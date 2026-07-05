# CCM Integration API

A REST API (FastAPI) that sits between a Cinema Management System and the
**CCM (Centre Cinematographique Marocain) SOAP Web Service**.

```
Cinema Application  --REST/JSON-->  FastAPI Integration API  --SOAP/XML-->  CCM SOAP Web Service
```

The cinema software never talks to SOAP directly. This API translates REST/JSON
requests into SOAP requests and converts SOAP responses back into JSON.

## Two modes (automatic)

| Mode | When | Behaviour |
| ---- | ---- | --------- |
| **MOCK** | credentials missing in `.env` | every endpoint returns the documentation examples |
| **LIVE** | all four CCM credentials set | real SOAP calls to CCM |

The switch is automatic (see `settings.credentials_ready`). You do **not** edit
code to go live -- you fill in `.env`.

## Architecture

```
app/
  clients/     ccm_client.py            <- ONLY place that talks to CCM (mock + SOAP in one file)
               ccm_errors.py            <- CCM <Erreur> code table + exception
  routes/      one file per resource     <- HTTP layer (FastAPI routers)
  services/    one file per resource     <- business logic, calls CCMClient
               results_queue.py          <- buffer of screening results awaiting push
  schemas/     Pydantic request/response models
  config/      settings.py, logger.py
  scheduler.py 30-minute background push loop
  main.py      FastAPI app + router registration + lifespan
```

Data flow: **Route -> Service -> CCMClient -> (mock data | SOAP)**.

## Setup

Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py -m uvicorn app.main:app --reload
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc:      http://127.0.0.1:8000/redoc

## Endpoints -> CCM SOAP operations

| Method & path                                  | CCM SOAP operation        |
| ---------------------------------------------- | ------------------------- |
| `GET /`                                        | -- (health check + mode)  |
| `GET /info`                                    | GetInfosWebService        |
| `GET /categories`                              | GetCategoriesAll          |
| `GET /interdictions`                           | GetInterdictionsAll       |
| `GET /versions`                                | GetVersionsAll            |
| `GET /subtitles`                               | GetSoustitresAll          |
| `GET /projection-formats`                      | GetFormatprojectionsAll   |
| `GET /distributors`                            | GetDistributeursAll       |
| `GET /distributors/{distributor_id}`           | GetDistributeursById      |
| `GET /distributors/search?name=`               | GetDistributeursByNom     |
| `GET /movies/visa/{visa}`                      | GetFilmsByVisa            |
| `GET /movies/search?title=`                    | GetFilmsByTitre           |
| `GET /movies/release-period?start=&end=`       | GetFilmsByPeriodeSortie   |
| `GET /movies/update-period?start=&end=`        | GetFilmsByPeriodeMaj      |
| `POST /screening-results`                      | SetSeancesResultats (queued) |
| `GET  /screening-results/pending`              | -- (inspect the queue)    |
| `POST /screening-results/flush`                | SetSeancesResultats (push now) |

Dates use the CCM format `JJ/MM/AAAA` (and `JJ/MM/AAAA HH:MM:SS` for screening
date/time). CCM identifies a film by its **visa** (a string), not a numeric id.

## How screening results are pushed

The CCM spec requires results to be sent every 30 minutes (and whenever a
screening changes), with a minimum of 30 minutes between connections. So:

1. `POST /screening-results` **queues** the result (it does not call CCM
   immediately). Re-posting the same `seance_id` overwrites the earlier value.
2. A background scheduler (`app/scheduler.py`) **flushes** the queue to CCM
   every `CCM_PUSH_INTERVAL_MINUTES` (>= 30).
3. The queue is persisted to `pending_results.json`, so a restart never loses a
   result. Successful rows are removed; rejected rows stay queued for retry.
4. `POST /screening-results/flush` forces an immediate push (handy for testing).

## Going live with SOAP -- checklist

When CCM sends you the credentials (Login, Password, 30-char private key, and
your rooms' `salle_code_ccm` codes):

1. **Fill `.env`** (copy from `.env.example`):
   ```
   CCM_URL=http://81.192.7.150:8080/WsCcm/WebServiceCCM.asmx
   CCM_USERNAME=...
   CCM_PASSWORD=...
   CCM_PRIVATE_KEY=...
   ```
2. **Install deps** (zeep is already in requirements.txt):
   `py -m pip install -r requirements.txt`
3. **Restart** the API. On startup the log prints `LIVE (SOAP)` instead of
   `MOCK`, and `GET /` reports `"mode": "live"`.
4. **Verify the response shapes.** The SOAP branches in `ccm_client.py` are
   written against the operation/parameter names from the documentation, but
   the exact element names of each response can only be confirmed against the
   live WSDL (`<CCM_URL>?WSDL`). Search the file for `# CONFIRM:` -- those are
   the only spots that may need small name tweaks after the first real call.
5. **Test one screening** via `POST /screening-results` then
   `POST /screening-results/flush`. If CCM returns error `1008
   IN_CONTROLE INCORRECT`, check `CCM_RECETTE_DECIMALS` (number formatting of
   the takings inside the md5) against what CCM expects.

The md5 control signature is already implemented and verified against the
documentation's worked example (`8ca3d9b7b6539e608cc22d6474613b06`).

## What is done vs. what still depends on CCM

- **Done:** all 14 operations, the layered architecture, the md5 signature, the
  error-code table, the 30-minute scheduler, the persistent retry queue, and
  the automatic mock/live switch.
- **Depends on CCM:** the actual credentials, and confirming the SOAP response
  element names against the live WSDL (the `# CONFIRM:` spots).
