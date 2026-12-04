# CCxC Backend Foundation v1

A local development foundation: PostgreSQL + Django + Django Admin + Django REST Framework. This lets us build and test CCxC's data structure before buying a domain or hosting.

## First-time setup (beginner version)

### Install
1. Install Docker Desktop: https://www.docker.com/products/docker-desktop/
2. Install Git: https://git-scm.com/downloads
3. Extract this ZIP to a folder on your computer.
4. Open Docker Desktop and wait until it is running.

### Configure
Open Terminal (Mac/Linux) or PowerShell (Windows), move into the extracted folder, then copy the sample settings file:

Mac/Linux:
```bash
cp .env.example .env
```
Windows PowerShell:
```powershell
Copy-Item .env.example .env
```

### Start the system
```bash
docker compose up --build
```
Leave that terminal open. Open a second terminal in the same folder and run:

```bash
docker compose exec web python manage.py makemigrations core
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
```

The first command creates the initial database change-file from the models. The second applies it to PostgreSQL. The third creates your private administrator login.

### Open your control room
Visit http://localhost:8000/admin/ and sign in. Add Markets, Entities, Relationships, Sources and Claims.

### Stop the system
Press Ctrl+C in the first terminal, then run:
```bash
docker compose down
```
Your database remains in its Docker volume. **Do not run `docker compose down -v`** unless you intentionally want to delete the database volume.

### Make a backup
With the services running, run this from Git Bash or WSL:
```bash
bash scripts/backup.sh
```

## What the files mean
- `backend/core/models.py`: the data blueprint (the most important file to understand).
- `backend/core/admin.py`: how the records appear in the browser control room.
- `backend/config/settings.py`: application settings and database connection.
- `backend/config/urls.py`: web/API addresses.
- `backend/core/tests.py`: automatic checks.
- `backend/core/migrations/`: database change history (created by `makemigrations`).
- `docker-compose.yml`: starts the database and backend together.
- `.env`: private local settings; never share or commit it.

## Safety note
This is local development, not a production launch. Before real personal or confidential records are entered, we must implement full permissions, automatic audit capture, tested restore, media storage, data protection review and production hardening. Public APIs must remain explicitly restricted until public-field rules are built.
