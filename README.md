# Blood Donation Finder (Flask + Docker)

A small, friendly web app to register blood donors and search by blood group and city.  
Built with **Flask**, **SQLite**, and packaged with **Docker** — perfect for portfolio / demos.

---

## Features
- Register donor (name, blood group, contact, city, notes)
- Search donors by blood group (city optional)
- Clean UI: Home (register), Search, About
- SQLite persistence (stored on host via Docker volume)
- Simple, beginner-friendly codebase

---

## Quick start (Windows PowerShell)

> Clone repo (if you created it on GitHub):
```powershell
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>
```

### Build Docker image
```powershell
docker build -t flask-app .
```

### Run (persist DB to `./data`)
```powershell
# create local data folder (only first time)
mkdir data

# run container (maps host ./data to /app/data)
docker run -d -p 5000:5000 -v ${PWD}/data:/app/data --name flask-donor-app flask-app
```

### Open in browser
- Home / Register: `http://localhost:5000`
- Search: `http://localhost:5000/search`
- About: `http://localhost:5000/about`

---

## API

**POST** `/donors` — add donor (JSON or form)
```json
{
  "name": "Priya",
  "blood_group": "A+",
  "contact": "9876543210",
  "city": "Bengaluru",
  "notes": "available"
}
```

**GET** `/donors?blood=A%2B&city=City` — search donors (URL-encode `+` as `%2B` if needed)

**GET** `/donors/{id}` — get single donor  
**DELETE** `/donors/{id}` — delete donor

---

## Development notes
- DB file is stored in `data/donors.db`. **Do not commit** it (it's in `.gitignore`).
- To reset the DB (clear all data): stop container and delete `data/donors.db`.
- For production, use a real DB (Postgres) and add authentication, rate-limiting, and privacy handling.

---

## Privacy & Safety
This project may collect contact numbers. If you publish it, add a Privacy Policy, opt-in consent, moderation, and rate limits.

---

## License
MIT License — feel free to use and modify.

