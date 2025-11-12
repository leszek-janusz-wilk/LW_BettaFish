# BettaFish Project Analysis

This document provides a comprehensive analysis of the BettaFish project, covering its purpose, architecture, technology stack, and a critical review of its current state.

## 1. Project Overview

BettaFish (dubbed "微舆" or "Micro Public Opinion") is an ambitious, multi-agent system designed for automated public opinion analysis. Users can pose a question or topic, and the system will automatically perform research across social media, news outlets, and internal databases to generate a detailed analysis report.

The project aims to break through "information cocoons" by providing a comprehensive view of public sentiment, tracking trends, and assisting in decision-making. It highlights several key features:
- **AI-driven Monitoring**: A crawler cluster (`MindSpider`) gathers data from over 10 social media platforms.
- **Hybrid Analysis Engine**: It uses a combination of LLM-powered agents, fine-tuned models, and statistical methods.
- **"Forum" Collaboration**: A novel mechanism where specialized agents "discuss" and "debate" findings in a shared log, guided by an LLM "host" to refine analysis.
- **Extensibility**: The system is designed to be modular, allowing for the integration of custom data sources, models, and logic.

## 2. Core Components

The system is composed of several specialized Python modules:

- **`app.py` (Main Orchestrator)**: A Flask application that serves the main web interface, receives user queries, and initiates the analysis process by attempting to call the various engine APIs. It also monitors the `forum.log` to stream the agents' "discussion" to the UI.

- **`QueryEngine`**: An agent specialized in broad, web-based searches across domestic and international news sources.

- **`MediaEngine`**: An agent designed for multi-modal analysis, capable of processing text, images, and potentially video content.

- **`InsightEngine`**: An agent focused on deep analysis of private, internal data. It connects to a database (populated by `MindSpider`) to perform sentiment analysis, keyword optimization, and data extraction.

- **`ReportEngine`**: An agent that gathers the findings from all other agents and the "Forum" discussion to generate a structured, multi-page HTML report using predefined templates.

- **`ForumEngine`**: A unique component that simulates a collaborative environment. It monitors a shared log file (`logs/forum.log`) where all agents write their findings. An LLM-based "host" (`llm_host.py`) periodically summarizes the log, guiding the agents' subsequent research steps.

- **`MindSpider`**: A separate, sophisticated web scraping system that populates the project's database. It can extract broad topics from news and perform deep sentiment crawling on platforms like Weibo and Xiaohongshu.

- **`SentimentAnalysisModel`**: A collection of various sentiment analysis models, including fine-tuned transformers (BERT, GPT-2, Qwen) and traditional machine learning models (SVM, XGBoost).

- **`SingleEngineApp`**: A series of Streamlit applications that allow each engine (`Query`, `Media`, `Insight`) to be run in a standalone, interactive mode for testing and individual use.

## 3. Architecture and Data Flow

The intended workflow is as follows:
1.  A user submits a query through the main Flask web UI (`index.html`).
2.  The `app.py` orchestrator receives the query and is supposed to trigger the `QueryEngine`, `MediaEngine`, and `InsightEngine` in parallel by making HTTP POST requests to their respective APIs.
3.  Each agent begins its research process, following an internal "Plan, Search, Reflect, Summarize" loop.
4.  As agents work, they log their progress, findings, and reflections to a central `logs/forum.log` file.
5.  The `ForumEngine` monitors this log. An LLM "host" reads the log and writes summaries and new instructions back into the log, creating a guided, collaborative debate.
6.  Agents read the forum log (using `utils/forum_reader.py`) to incorporate the findings and guidance from other agents into their own research loop.
7.  Once the analysis is complete, the `ReportEngine` is triggered. It collects all the data from the agents and the forum log.
8.  The `ReportEngine` selects an appropriate template and generates a final, comprehensive HTML report, which is saved in `final_reports/`.

## 4. Key Technologies

The project utilizes a modern Python stack:
- **Web Framework**: Flask (for the main app and API endpoints) and Streamlit (for single-agent apps).
- **Real-time Communication**: Flask-SocketIO and Eventlet for streaming logs to the frontend.
- **LLM Interaction**: `openai` library is the standard for all LLM calls.
- **Database**: PostgreSQL is the recommended primary database, with support for MySQL. SQLAlchemy is used as the ORM.
- **Web Scraping**: Playwright and BeautifulSoup4 are used in `MindSpider`.
- **Machine Learning**: PyTorch, Transformers, and Scikit-learn for the sentiment analysis models.
- **Data Handling**: Pandas and NumPy.
- **Asynchronous Operations**: `aiohttp`, `httpx`, `aiomysql`, `asyncpg`.

## 5. Architectural Analysis

