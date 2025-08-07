# Cisco Learning Community Scraper with LLM Integration

This project automates answering questions from trending topics on the Cisco Learning Community. For each run, it selects one unanswered question, generates an answer using a large language model (LLM) powered by Groq, and posts the response back to the community.

The solution leverages **Playwright** for robust web automation, **Django** for data storage and management, and the **Groq** SDK to interact with the LLM.

## Features
- Scrapes latest unanswered questions from Cisco Learning Community
- Stores questions and metadata in a Django database
- Uses a Groq-powered LLM to generate friendly, clear answers
- Posts generated answers back to the community automatically
- Maintains question and answer records in the database

## Getting Started

### Prerequisites

- Python 3.10+
- Django 4.x
- Playwright (`pip install playwright`)
- Groq client SDK
- SQLite (default Django)

#### Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```
#### Install dependencies
```bash
pip install -r requirements.txt
playwright install firefox
```
#### Set up environment variables
```bash
CISCO_USERNAME=your_cisco_learning_community_username
CISCO_PASSWORD=your_cisco_learning_community_password
LLM_TOKEN=your_groq_api_key
```
Has a `env.default` as a `.env` default file to paste the secrets

#### Apply migration
```bash
python manage.py makemigrations
python manage.py migrate
```
#### Run the scraping command
```bash
python manage.py bot
```
A `run_bot_default.sh` script is provided for easy integration with cron jobs or other schedulers.

## Future Improvements
- Containterization
- UI for user stats, and also to see QA logs
- Generalized from trending topics to all possible topics
- Change from sqlite3 to postgresql

## LICENSE
For educational and demonstration purposes only.
