
# Car Researcher Agent

An AI-powered car research assistant that provides real-time car information using OpenAI's agents framework and Tavily web search.

## Overview

The Car Researcher Agent is an intelligent chatbot that answers questions about cars by leveraging:
- **OpenAI GPT-5 Mini** for intelligent reasoning
- **Tavily API** for real-time web search
- **SQLite** for conversation memory management

## Features

- 🔍 Real-time web search for latest car information
- 💾 Persistent conversation history with SQLite sessions
- 🎨 Color-coded terminal output for better readability
- 🚗 Structured car information formatting (model, manufacturer, price, features, etc.)
- ⚡ Asynchronous processing for efficient performance

## Prerequisites

- Python 3.12+
- OpenAI API key
- Tavily API key

## Installation

## Installation

1. Set up a Miniconda environment:
```bash
conda create -n car-researcher python=3.12
conda activate car-researcher
```

2. Clone the repository:
```bash
git clone <repository-url>
cd car-researcher
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the project root:
```
OPENAI_API_KEY=your_openai_api_key
TAVILY_API_KEY=your_tavily_api_key
```

## Usage

Run the application:
```bash
python app.py
```

Then ask questions about cars:
```
What would you like to know today? (or type 'exit'): What's the latest Tesla Model 3?
```

Type `exit` to quit the application.

## Architecture

- **Agent**: Processes user queries and decides when to use web search
- **Tavily Search Tool**: Fetches real-time information from the web
- **SQLite Session**: Maintains conversation context and memory
- **OpenAI Client**: Powers the intelligent reasoning

## Response Format

The agent provides structured responses with:
- Car Model and Manufacturer
- Vehicle Type (Sedan, SUV, etc.)
- Price information
- Fuel type
- Key features
- Recent news updates

## Error Handling

The application validates API keys and user input, providing clear error messages for troubleshooting.
