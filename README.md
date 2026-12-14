# Job-Matcher
This is a web application built on React + vite.js, FastAPI, and a PostgreSQL database to that allows a user to upload a resume then receive a list of top jobs that the web application has determined to be most "similiar" to the resume. 
The application matches jobs to a given resume ulitizing semantic matching which is done by generating embeddings for jobs that are fetched via a API call to Jseaarch API and given resumes. It performs a SQL query that performs a cosine similarity check between job embeddings and a resume embedding which allows us to retrieve what should be the most "similiar" jobs inside the database.
Setup instructions for this project are provided in seperate README files, one for the backend and one for the frontend.

# How to setup FastAPI backend for this project

This is the backend service for my Job Matcher project. It relies on FastAPI, a PostgreSQL database, and an external service (JsearchAPI).

# Prerequisites

Before setting up the backend, ensure you have the following installed on your system:

- Miniconda (or Anaconda)

- Have a PostgreSQL server installed (this project uses a docker compose file that basically runs the database on a docker container that pulls from the offical Postgresql image) 

- Have Docker Desktop installed and make sure it is running 

- Finally, make sure you have gotten a API key from https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch/playground/Job%20Search 

# Project Setup & Installation

# 1. Navigate to the Backend Directory

Open your terminal and switch into the backend folder:

cd job-backend

# 2. Create and Activate a Conda Environment

Create a clean Conda environment with Python 3.10 (newer versions of python don't support uvicorn and older versions might break it):

conda create -n job-matcher-env python=3.10.22 -y

Activate the environment:

conda activate job-matcher-env


# 3. Install Dependencies

Install all required Python packages using pip or conda install within your active Conda environment (make sure inside job-backend folder):

pip install -r requirements.txt 

or

conda install --file requirements.txt


# Database Configuration (Using docker compose)
Make sure Docker Desktop is installed and running.

Run the following command in the terminal (can be out of environment or inside the environment just make sure you are in job-backend folder):

docker compose up -d (Use to run database in background, init.sql will run on first startup on database server)

Additonal docker commands of note (run inside job-backend folder):

docker stop job-matcher-db (Stop running container with database)

docker compose down -v && docker compose up -d (Wipe database and re-run init.sql again)


# Create .env and set environment variables (.env)

Create a .env file inside the job-backend/ directory and configure your database credentials and API keys.

Example .env configuration:

Database Connection
DB_HOST=localhost
DB_NAME=job-match-db
DB_USER=postgres
DB_PASSWORD=postgres
DB_PORT=5432

API Keys (e.g., JSearch via RapidAPI)
RAPID_API_KEY=your_rapidapi_key_here


# Running the Server

The backend entry point is located in apiEndpoints.py. Start the FastAPI development server using Uvicorn (make sure inside job-backend folder): 

uvicorn apiEndpoints:app --reload


# Once running:

Backend API Base URL: http://localhost:8000

# How to setup frontend for this project

React + Vite frontend for the my Job Matcher project.

## Prerequisites

* [Node.js](https://nodejs.org/) (v18 or higher recommended)
* npm (included with Node.js)


## Setup & Installation

# 1. Navigate to the frontend directory:

cd job-match-web

# 2. Install dependencies:

npm install (do this once)

# 3. Run Server

npm run dev

# Running Tests
Make sure you are at the root directory and inside conda environment then run the command:

pytest -v

# Running Project From Container (Intial Setup)
Note this will not run the whole project, still will have to run the database using docker compose.

Run the command (will take a considerable amount of time about 20 minutes):

docker build -t job-matcher-app . 

Then use this command (with .env file information) also note this replace \ with ` if running command on powershell: 
```
docker run -d \
  --name job-matcher \
  -p 5173:5173 \
  -p 8000:8000 \
  -e DB_HOST=host.docker.internal \
  -e DB_NAME=job-match-db \
  -e DB_USER=postgres \
  -e DB_PASSWORD=your_password \
  -e DB_PORT=5432 \
  -e RAPID_API_KEY=your_rapidapi_key_here \
  job-matcher-app
```

or 

```
docker run -d `
  --name job-matcher `
  -p 5173:5173 `
  -p 8000:8000 `
  -e DB_HOST=host.docker.internal `
  -e DB_NAME=job-match-db `
  -e DB_USER=admin `
  -e DB_PASSWORD=your_password `
  -e DB_PORT=5432 `
  -e RAPID_API_KEY=your_rapid_api_key_here `
  job-matcher-app
```
 # Additional Docker Commands:
  Start existing container:

  docker start job-matcher

  Stop running container:

  docker stop job-matcher

  Remove stopped container:

  docker rm job-matcher

 