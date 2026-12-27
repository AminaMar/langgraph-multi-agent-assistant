# 🤖 Multi-Agent Assistant with LangChain & LangGraph

A small multi-agent assistant built with **LangChain**, **LangGraph** and **Groq** (free tier), with a **Gradio** chat interface.

You just ask a question: a **router** decides automatically which agent answers — no manual selection needed.

## ✨ Features

- 🧭 **Automatic routing**: a LangGraph router sends each question to the right agent (or chains two of them).
- 🧮 **Maths agent** — 3 tools: calculator, unit converter, statistics.
- 🌍 **Info agent** — 4 tools: Wikipedia, weather, date/time, web search.
- 💬 **Chat path** for greetings and small talk (no tools needed).
- 🔀 **Transparent**: the path taken (router → agents → synthesis) is shown under every answer.
- 🧠 **Conversation memory**: the last messages are passed as context, so follow-ups like *"convert that temperature"* work.

## 🗺️ Architecture

![LangGraph architecture](docs/graph.png)

| Concept | How it is used |
|---|---|
| **State** | A shared dictionary (`question`, `route`, results, `trace`) read and updated by every node |
| **Nodes** | `router`, `info`, `maths`, `chat`, `synthesize` |
| **Conditional edges** | The router's decision picks the next node |
| **Reducer** | `trace` uses `operator.add`, so each node appends its step |

Examples of paths:

| Question | Path |
|---|---|
| "Hello!" | Router → Chat |
| "What is 15% of 2400?" | Router → Maths → Synthesis |
| "Who was Ibn Khaldun?" | Router → Info → Synthesis |
| "Weather in Tlemcen, in Fahrenheit?" | Router → Info → Maths → Synthesis |

## 📁 Project structure

```
.
├── app.py                          # run the app locally
├── requirements.txt
├── .env.example                    # copy to .env and add your key
├── notebooks/
│   └── multi_agent_assistant.ipynb # self-contained Google Colab version
├── src/
│   ├── config.py                   # Groq model selection (with fallbacks)
│   ├── tools.py                    # the 7 tools
│   ├── agents.py                   # Maths and Info agents
│   ├── graph.py                    # LangGraph router + nodes
│   ├── ui.py                       # Gradio chat interface
│   └── utils.py
└── docs/
    └── graph.png
```

## 🚀 Quick start

### Option 1 — Google Colab (easiest)

1. Get a free API key at <https://console.groq.com/keys>.
2. Open `notebooks/multi_agent_assistant.ipynb` in Google Colab  
   ([open from GitHub](https://colab.research.google.com/github/YOUR_USERNAME/langgraph-multi-agent-assistant/blob/main/notebooks/multi_agent_assistant.ipynb) — replace `YOUR_USERNAME`).
3. In Colab, open 🔑 **Secrets**, add `GROQ_API_KEY`, and enable notebook access.
4. Run all cells. The last one prints a public Gradio link.

### Option 2 — Run locally

```bash
git clone https://github.com/YOUR_USERNAME/langgraph-multi-agent-assistant.git
cd langgraph-multi-agent-assistant
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                 # then put your GROQ_API_KEY inside
python app.py
```

Open the local URL shown in the terminal.

## 💬 Questions to try

```
Hello! What can you do?
What is 15% of 2400?
Convert 42 km to miles
Who was Ibn Khaldun?
What are the latest news about artificial intelligence?
What's the weather in Tlemcen? Convert the temperature to Fahrenheit.
Find the current Bitcoin price and compute the cost of 3 Bitcoin.
```

Follow-up test (same conversation): *"What's the weather in Oran?"* then *"Convert that temperature to Fahrenheit."*

## 🛠️ Tools

| Agent | Tool | Description |
|---|---|---|
| Maths | `calculator` | Evaluates math expressions |
| Maths | `convert_units` | km, m, cm, mile, kg, g, lb, °C/°F |
| Maths | `describe_numbers` | Mean, median, min, max |
| Info | `wikipedia` | Summary of a topic (French, then English) |
| Info | `weather` | Current weather via Open-Meteo (no key needed) |
| Info | `date_time` | Current date/time for any timezone |
| Info | `web_search` | DuckDuckGo search for news and prices |

## 🧰 Tech stack

LangChain · LangGraph · Groq (Llama / GPT-OSS models) · Gradio · Open-Meteo · Wikipedia API · DuckDuckGo

## ⚠️ Notes & troubleshooting

- **Rate limits**: the free Groq tier is limited. A question using both agents makes several model calls (router, Info, Maths, synthesis). If a model is exhausted, `get_llm()` automatically tries the next one in `src/config.py`.
- **Web search** (DuckDuckGo) may occasionally be blocked after many requests; the agent keeps working and reports the error.
- The calculator uses a restricted `eval` (no builtins) — fine for a demo, replace it with a proper expression parser for production.
- Model names change over time: if you get a "model not found" error, update the list in `src/config.py` using <https://console.groq.com/docs/models>.

## 📄 License

MIT — see [LICENSE](LICENSE).
