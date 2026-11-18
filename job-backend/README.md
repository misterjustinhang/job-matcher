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

Install all required Python packages using pip or conda install within your active Conda environment:

pip install -r requirements.txt 

or

conda install --file requirements.txt (reccomended)


# Database Configuration (Using docker compose)
Run the following command in the terminal (can be out of environment or inside the environment just make sure you are in job-backend folder):

docker compose up -d (Use to run database in background, init.sql will run on first startup on database server)

Additonal docker commands of note:

docker compose down (Stop database)

docker compose down -v && docker compose up -d (Wipe database and re-run init.sql again)


# Create .env and set environment variables (.env)

Create a .env file inside the job-backend/ directory and configure your database credentials and API keys.

Example .env configuration:

Database Connection
DB_HOST=localhost
DB_NAME=job-match-db
DB_USER=postgres
DB_PASSWORD=your_password
DB_PORT=5432

API Keys (e.g., JSearch via RapidAPI)
RAPIDAPI_KEY=your_rapidapi_key_here


# Running the Server

The backend entry point is located in apiEndpoints.py. Start the FastAPI development server using Uvicorn:

uvicorn apiEndpoints:app --reload


# Once running:

Backend API Base URL: http://localhost:8000

