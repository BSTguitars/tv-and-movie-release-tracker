## Running the app (Docker)

### 1) Get your Trakt API keys
Create a free Trakt account:
https://trakt.tv

Then create an API application here:
https://trakt.tv/oauth/applications

You will be given:
- Client ID
- Client Secret

### 2) Create a `.env` file
In the same folder as `docker-compose.yml`, create a file named `.env` and add:

TRAKT_CLIENT_ID=PASTE_YOUR_CLIENT_ID_HERE  
TRAKT_CLIENT_SECRET=PASTE_YOUR_CLIENT_SECRET_HERE  

### 3) Start the app
From this directory, run:

docker compose up -d --build

Docker will download dependencies, build the image, and start the container.
The app will automatically restart on server reboots.

### 4) Open the web UI
http://localhost:8765

### 5) Connect your Trakt account (one time)
http://localhost:8765/auth/trakt

After this step, the app will remember your Trakt account.

## Notes
- Trakt OAuth tokens are stored locally in the `data/` folder
- `.env` and token files are intentionally ignored by Git
- This app is designed to run entirely via Docker