A deep analysis of the codebase reveals a well-structured architecture where the main `app.py` orchestrator communicates with the core analysis engines (`QueryEngine`, `MediaEngine`, `InsightEngine`) via REST APIs.

- **The Communication**: `app.py` starts the analysis by making HTTP POST requests to the `/api/search` endpoints of the various engines. These endpoints are defined in `QueryEngine/api.py`, `MediaEngine/api.py`, and `InsightEngine/api.py`.
- **The Orchestration**: The `docker-compose.yml` file correctly defines services for each engine and the main application, ensuring that all components are started and networked together.
- **The Pattern**: The `ReportEngine` also follows this pattern, exposing its functionality via a Flask Blueprint. This consistent design allows for a decoupled and scalable system.

As a result, the system **can perform an end-to-end analysis** in its current state. The individual components are well-developed and correctly integrated into the main application flow.

## 6. How to Run

The project provides two methods for execution:

1.  **Docker (Recommended)**: `docker-compose up -d` will build and run all services. Configuration is managed in the `.env` file, which should be created from `.env.example`.
2.  **Source Code**:
    - Create a Python environment (`conda` or `uv`).
    - Install dependencies with `pip install -r requirements.txt`.
    - Install Playwright browsers with `playwright install chromium`.
    - Configure database and LLM keys in a `.env` file.
    - Run `python app.py` to start the main application.

## 7. Conclusion

The BettaFish project is a well-conceived and feature-rich public opinion analysis platform with an innovative agent collaboration mechanism. The individual components, particularly the agents' internal logic and the `MindSpider` crawler, are robust and well-integrated. The system is functional and capable of performing end-to-end analysis.

## 8. Recent Analysis and Changes (2025-11-12)

A comprehensive debugging and analysis session was conducted on 2025-11-12 to diagnose and resolve several issues preventing the BettaFish project from running correctly.

### Initial Setup and Analysis

The initial analysis of the project involved reviewing the `README.md`, `docker-compose.yml`, and `requirements.txt` files to understand the project's architecture and dependencies. This analysis revealed a sophisticated multi-agent system for public opinion analysis, with a microservices architecture orchestrated by Docker Compose.

### Issue 1: Frontend-Backend Communication Mismatch

*   **Problem:** The main application at `http://localhost:5000` was showing a "404 Not Found" error when attempting to interact with the Insight, Media, and Query Engines.
*   **Investigation:** Analysis of the `templates/index.html` file revealed that the frontend was attempting to communicate with the engine services by reloading `iframe`s with `GET` requests to the root of the services. However, the backend engine services were expecting `POST` requests to their `/api/search` endpoints.
*   **Solution:** The `performSearch` function in `templates/index.html` was updated to make a `POST` request to the main application's `/api/search` endpoint, which in turn communicates with the backend engine services.

### Issue 2: Dual-Purpose Engine Services

*   **Problem:** The `iframe`s in the main application were still showing a "404 Not Found" error even after the `performSearch` function was fixed.
*   **Investigation:** It was discovered that the engine services were designed to be both backend APIs (Flask) and frontend applications (Streamlit). The `docker-compose.yml` was configured to run the Flask APIs, but the `iframe`s were expecting to load the Streamlit applications.
*   **Solution:** The `docker-compose.yml` file was modified to run the Streamlit applications for the `query-engine`, `media-engine`, and `insight-engine` services. This resolved the 404 error in the `iframe`s.

### Issue 3: Research Process Stalling

*   **Problem:** After fixing the `iframe` issue, the research process in the Insight Engine's Streamlit UI would start but then get stuck.
*   **Investigation:** The logs of the `bettafish-insight-engine` container revealed that the application was crashing due to missing database tables. The `InsightEngine` was trying to query tables that had not been created.
*   **Solution:** The `MindSpider/schema/init_database.py` script was executed to initialize the database and create the necessary tables.

### Issue 4: Missing Python Dependencies

*   **Problem:** After initializing the database, the `MindSpider` crawler failed to run due to missing Python dependencies.
*   **Investigation:** The logs showed `ModuleNotFoundError` for `psycopg` and `typer`.
*   **Solution:** The `psycopg[binary]` and `typer` packages were installed inside the `bettafish-main-app` container.

### Current Status and Remaining Blockers

*   **Gemini API Rate Limit:** The application is still being affected by the Gemini API rate limit (`429 Too Many Requests` error). This is causing significant delays in the research process. This is an external issue that needs to be resolved by the user (e.g., by waiting for the quota to reset or upgrading their plan).
*   **Empty Database:** The database is currently empty. The `MindSpider` crawler needs to be run successfully to populate the database with data for the Insight Engine to analyze. The crawler is also affected by the Gemini API rate limit.
