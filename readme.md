# HR AI Agent with MCP, LangGraph & Ollama

## Overview

An AI-powered HR assistant built using LangGraph, Ollama, and the Model Context Protocol (MCP).

The assistant uses a locally hosted Qwen model to answer HR-related questions by retrieving employee information from a SQLite database, reading company policy documents, and searching the public web for external information.

## Features

- Employee lookup by name
- Employee listing by department
- HR policy retrieval
- Public web search for external information
- MCP-based tool integration
- Local LLM inference using Ollama
- Conversational interaction
- Tool selection by the AI agent

## Architecture

User Question → Qwen LLM → LangGraph Agent → MCP Tools → Data Sources → Tool Results → LLM → Final Answer

## Technologies

- Python
- LangGraph
- LangChain
- Model Context Protocol (MCP)
- Ollama
- Qwen 2.5 7B
- SQLite
- DuckDuckGo Search

## MCP Tools

| Tool | Purpose |
|---|---|
| `find_employee` | Retrieve employee information by name |
| `list_employees_by_department` | List employees in a department |
| `read_policy` | Retrieve HR policy information |
| `web_search` | Search public information on the web |

## Project Structure

```text
hr-ai-agent-mcp-ollama/
├── agent.py
├── server.py
├── setup_db.py
├── policies.txt
├── requirements.txt
├── README.md
└── .gitignore
```

## Prerequisites

- Python 3.10+
- Ollama installed
- Qwen model downloaded

## Setup

### 1. Download the Ollama model

```bash
ollama pull qwen2.5:7b
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Create the sample employee database

```bash
python setup_db.py
```

### 4. Run the AI assistant

```bash
python agent.py
```

## Example Questions

- Find employee Ravi
- Who is working in Engineering?
- What is the leave policy?
- How many days can employees work from home?
- What is the reimbursement policy?
- What is the latest Python version?

## How It Works

1. The user enters a question.
2. Qwen interprets the question.
3. LangGraph manages the AI agent and tool-calling workflow.
4. The agent selects the appropriate MCP tool.
5. The MCP server retrieves information from the database, policies, or web search.
6. Tool results are returned to the LLM.
7. The LLM generates a final response.

## Security Note

This project uses synthetic employee data for demonstration purposes. It is not intended for production HR use without authentication, access controls, data protection, and appropriate authorization for sensitive employee information.

## Purpose

This project demonstrates AI agents, local LLM integration, MCP tool development, database retrieval, policy retrieval, and external web-search integration.