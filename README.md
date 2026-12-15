# Secure Messenger — Stage 1

A secure REST API for private messaging, built with FastAPI and SQLite.
Users can register, log in, send encrypted messages, and read them back.

## Features

- Registration and login with passwords hashed using **bcrypt** (one-way; the original password is never stored)
- Authentication with **JWT** (signed token, expires after 24 hours)
- Messages encrypted with **AES-256-GCM** before being saved to the database
- Each user sees only the messages they sent or received
- Encryption key and JWT secret are loaded from environment variables, not hardcoded
- Schema changes managed with **Alembic**

## Requirements

Python 3.10 or newer (tested with 3.13).

## Installation

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS/Linux, activate with `source .venv/bin/activate`.

## Configuring secrets

The server **will not start** without two environment variables. Create a `.env` file in the project root:

```powershell
python -c "import os,base64;print('ENCRYPTION_KEY='+base64.b64encode(os.urandom(32)).decode())" | Out-File -Encoding ascii .env
python -c "import secrets;print('SECRET_KEY='+secrets.token_urlsafe(48))" | Out-File -Encoding ascii -Append .env
```

> **Important:** never commit `.env` to git. If the encryption key is lost or changed,
> messages that were already stored can no longer be decrypted.

## Running

The order matters:

**1. Start the server** (the first run creates the tables in `messenger.db`):

```powershell
uvicorn server.main:app --reload --env-file .env
```

**2. Run the migration** (in a second terminal, with the venv active):

```powershell
alembic upgrade head
```

The migration adds the `email` column to the `users` table.
If you run it before the server has been started at least once, you will get `no such table: users`.

**3. Open the interactive docs:** <http://localhost:8000/docs>

## Endpoints

| Method | Path | Token required | Description | Response |
|--------|------|----------------|-------------|----------|
| POST | `/register` | No | Create a new user | 201, or 400 if the username is taken |
| POST | `/login` | No | Get an access token | 200, or 401 |
| POST | `/messages` | Yes | Send a message (`content`, `recipient`) | 201, or 404 if the recipient does not exist |
| GET | `/messages` | Yes | Read my messages, decrypted | 200 |

Without a token you get 403; with an invalid token you get 401.

In Swagger, click **Authorize** and paste the `access_token` returned by `/login`
(without the word `Bearer`).

## Tests

```powershell
pytest tests/ -v
```

The tests use a separate database (`test_messenger.db`) and dedicated test keys from
`tests/conftest.py`, so no `.env` file is needed to run them.
A passing run shows `17 passed`.

## Project structure

```
server/
  main.py      app creation
  models.py    User and Message tables
  auth.py      bcrypt, JWT, and require_auth
  crypto.py    AES-GCM encryption
  routes.py    the four routes
  schemas.py   request and response shapes
tests/         pytest tests
migrations/    Alembic scripts
```

## What is stored in the database

| Table | Column | Contents |
|-------|--------|----------|
| users | password_hash | bcrypt fingerprint, not the password |
| messages | ciphertext | encrypted message (base64), not readable text |

## Known limitations

The server holds the encryption key, so anyone with access to both the server and the key
can read messages. End-to-end encryption is not part of this stage.