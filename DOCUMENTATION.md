# GFC Financial Chatbot - Brief Documentation

**Project:** BCG Virtual Experience Program - Financial Chatbot Development  
**Type:** Rule-based Python chatbot (not machine learning)  
**Companies:** Microsoft, Tesla, Apple  
**Fiscal years:** 2023, 2024, 2025  
**Currency and unit:** USD millions

## 1. Purpose

The chatbot converts the financial dataset from the earlier analysis task into an interactive question-and-answer tool. It retrieves values for five metrics, compares companies and years, identifies highest and lowest performers, and remembers the last topic for follow-up questions.

## 2. Files

| File | Purpose |
|---|---|
| `chatbot.py` | Core rule engine, data access, response formatting, CLI |
| `app.py` | Streamlit chat and voice interface |
| `voice_input.py` | Local English speech-to-text |
| `financial_data_2023_2025.csv` | Nine records from SEC Form 10-K filings |
| `test_chatbot.py` | 31 chatbot tests |
| `test_voice_input.py` | Voice input validation tests |
| `requirements.txt` | Required packages |
| `README.md` | Full documentation |
| `DOCUMENTATION.md` | This short summary |

## 3. How It Works

1. The user enters a question.
2. The input is lowercased and punctuation is removed.
3. Rules detect the company, metric, and year.
4. A branch is selected: single lookup, comparison, highest/lowest, follow-up, or error.
5. Pandas data is retrieved by `(company, year)`.
6. The value is formatted as USD millions and billions.
7. A source line shows the filing date and fiscal year end.

The chatbot uses `if`/`elif`/`else` logic and keyword matching. It does not use an LLM or a trained model.

## 4. Supported Query Types

- Greeting/small talk: "Hiii!", "How are you?", "Thanks!"
- Company profile: "Tell me about Apple" or "What products does Tesla make?"
- Voice input: Speak an English question with the local microphone control.
- Single metric: "What was Microsoft's revenue in 2025?"
- Company-year comparison: "Compare Apple's revenue in 2024 and 2025."
- Company comparison: "Compare Microsoft and Apple net income in 2025."
- Three-company comparison: "Compare all three companies' revenue in 2025."
- Highest/lowest: "Which company had the highest operating cash flow?"
- Follow-up: "What about 2024?" or "And Tesla?"
- Commands: `help`, `examples`, `companies`, `reset`, `quit`

## 5. Example Interaction

```text
You: What was Apple's net income in 2024?

Chatbot: Apple's net income in fiscal year 2024 was $93,736 million
(about $93.7 billion).
Source: Apple FY2024 Form 10-K, filed 2024-11-01
(fiscal year ended 2024-09-28).
```

## 6. Data Accuracy

All values were taken from Item 8 of the relevant Form 10-K:

- Revenue and net income: Consolidated Statements of Income / Operations.
- Assets and liabilities: Consolidated Balance Sheets.
- Operating cash flow: Consolidated Statements of Cash Flows.

Each row in the CSV includes the direct SEC URL, filing date, fiscal year end, and source section.

## 7. Testing

Run:

```bash
python -m unittest -v
```

The suite covers:

- Nine unique company-year records.
- No missing core values.
- Correct numeric types.
- Five single-metric lookups.
- Year and company comparisons.
- Highest and lowest queries.
- Greeting, small-talk, company-profile, and three-company comparison questions.
- Voice-input validation.
- Follow-up state.
- Reset behavior.
- Unknown company, unsupported ratio, and empty input.

Result: **33 tests passed**.

## 8. Limitations

- Only predefined patterns are supported.
- No natural language understanding or machine learning.
- Only three companies, three years, and five metrics.
- No ratio, forecast, or real-time market data.
- Voice recognition is English-only and downloads its model on first use.
- Memory is limited to the last company, metric, and year.
- Fiscal years cover different 12-month periods across companies.

## 9. How to Run

```bash
pip install -r requirements.txt
python chatbot.py
```

Optional web interface:

```bash
streamlit run app.py
```

For voice input, click **Ask by voice (English)** and allow microphone access.
The first request downloads an approximately 40 MB Vosk model. Recordings are
transcribed locally and are not sent to an external speech service.
