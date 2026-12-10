# Finance Records API

A small REST API for tracking income and expenses, built with **FastAPI** and **SQLite**.
It uses `aiosqlite` with raw, parameterized SQL, with no ORM. Every `/records` endpoint
is protected by an `X-Token` header, and every request is logged with its method, path,
status code, and response time.

## Project Structure

```
finance_api/
├── main.py              # App setup, lifespan (DB init), logging middleware, router mounting
├── database.py          # SQLite path, CREATE TABLE, per-request connection dependency
├── schemas.py           # Pydantic models: RecordCreate, RecordResponse, MessageResponse
├── auth.py              # X-Token authentication dependency
├── routers/
│   ├── __init__.py
│   └── records.py       # POST/GET/GET by id/DELETE endpoints
├── requirements.txt
├── .gitignore
└── README.md
```

`finance.db` is created automatically the first time the app starts.

## Setup and Run

You need Python 3.10 or newer.

1. Go into the project folder:
   ```bash
   cd finance_api
   ```
2. Create a virtual environment:
   ```bash
   python -m venv venv
   ```
3. Activate it:
   - Linux / macOS:
     ```bash
     source venv/bin/activate
     ```
   - Windows (Command Prompt):
     ```bat
     venv\Scripts\activate
     ```
   - Windows (PowerShell):
     ```powershell
     venv\Scripts\Activate.ps1
     ```
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Run the server:
   ```bash
   uvicorn main:app --reload
   ```
6. Open the interactive docs at http://127.0.0.1:8000/docs

## Authentication

Every `/records` endpoint requires an `X-Token` header. The default token is:

```
secret-token-123
```

If the header is missing or wrong, the API returns
`401 {"detail": "Invalid or missing X-Token header"}`.

To use a different token, set the `API_TOKEN` environment variable before starting the server:

- Linux / macOS: `export API_TOKEN=my-new-token`
- Windows (Command Prompt): `set API_TOKEN=my-new-token`
- Windows (PowerShell): `$env:API_TOKEN="my-new-token"`

**In Swagger UI (`/docs`):** click the **Authorize** button at the top right, paste the
token into the `X-Token` field, and click Authorize. All requests from the docs page will
then include the header.

**With curl:**

```bash
curl -X POST http://127.0.0.1:8000/records \
  -H "X-Token: secret-token-123" \
  -H "Content-Type: application/json" \
  -d '{"title": "Monthly salary", "amount": 2500, "type": "income", "date": "2024-05-01", "category": "salary"}'

curl http://127.0.0.1:8000/records -H "X-Token: secret-token-123"
curl http://127.0.0.1:8000/records/1 -H "X-Token: secret-token-123"
curl -X DELETE http://127.0.0.1:8000/records/1 -H "X-Token: secret-token-123"
```

## Endpoints

| Method | Path                   | Success                   | Errors   |
|--------|------------------------|---------------------------|----------|
| POST   | `/records`             | 201, created record       | 401, 422 |
| GET    | `/records`             | 200, list (or `[]`)       | 401      |
| GET    | `/records/{record_id}` | 200, single record        | 401, 404 |
| DELETE | `/records/{record_id}` | 200, confirmation message | 401, 404 |

## How AI Was Used

I used an AI assistant as a study partner and debugging aid rather than as a replacement
for understanding the code. It helped me compare middleware and dependencies for
authentication, explained why `?` placeholders prevent SQL injection, and helped me read
confusing Pydantic error messages. I tested every endpoint myself in `/docs` and with
curl, and made sure I could explain each file line by line before submitting.

## Questions

**Question 1: Why did you choose middleware or a dependency for token authentication? What is one advantage of your choice?**

Token yoxlaması üçün dependency seçdim və onu `Depends(verify_token)` ilə bir dəfə
`/records` router-inə bağladım. Bu yolla yalnız qorunmalı olan endpoint-lər qorunur,
`/docs` kimi açıq səhifələr isə tokensiz işləməyə davam edir. Əsas üstünlüyü odur ki,
FastAPI dependency-ni OpenAPI sxeminə əlavə edir, buna görə Swagger UI `X-Token` üçün
avtomatik "Authorize" düyməsi göstərir, middleware isə bunu edə bilmir.

**Question 2: Why are parameterized queries safer than building SQL with f-strings? Give an example of an input that could cause harm.**

`?` placeholder-lərdən istifadə edəndə verilənlər bazası drayveri dəyərləri SQL mətnindən
ayrı göndərir, ona görə istifadəçinin daxil etdiyi məlumat həmişə data kimi qəbul olunur,
SQL kodu kimi yox. f-string-də isə input sorğunun özünün bir hissəsinə çevrilir. Məsələn,
title kimi `x'); DROP TABLE records; --` göndərilsə və f-string ilə INSERT-ə yazılsa, o,
sorğunu vaxtından əvvəl bağlayıb bütün cədvəli silən əmri işə sala bilər.

**Question 3: What is the difference between your RecordCreate and RecordResponse models, and why keep them separate?**

`RecordCreate` klientin göndərə biləcəyi sahələri təsvir edir, ona görə orada `id` yoxdur.
`RecordResponse` isə onu genişləndirir və SQLite-ın yaratdığı `id`-ni əlavə edir. Onları
ayrı saxlamaq klientin heç vaxt `id` təyin edə və ya dəyişə bilməməsini təmin edir, API
sənədləri də nə göndərdiyinlə nə aldığın arasındakı fərqi aydın göstərir.

**Question 4: What happens, step by step, when a client sends POST /records with a valid token and body? Name each file the request passes through.**

Uvicorn sorğunu qəbul edib `main.py`-dakı tətbiqə ötürür, burada logging middleware
taymeri işə salır. FastAPI marşrutu `routers/records.py`-da tapır və router-in
dependency-lərini işlədir: `auth.py`-dakı `verify_token` `X-Token` header-ini yoxlayır,
`database.py`-dakı `get_db` isə SQLite bağlantısı açır. Sonra JSON body `schemas.py`-dakı
`RecordCreate` modeli ilə yoxlanılır. Endpoint parametrli INSERT icra edir, commit edir,
yeni `id` ilə `RecordResponse` qurur və 201 qaytarır. Sonda cavab yenidən `main.py`-dakı
middleware-dən keçir, o da metodu, yolu, status kodunu və icra vaxtını log-a yazır.

**Question 5: What was the hardest bug you hit, and how did you fix it?**

Ən çətin bug `schemas.py`-da idi: sahəni `date` adlandırmışdım və eyni zamanda tipi
`from datetime import date` kimi import etmişdim. Sahə adı class daxilində tipin adını
"örtdü" və Pydantic sahənin tipi barədə çaşdırıcı xətalar verdi. Tipi başqa adla,
`from datetime import date as date_type` kimi import edib `date: date_type` yazaraq
problemi həll etdim. İndi JSON sahəsi yenə `date` adlanır, amma ad toqquşması yoxdur.
