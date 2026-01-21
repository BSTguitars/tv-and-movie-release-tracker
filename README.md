## Running the app (Docker)

### 1) Get your Trakt API keys
Create a free Trakt account:
https://trakt.tv

Then create an API application here:
https://trakt.tv/oauth/applications

You’ll be given:
- a Client ID
- a Client Secret

### 2) Create a `.env` file
In the same folder as `docker-compose.yml`, create a file named `.env` and add:

TRAKT_CLIENT_ID=PASTE_YOUR_CLIENT_ID_HERE  
TRAKT_CLIENT_SECRET=PASTE_YOUR_CLIENT_SECRET_HERE  

### 3) Create `docker-compose.yml`
In that same folder, create a file named `docker-compose.yml` with this content:

version: "3.9"

services:
  tv-movie-tracker:
    build: .
    container_name: tv-movie-tracker
    ports:
      - "8765:8765"
    env_file:
      - .env
    volumes:
      - ./data:/app/data
    restart: unless-stopped

### 4) Start the app
From that folder, run:

docker compose up -d --build

Docker will build the image and start everything automatically.

### 5) Open the web UI
http://localhost:8765

### 6) Connect your Trakt account (one time)
http://localhost:8765/auth/trakt

From this directory:

docker compose up -d --build

4) Open the web UI

    http://localhost:8765

5) Connect Trakt (one-time)

    http://localhost:8765/auth/trakt

Notes

    OAuth tokens are stored under data/ at runtime

    Tokens and .env are ignored by Git

    This project is designed to run entirely via Docker
    
2) Docker Cota:/app/data
    restart: unless-stopped

3) Start the app

From this directory:

docker compose up -d --build

4) Open the web UI

    http://local
  tv-movie-tracker:
    build: .
    container_name: tv-movie-tracker
    ports:
      - "8765:8765"
    env_file:
      - .env
    volumes:
      - ./data:/app/data
    restart: unless-stopped

3) Start the app

From this directory:

docker compose up -d --build

4) Open the web UI

    http://localhost:8765

5) Connect Trakt (one-time)

    http://localhost:8765/auth/trakt

Notes

    OAuth tokens are stored under data/ at runtime

    Tokens and .env are ignored by Git

    This project is designed to run entirely via Docker


host:8765

5) Connect Trakt (one-time)

    http://localhost:8765/auth/trakt

Notes

    OAuth tokens are stored under data/ at runtime

    Tokens and .env are ignored by Git

    This project is designed to run entirely via Dockermpose file

Create a file named docker-compose.yml with the following:

services:
  tv-movie-tracker:
    build: .
    container_name: tv-movie-tracker
    ports:
      - "8765:8765"
    env_file:
      - .env
    volumes:
      - ./data:/app/data
    restart: unless-stopped

3) Start the app

From this directory:

docker compose up -d --build

4) Open the web UI

    http://localhost:8765

5) Connect Trakt (one-time)

    http://localhost:8765/auth/trakt

Notes

    OAuth tokens are stored under data/ at runtime

    Tokens and .env are ignored by Git

    This project is designed to run entirely via Docker


