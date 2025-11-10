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

## 5. Architectural Analysis & Critical Flaw

A deep analysis of the codebase reveals a **critical architectural flaw**: the communication link between the main `app.py` orchestrator and the core analysis engines (`QueryEngine`, `MediaEngine`, `InsightEngine`) is broken.

- **The Problem**: `app.py` attempts to start the analysis by making HTTP POST requests to `http://localhost:8601/api/search`, `http://localhost:8602/api/search`, and `http://localhost:8603/api/search`. However, **the code to create these Flask/FastAPI servers and expose these endpoints is missing from the `QueryEngine`, `MediaEngine`, and `InsightEngine` modules.**
- **The Contradiction**: The `SingleEngineApp` scripts use Streamlit and are designed for standalone, interactive use. They do not function as API servers and are not a substitute for the missing endpoints.
- **The Correct Pattern**: The `ReportEngine` correctly implements the intended integration pattern in `ReportEngine/flask_interface.py`, where it defines a Flask Blueprint (`report_bp`). This blueprint is meant to be imported and registered by the main `app.py`. This pattern was not applied to the other three engines, leaving them disconnected from the central application.

As a result, the system **cannot perform an end-to-end analysis** in its current state. While the individual components are well-developed, they cannot be triggered as part of the main application flow.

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

The BettaFish project is a well-conceived and feature-rich public opinion analysis platform with an innovative agent collaboration mechanism. The individual components, particularly the agents' internal logic and the `MindSpider` crawler, are robust.

However, the project is currently **non-functional** due to the critical architectural flaw of missing API interfaces for its core analysis engines. To make the system work as intended, the primary task would be to implement Flask Blueprint interfaces for the `QueryEngine`, `MediaEngine`, and `InsightEngine`, following the example set by the `ReportEngine`.

## 8. Recent Analysis and Changes

During a recent analysis session on 2025-11-10, the following observations and changes were made:

### Analysis of Recently Modified Files

An analysis of files modified after 20:00 revealed recent development activity in the following areas:
- **Engine APIs**: The API endpoints for `InsightEngine`, `MediaEngine`, and `QueryEngine` were recently modified.
- **Frontend**: The main user interface file, `templates/index.html`, was also updated.

A deeper investigation into these files provided a comprehensive understanding of the project's architecture, revealing a sophisticated multi-agent system for public opinion analysis. The core components and their interactions were mapped out, and the technology stack was identified.

### Bug Discovery and Fix

A bug was identified in the `templates/index.html` file related to the styling of the "Forum Engine" messages.

- **The Bug**: The CSS selectors used to apply different colors to messages from different engines were using the `:has()` pseudo-class. This pseudo-class has limited browser support, causing the messages to be displayed without the intended color-coding in many browsers.

- **The Fix**: To resolve this issue, the following changes were implemented:
    1. The CSS was updated to remove the dependency on the `:has()` pseudo-class and instead use direct class selectors (e.g., `.forum-message.query-engine`).
    2. The `addForumMessage` JavaScript function was modified to dynamically add the appropriate class (e.g., `query-engine`, `insight-engine`) to each message `div` based on its source.

This change ensures that the forum messages are now styled correctly across all modern browsers, improving the user experience of the "Forum Engine" feature.
