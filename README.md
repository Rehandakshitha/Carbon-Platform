# Carbon Platform setup

These steps use PowerShell and run the FastAPI app on the host, with PostgreSQL and PostGIS in Docker. The database archive supplies the schema and existing data.

## 1. Publish the source on GitHub

Review the files and commits before making the repository public. Publish `.env.example` with blank secrets. Keep `.env`, the database dump, and local broker data private. Review tracked datasets, sample files, and commit history for credentials or data you cannot redistribute. Rotate any credentials that were previously exposed.

```powershell
git status --short
git check-ignore .env backups/carbon_platform_dev-2026-12-09.dump iot/mosquitto/data/mosquitto.db
git ls-files -- .env '*.dump' backups/ iot/mosquitto/data/
git log --all --oneline -- .env '*.dump' backups/ iot/mosquitto/data/
```

The last two commands should produce no output. Ignore rules only apply to untracked files. Review the existing `origin` before pushing. If it already points to the intended GitHub repository, skip adding it. If it points elsewhere, update it deliberately or use a separate remote.

```powershell
git remote -v
git add README.md
git commit -m "Document local setup"
git remote add origin https://github.com/YOUR-ACCOUNT/Carbon-Platform.git
git push -u origin main
```

Commit any other reviewed source changes separately before pushing. Use a trusted private file-sharing channel to send `carbon_platform_dev-2026-12-09.dump` to authorized users. For independent local installs, each user generates their own `.env` from the template. If you need to provide shared service credentials, deliver those separately through a private secret-sharing channel.

## 2. Clone on the new device

Install Git, Docker with Compose, and Python 3.11 or 3.12. Start Docker and verify the tools from PowerShell.

```powershell
git --version
docker info
docker compose version
python --version
git clone https://github.com/YOUR-ACCOUNT/Carbon-Platform.git
cd Carbon-Platform
```

## 3. Create a local `.env`

```powershell
Copy-Item .env.example .env
python -c "import secrets; [print(secrets.token_hex(32)) for _ in range(5)]"
```

Edit `.env`. Use the first generated value as the database password and one distinct value for each API token. Replace every placeholder, using the same password in both database settings. The generated hex values are safe to use directly in the connection URL.

```dotenv
CARBON_DATABASE_URL=postgresql://climate:REPLACE_WITH_DB_PASSWORD@127.0.0.1:5433/carbon_platform_dev
CARBON_DB_HOST=127.0.0.1
CARBON_DB_PORT=5433
CARBON_DB_NAME=carbon_platform_dev
CARBON_DB_USER=climate
CARBON_DB_PASSWORD=REPLACE_WITH_DB_PASSWORD
CARBON_DB_CONTAINER=climate-postgres
CARBON_FARMER_TOKEN=REPLACE_WITH_FARMER_TOKEN
CARBON_OFFICER_TOKEN=REPLACE_WITH_OFFICER_TOKEN
CARBON_ADMIN_TOKEN=REPLACE_WITH_ADMIN_TOKEN
CARBON_AUDITOR_TOKEN=REPLACE_WITH_AUDITOR_TOKEN
```

Keep the other settings from `.env.example`. For a shared or hosted environment, use credentials issued for that environment.

## 4. Start PostgreSQL and PostGIS in Docker

The Compose file in this repository starts the optional MQTT broker. The database command below runs independently of the original machine’s Compose project.

```powershell
$carbonDbPassword = (Select-String -LiteralPath .env -Pattern '^CARBON_DB_PASSWORD=').Line -replace '^CARBON_DB_PASSWORD=', ''
if ($carbonDbPassword -notmatch '^[0-9a-f]{64}$') { throw 'Set CARBON_DB_PASSWORD to the generated hex password first.' }
$env:POSTGRES_PASSWORD = $carbonDbPassword
try {
    docker run --detach --name climate-postgres --restart unless-stopped `
        --publish 127.0.0.1:5433:5432 `
        --mount source=carbon-platform-pgdata,target=/var/lib/postgresql/data `
        --env POSTGRES_USER=climate --env POSTGRES_PASSWORD `
        --env POSTGRES_DB=carbon_platform_dev postgis/postgis:16-3.4
    if ($LASTEXITCODE -ne 0) { throw 'Docker could not start the database container.' }
} finally {
    Remove-Item Env:POSTGRES_PASSWORD
    Remove-Variable carbonDbPassword
}
docker ps --filter name=climate-postgres
docker exec climate-postgres pg_isready -h 127.0.0.1 -U climate -d carbon_platform_dev
```

Wait for `accepting connections` before restoring. If port `5433` is already in use, choose another host port and update the published port, `CARBON_DB_PORT`, and `CARBON_DATABASE_URL` together. If `climate-postgres` already exists, inspect its purpose before reusing it. Use a fresh container name and a fresh volume for a separate installation, and update `CARBON_DB_CONTAINER` and the commands below accordingly.

## 5. Restore the privately supplied database archive

Create the ignored `backups` directory and place the privately supplied archive inside it. These commands assume the target is a fresh installation. Restoring again into an already populated database can cause object conflicts.

```powershell
New-Item -ItemType Directory -Path backups -Force
```

After placing the file there, run:

```powershell
docker cp backups/carbon_platform_dev-2026-12-09.dump climate-postgres:/tmp/carbon_platform_dev.dump
if ($LASTEXITCODE -ne 0) { throw 'Could not copy the database archive.' }
docker exec climate-postgres pg_restore -U climate -d carbon_platform_dev --no-owner --no-acl --exit-on-error --single-transaction /tmp/carbon_platform_dev.dump
if ($LASTEXITCODE -ne 0) { throw 'Database restore failed.' }
docker exec climate-postgres psql -X -U climate -d carbon_platform_dev -v ON_ERROR_STOP=1 -c 'SELECT PostGIS_Full_Version()' -c 'SELECT count(*) FROM carbon.trees'
```

Docker stores the database in the `carbon-platform-pgdata` volume. For a later session, run `docker start climate-postgres` if the container is stopped.

## 6. Install dependencies and run the app

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000/>. In a second PowerShell window at the repository root, verify both the app and an authenticated database-backed route.

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
$carbonAdminToken = (Select-String -LiteralPath .env -Pattern '^CARBON_ADMIN_TOKEN=').Line -replace '^CARBON_ADMIN_TOKEN=', ''
Invoke-RestMethod http://127.0.0.1:8000/api/trees -Headers @{ Authorization = "Bearer $carbonAdminToken" }
Remove-Variable carbonAdminToken
```

If port `8000` is occupied, change the Uvicorn port and the URLs above.

## 7. Start MQTT if you need sensor ingestion

```powershell
docker compose -f iot/mosquitto/docker-compose.yml up -d
docker compose -f iot/mosquitto/docker-compose.yml ps
```

The broker listens at `127.0.0.1:1883`. Keep the loopback binding for this local setup.
