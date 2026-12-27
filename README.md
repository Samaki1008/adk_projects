# ADK PROJECTS
Learning google adk for agent developement

1) Weather Agent - An AI weather assistant built with Google's Agent Development Kit (ADK) and Gemini. Ask about any city and it fetches the live temperature, humidity and conditions from the free Open-Meteo API. No weather API key needed.

## Prerequisites
- Python 3.10 or newer
- A Gemini API key (free) from https://aistudio.google.com/apikey

## Installation

1. Clone the repository
   ```bash
   git clone https://github.com/<your-username>/<repo-name>.git
   cd <repo-name>
   ```

2. Create and activate a virtual environment
   ```bash
   python -m venv .venv
   source .venv/bin/activate        # macOS / Linux
   .venv\Scripts\activate           # Windows
   ```

3. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

4. Add your API key: create a file `weather_agent/.env` containing
   ```
   GOOGLE_GENAI_USE_ENTERPRISE=0
   GOOGLE_API_KEY=your-api-key-here
   ```

## Running the agent

From the project root (the folder that contains `weather_agent/`):

- **In the terminal**
  ```bash
  adk run weather_agent
  ```
  Then ask: `What's the weather in Bengaluru?` (type `exit` to quit)

- **In the browser (ADK Dev UI)**
  ```bash
  adk web
  ```
  Open http://localhost:8000 and select `weather_agent` from the dropdown.

## Running the tests

```bash
python -m pytest tests/
```
The tests mock the Open-Meteo API, so they need no network access or API key.
<img width="1917" height="842" alt="Screenshot 2026-12-27 at 3 06 22 PM" src="https://github.com/user-attachments/assets/daf2bf06-cae5-4fc1-911c-ec1339f215a4" />

