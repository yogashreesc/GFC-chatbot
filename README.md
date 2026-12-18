# GFC Financial Chatbot

A beginner-friendly, rule-based financial chatbot built with **Python**, **Pandas**, and an optional **Streamlit** web interface. It answers predefined questions about **Microsoft**, **Tesla**, and **Apple** using verified financial data from official **SEC Form 10-K** annual reports for fiscal years **2023, 2024, and 2025**.

This project was completed as part of the **BCG Virtual Experience Program** and builds directly on the earlier financial data extraction and analysis task.

> **Important:** This is a rule-based prototype, not a machine learning or large-language-model chatbot. It uses deterministic `if`/`elif`/`else` logic, keyword matching, and a Pandas dataset. It does not generate free-form answers or learn from conversations.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Features](#2-features)
3. [Project Structure](#3-project-structure)
4. [Dataset](#4-dataset)
5. [Installation](#5-installation)
6. [How to Run](#6-how-to-run)
7. [How to Use the Chatbot](#7-how-to-use-the-chatbot)
8. [Supported Questions](#8-supported-questions)
9. [How the Rule-Based Logic Works](#9-how-the-rule-based-logic-works)
10. [Conversation State Management](#10-conversation-state-management)
11. [Error Handling](#11-error-handling)
12. [Testing](#12-testing)
13. [Uploading the Project to GitHub](#13-uploading-the-project-to-github)
14. [Data Sources and Verification](#14-data-sources-and-verification)
15. [Design Decisions](#15-design-decisions)
16. [Limitations](#16-limitations)
17. [Future Enhancements](#17-future-enhancements)
18. [Troubleshooting](#18-troubleshooting)
19. [Acknowledgements](#19-acknowledgements)

---

## 1. Project Overview

The GFC Financial Chatbot transforms a static financial dataset into an interactive question-and-answer experience. A user can ask for a specific company metric in a specific year, compare two years, compare two companies, or ask which company performed best on a metric.

The chatbot follows a simple pipeline:

```text
User question
    -> normalize text (lowercase, remove punctuation)
    -> detect company, metric, and fiscal year
    -> apply rule-based branch (lookup, comparison, highest/lowest, follow-up)
    -> retrieve the record from the Pandas DataFrame
    -> format a readable response with the SEC source
```

The goal is not to imitate a general-purpose AI assistant. The goal is to demonstrate how structured financial data, deterministic rules, and basic conversation memory can produce reliable and explainable answers.

### Objectives

- Integrate the financial dataset from the previous analysis task.
- Build a rule-based chatbot in Python.
- Retrieve values by company, metric, and fiscal year.
- Support company and year comparisons.
- Implement simple conversation state.
- Handle unsupported questions gracefully.
- Present financial values in plain language.

---

## 2. Features

| Feature | Description |
|---|---|
| Rule-based intent matching | Uses keyword rules and regular expressions, not a trained model |
| Five financial metrics | Revenue, net income, total assets, total liabilities, operating cash flow |
| Three companies | Microsoft, Tesla, Apple |
| Three fiscal years | 2023, 2024, 2025 |
| Single-value lookup | "What was Microsoft's revenue in 2025?" |
| Year comparison | "Compare Microsoft's revenue in 2023 and 2025." |
| Company comparison | "Compare Microsoft and Apple revenue in 2025." |
| Three-company comparison | "Compare all three companies' revenue in 2025." |
| Company profiles | Founded date, founders, headquarters, CEO, products, and latest financials |
| Casual conversation | Handles greetings such as `hiii`, plus "how are you?", thanks, and goodbye |
| Voice input | English speech-to-text using a local model; recordings stay on this computer |
| Highest/lowest | "Which company had the highest net income?" |
| Conversation memory | Remembers the last company, metric, and year for follow-ups |
| Graceful errors | Explains what is missing or unsupported |
| Source attribution | Includes the Form 10-K filing date and fiscal year end |
| CLI interface | Runs in any terminal with `python chatbot.py` |
| Streamlit interface | Optional browser-based chat with `streamlit run app.py` |
| Automated tests | 33 tests using Python's built-in `unittest` |

---

## 3. Project Structure

```text
gfc_financial_chatbot/
|
|-- chatbot.py                        # Core rule-based logic + command-line interface
|-- app.py                            # Streamlit web and voice interface
|-- voice_input.py                    # Local English speech-to-text
|-- financial_data_2023_2025.csv      # Nine-record financial dataset (USD millions)
|-- test_chatbot.py                   # 31 chatbot tests
|-- test_voice_input.py               # Voice input validation tests
|-- requirements.txt                  # Python dependencies
|-- README.md                         # Full project documentation
|-- DOCUMENTATION.md                  # Short submission-ready documentation
|-- TEST_RESULTS.md                   # Recorded automated and manual test results
|-- .gitignore                        # Files Git should ignore
```

### What each file does

- **`chatbot.py`** contains the `FinancialChatbot` class, data loading, text parsing, rule logic, response formatting, conversation memory, and the terminal chat loop.
- **`app.py`** wraps the same chatbot class in a Streamlit chat and voice interface.
- **`voice_input.py`** transcribes microphone recordings locally with Vosk.
- **`financial_data_2023_2025.csv`** is the single source of truth. Both interfaces read from it.
- **`test_chatbot.py`** verifies data integrity, lookups, comparisons, profiles, state, and error handling.
- **`requirements.txt`** lists the minimum packages needed.
- **`README.md`** is this document.
- **`DOCUMENTATION.md`** is a shorter summary suitable for assignment submission.
- **`TEST_RESULTS.md`** records the 23 passing unit tests and manual checks.

---

## 4. Dataset

The dataset contains **9 records** = 3 companies x 3 fiscal years.

| Column | Description |
|---|---|
| `Company` | Microsoft, Tesla, or Apple |
| `FiscalYear` | 2023, 2024, or 2025 |
| `FiscalYearEnd` | Exact fiscal year end date |
| `FilingDate` | Date the Form 10-K was filed with the SEC |
| `Revenue` | Total revenue, USD millions |
| `NetIncome` | Net income, USD millions |
| `TotalAssets` | Total assets, USD millions |
| `TotalLiabilities` | Total liabilities, USD millions |
| `OperatingCashFlow` | Net cash provided by operating activities, USD millions |
| `Currency` | USD |
| `Unit` | Millions |
| `SECURL` | Direct link to the filing |
| `SourceSection` | Financial statement location |

### Financial data used by the chatbot

| Company | FY | Revenue | Net Income | Total Assets | Total Liabilities | Operating Cash Flow |
|---|---:|---:|---:|---:|---:|---:|
| Microsoft | 2023 | 211,915 | 72,361 | 411,976 | 205,753 | 87,582 |
| Microsoft | 2024 | 245,122 | 88,136 | 512,163 | 243,686 | 118,548 |
| Microsoft | 2025 | 281,724 | 101,832 | 619,003 | 275,524 | 136,162 |
| Tesla | 2023 | 96,773 | 14,974 | 106,618 | 43,009 | 13,256 |
| Tesla | 2024 | 97,690 | 7,153 | 122,070 | 48,390 | 14,923 |
| Tesla | 2025 | 94,827 | 3,855 | 137,806 | 54,941 | 14,747 |
| Apple | 2023 | 383,285 | 96,995 | 352,583 | 290,437 | 110,543 |
| Apple | 2024 | 391,035 | 93,736 | 364,980 | 308,030 | 118,254 |
| Apple | 2025 | 416,161 | 112,010 | 359,241 | 285,508 | 111,482 |

All values are in **USD millions**, exactly as reported in the consolidated financial statements.

**Fiscal-year note:** Microsoft's fiscal year ends June 30, Apple's ends in late September, and Tesla's ends December 31. The FY2025 figures therefore cover slightly different 12-month periods. The chatbot reports each company's own fiscal year and does not pretend the periods are identical.

Tesla's net income is consolidated net income including noncontrolling interests, matching its cash flow statement.

---

## 5. Installation

### Prerequisites

- Python 3.9 or newer
- pip
- A terminal, VS Code, or Jupyter environment

### Step 1: Clone or download the project

```bash
git clone https://github.com/YOUR-USERNAME/gfc-financial-chatbot.git
cd gfc-financial-chatbot
```

If you are not using Git, download the files and open a terminal in the project folder.

### Step 2: Create a virtual environment (recommended)

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install dependencies

For the command-line chatbot only:

```bash
pip install pandas
```

For both the CLI and the Streamlit interface:

```bash
pip install -r requirements.txt
```

`requirements.txt` contains:

```text
pandas>=2.0.0
streamlit>=1.41.0
vosk>=0.3.45
```

---

## 6. How to Run

### Command-line chatbot

```bash
python chatbot.py
```

You will see:

```text
====================================================================
 GFC FINANCIAL CHATBOT - Rule-Based Prototype
 Microsoft | Tesla | Apple  |  Fiscal Years 2023-2025
====================================================================
Type a question, or type 'help' for instructions. Type 'quit' to exit.

You:
```

### Streamlit web interface

```bash
streamlit run app.py
```

Streamlit opens a local browser page, usually at `http://localhost:8501`.
Use **Ask by voice (English)** and allow microphone access to dictate a question.
The first voice request downloads an approximately 40 MB speech model. Speech
is transcribed locally; recordings are not sent to an external recognition service.

### Run the tests

```bash
python -m unittest -v
```

Expected result:

```text
Ran 33 tests in 0.0xxs

OK
```

---

## 7. How to Use the Chatbot

Type a question and press Enter. The chatbot accepts natural phrasing as long as it contains a recognized company, metric, and year.

### Supported commands

| Command | Action |
|---|---|
| `help` | Show instructions and sample questions |
| `examples` | Show example queries |
| `companies` | List supported companies |
| `reset` | Clear conversation memory |
| `quit` or `exit` | End the session |

### Example session

```text
You: What was Microsoft's revenue in 2025?

Chatbot: Microsoft's total revenue in fiscal year 2025 was $281,724 million
(about $281.7 billion).
Source: Microsoft FY2025 Form 10-K, filed 2025-07-30
(fiscal year ended 2025-06-30).

You: What about 2024?

Chatbot: Microsoft's total revenue in fiscal year 2024 was $245,122 million
(about $245.1 billion).
Source: Microsoft FY2024 Form 10-K, filed 2024-07-30
(fiscal year ended 2024-06-30).

You: Compare Microsoft's revenue in 2023 and 2025.

Chatbot: Microsoft's total revenue increased from $211,915 million in FY2023
to $281,724 million in FY2025, a change of $69,809 million (+32.94%).
```

---

## 8. Supported Questions

### Company profiles and history

- Tell me about Apple.
- When was Microsoft founded?
- Who founded Tesla?
- Where is Apple headquartered?
- Who is the CEO of Microsoft?
- What does Tesla do?
- Tell me about all three companies.

Each profile includes the founding date, founders, headquarters, CEO, industry, key products, stock ticker, fiscal year, and the latest reported financials.

### Single-value lookups

- What was Microsoft's revenue in 2025?
- What was Apple's net income in 2024?
- What were Tesla's total assets in 2025?
- What were Microsoft's total liabilities in 2023?
- What was Apple's operating cash flow in 2025?
- What was Tesla's revenue?

If the year is omitted, the chatbot uses the latest available year (2025).

### Year comparisons

- Compare Microsoft's revenue in 2023 and 2025.
- How did Tesla's net income change over the three years?
- Compare Apple's operating cash flow in 2024 and 2025.

### Company comparisons

- Compare Microsoft and Apple revenue in 2025.
- Compare all three companies' revenue in 2025.
- Which company had higher net income in 2024?
- Compare Tesla and Microsoft total assets in 2025.

### Highest and lowest

- Which company had the highest net income?
- Which company had the highest revenue in 2024?
- Which company had the lowest operating cash flow in 2024?
- Which company had the highest total assets?

If no year is given for a highest/lowest question, the chatbot uses FY2025.

### Follow-up questions

After asking about a company and metric, you can ask:

- What about 2024?
- And 2023?
- And Tesla?
- What about Apple?
- What about net income?

The chatbot remembers the most recent company, metric, and year.

### Greetings

The chatbot responds to greetings such as `hi`, `hiii`, `hello`, `hey`, and `namaste`.
It also handles common conversational messages such as "How are you?", "Thanks!",
and "Goodbye". You can combine a greeting with a question:
`hiii what was Apple's revenue in 2025?`

### Unsupported questions

The chatbot responds politely when it cannot answer. For example:

```text
You: What was Amazon's revenue in 2025?

Chatbot: I could not identify a company. Please mention Microsoft, Tesla,
or Apple. Type 'examples' to see sample questions.
```

Calculated ratios such as profit margin are outside this prototype's scope:

```text
You: What was Microsoft's profit margin?

Chatbot: This prototype reports the five core financial statement metrics.
Calculated ratios such as profit margin and debt-to-assets are covered in
the analysis notebook, not in this rule-based chatbot.
```

---

## 9. How the Rule-Based Logic Works

The chatbot does not use machine learning. It uses a sequence of deterministic checks.

### Step 1: Normalize the input

```python
text = query.lower().strip()
text = re.sub(r"[^a-z0-9' ]+", " ", text)
```

This makes `"What was Microsoft's revenue in 2025?"` become `"what was microsoft's revenue in 2025"`. Lowercasing and removing punctuation make keyword matching more reliable.

### Step 2: Detect entities

- **Company detection** checks aliases such as `microsoft`, `msft`, `tesla`, `tsla`, `apple`, and `aapl`.
- **Metric detection** checks phrases such as `revenue`, `sales`, `net income`, `profit`, `total assets`, `liabilities`, and `operating cash flow`.
- **Year detection** uses a regular expression for 2023, 2024, or 2025.

Metric aliases are checked in a deliberate order. For example, `"operating cash flow"` is checked before the generic `"cash flow"`, and `"net income"` is checked before `"profit"`, so the more specific phrase wins.

### Step 3: Choose a rule

The `process()` method checks rules in this order:

1. Greeting and built-in commands.
2. Unsupported ratio terms.
3. Highest/lowest question.
4. Comparison question.
5. Single lookup with company, metric, and year.
6. Single lookup with a default latest year.
7. Follow-up question using conversation memory.
8. Partial lookup or a helpful error message.

Order matters. For example, a comparison question contains two years, so it must be handled before a single lookup, otherwise the chatbot would answer only the first year.

### Step 4: Retrieve the record

Records are stored in a dictionary keyed by `(company, year)`:

```python
self.records[(row["Company"], int(row["FiscalYear"]))] = row.to_dict()
```

A lookup is therefore a direct dictionary access rather than a slow table scan.

### Step 5: Format the answer

The chatbot converts numbers into readable strings:

```python
f"${value:,.0f} million"
```

It also adds a billions approximation and a source line with the filing date and fiscal year end.

### Example of the core rule

```python
if companies and metric and years:
    return self._answer_single(companies[0], metric, years[0])
```

This is the simplest rule: if the question contains a company, a metric, and a year, return that exact value.

---

## 10. Conversation State Management

The chatbot stores three attributes:

```python
self.last_company = None
self.last_metric = None
self.last_year = None
```

Whenever it answers a successful lookup, it updates these values. Follow-up questions then reuse them.

Example:

```text
You: What was Apple's net income in 2025?
Bot: Apple's net income in FY2025 was $112,010 million.

You: What about 2024?
Bot: Apple's net income in FY2024 was $93,736 million.
```

The second question contains only a year, but the chatbot remembers `Apple` and `NetIncome`.

The `reset` command clears all three values:

```python
def reset(self):
    self.last_company = None
    self.last_metric = None
    self.last_year = None
```

State is kept in memory only. Closing the program clears it.

---

## 11. Error Handling

The chatbot handles several failure cases without crashing:

| Situation | Response |
|---|---|
| Empty input | Asks the user to type a question |
| Unknown company | Says it could not identify a company and lists supported ones |
| Missing metric | Lists the five supported metrics |
| Unknown year | Explains which years are available for that company |
| Unsupported ratio | Explains that ratios are outside the prototype's scope |
| Missing CSV | Shows a clear file-not-found message with the expected path |
| Missing columns | Raises a descriptive `ValueError` listing the missing columns |

Example of a missing-data response:

```text
I do not have Microsoft's total revenue for FY2022. Available years are 2023, 2024, 2025.
```

The program does not invent values. If a record is absent, it says so.

---

## 12. Testing

The project includes **33 automated tests**: 31 chatbot tests in `test_chatbot.py`
and 2 voice-input validation tests in `test_voice_input.py`.

### Data layer tests

- Dataset has exactly nine records.
- Company-year pairs are unique.
- No missing core values.
- All five metrics are numeric.

### Single lookup tests

- Microsoft revenue FY2025 = 281,724.
- Apple net income FY2024 = 93,736.
- Tesla total assets FY2025 = 137,806.
- Apple operating cash flow FY2025 = 111,482.
- Missing year defaults to the latest year.

### Comparison tests

- Same company across two years.
- Two companies in one year.
- All three companies in one year.
- Highest net income uses FY2025.
- Lowest operating cash flow in FY2024 returns Tesla.

### State and error tests

- Follow-up year keeps the previous company and metric.
- Reset clears memory.
- Unknown company gets a helpful message.
- Ratio questions are rejected gracefully.
- Empty input gets a prompt.
- Greetings, small talk, company-profile questions, and voice-input validation.

Run them with:

```bash
python -m unittest -v
```

All 33 tests pass against the supplied dataset and voice-input validation cases.

### Manual test checklist

- Ask about each company.
- Ask about each metric.
- Ask about each year.
- Ask a comparison between two years.
- Ask a comparison between two companies.
- Ask a highest and a lowest question.
- Ask a follow-up with only a year.
- Ask a follow-up with only a company.
- Try a greeting, small-talk prompt, and a company-profile question.
- Record a voice question and confirm its transcript is answered.
- Compare all three companies for one metric.
- Ask an unsupported question.
- Type `reset` and confirm memory is cleared.

---

## 13. Uploading the Project to GitHub

You can upload every file separately through the GitHub website. GitHub preserves the folder structure when you drag files into the upload page.

### Option A: GitHub website (no command line)

1. Sign in to GitHub.
2. Click **New repository**.
3. Name it `gfc-financial-chatbot`.
4. Choose **Public** or **Private**.
5. Do **not** initialize with a README if you already have one.
6. Click **Create repository**.
7. On the empty repository page, click **Add file > Upload files**.
8. Drag in these files one by one, or select them all:
   - `chatbot.py`
   - `app.py`
   - `voice_input.py`
   - `financial_data_2023_2025.csv`
   - `test_chatbot.py`
   - `test_voice_input.py`
   - `requirements.txt`
   - `README.md`
   - `DOCUMENTATION.md`
   - `.gitignore`
9. Do **not** upload `__pycache__`, `.pyc` files, or your virtual environment folder.
10. Add a commit message such as `Add GFC rule-based financial chatbot`.
11. Click **Commit changes**.

To upload files separately, repeat **Add file > Upload files** for each file and commit after each one. This creates a separate commit per file, which is useful if you want a visible history of your work.

### Option B: Git command line

```bash
git init
git add chatbot.py
git commit -m "Add rule-based chatbot logic"
git add app.py voice_input.py
git commit -m "Add Streamlit chat and local voice input"
git add financial_data_2023_2025.csv
git commit -m "Add SEC financial dataset"
git add test_chatbot.py test_voice_input.py
git commit -m "Add chatbot and voice tests"
git add requirements.txt .gitignore
git commit -m "Add project configuration"
git add README.md DOCUMENTATION.md
git commit -m "Add documentation"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/gfc-financial-chatbot.git
git push -u origin main
```

### What not to commit

The `.gitignore` file already excludes:

```text
__pycache__/
*.py[cod]
.venv/
venv/
env/
.ipynb_checkpoints/
.DS_Store
*.log
.streamlit/secrets.toml
```

### Recommended repository description

> Rule-based financial chatbot in Python and Pandas that answers questions about Microsoft, Tesla, and Apple using SEC 10-K data (FY2023-FY2025).

### Recommended topics

`python`, `pandas`, `chatbot`, `financial-analysis`, `sec-edgar`, `streamlit`, `rule-based`, `bcg-virtual-experience`

---

## 14. Data Sources and Verification

All figures come from **Item 8 - Financial Statements and Supplementary Data** in each company's Form 10-K.

### Where each metric appears

| Metric | Financial statement |
|---|---|
| Total Revenue | Consolidated Statements of Income (Tesla: Statements of Operations) |
| Net Income | Consolidated Statements of Income (Tesla: Statements of Operations) |
| Total Assets | Consolidated Balance Sheets |
| Total Liabilities | Consolidated Balance Sheets |
| Operating Cash Flow | Consolidated Statements of Cash Flows |

### SEC EDGAR company pages

- Microsoft, CIK 0000789019: https://www.sec.gov/edgar/browse/?CIK=789019
- Tesla, CIK 0001318605: https://www.sec.gov/edgar/browse/?CIK=1318605
- Apple, CIK 0000320193: https://www.sec.gov/edgar/browse/?CIK=320193

### Direct filing links

| Company | FY | Filing date | Link |
|---|---|---|---|
| Microsoft | 2023 | 2023-07-27 | https://www.sec.gov/Archives/edgar/data/789019/000095017023035122/msft-20230630.htm |
| Microsoft | 2024 | 2024-07-30 | https://www.sec.gov/Archives/edgar/data/789019/000095017024087843/msft-20240630.htm |
| Microsoft | 2025 | 2025-07-30 | https://www.sec.gov/Archives/edgar/data/789019/000095017025100235/msft-20250630.htm |
| Tesla | 2023 | 2024-01-29 | https://www.sec.gov/Archives/edgar/data/1318605/000162828024002390/tsla-20231231.htm |
| Tesla | 2024 | 2025-01-30 | https://www.sec.gov/Archives/edgar/data/1318605/000162828025003063/tsla-20241231.htm |
| Tesla | 2025 | 2026-01-29 | https://www.sec.gov/Archives/edgar/data/1318605/000162828026003952/tsla-20251231.htm |
| Apple | 2023 | 2023-11-03 | https://www.sec.gov/Archives/edgar/data/320193/000032019323000106/aapl-20230930.htm |
| Apple | 2024 | 2024-11-01 | https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240928.htm |
| Apple | 2025 | 2025-10-31 | https://www.sec.gov/Archives/edgar/data/320193/000032019325000079/aapl-20250927.htm |

Every value in the chatbot can be traced back to a filing through the `SECURL` column in the CSV.

---

## 15. Design Decisions

### Why CSV instead of a database

A nine-row dataset does not need a database. CSV is portable, human-readable, easy to version-control, and directly loadable with `pandas.read_csv()`. It also keeps the project beginner-friendly.

### Why a class instead of global functions

The `FinancialChatbot` class bundles the data, rules, and memory in one place. This makes it easy to create a fresh chatbot for each test and avoids hidden global state.

### Why aliases

Users rarely type full company names. Accepting `MSFT`, `TSLA`, and `AAPL` improves usability without adding complexity.

### Why order rules carefully

A question like "Compare Microsoft's revenue in 2023 and 2025" contains one company, one metric, and two years. If the single-lookup rule ran first, it would answer only FY2023. The comparison rule therefore runs first.

### Why show the source

Financial answers should be auditable. Each lookup includes the filing date and fiscal year end, and the CSV stores the direct SEC URL.

### Why not answer ratios

The prototype is intentionally limited to the five raw metrics. Ratio calculations belong to the analysis notebook. Rejecting them clearly is better than returning an incorrect answer.

---

## 16. Limitations

- Supports predefined question patterns only.
- Does not understand complex or ambiguous natural language.
- Does not use NLP, machine learning, or an LLM.
- Does not learn from previous conversations.
- Conversation memory is limited to the last company, metric, and year.
- Covers only three companies and three fiscal years.
- Covers only five financial metrics.
- Does not calculate ratios, growth rates, or forecasts.
- Voice recognition is English-only and downloads its model on first use.
- Does not retrieve real-time stock prices or new SEC filings.
- Depends entirely on the accuracy of the supplied CSV.
- Treats all values as USD millions without adjusting for fiscal-year timing differences.
- Is not a substitute for professional financial analysis or investment advice.

---

## 17. Future Enhancements

- Add NLP with spaCy or an LLM for flexible question understanding.
- Add ratio and growth calculations to the rule set.
- Expand the dataset to more companies and more years.
- Add charts directly inside the Streamlit interface.
- Store conversation history in a database.
- Retrieve filings automatically from SEC EDGAR.
- Add user authentication and usage logging.
- Deploy the Streamlit app to Streamlit Community Cloud.
- Add confidence scores and source snippets to each answer.
- Add text-to-speech output.

---

## 18. Troubleshooting

### `ModuleNotFoundError: No module named 'pandas'`

Install Pandas:

```bash
pip install pandas
```

If you use a virtual environment, make sure it is activated first.

### `FileNotFoundError: Dataset not found`

The chatbot expects `financial_data_2023_2025.csv` in the same folder as `chatbot.py`. Either move the CSV there or pass a custom path:

```python
bot = FinancialChatbot("path/to/financial_data_2023_2025.csv")
```

### `streamlit: command not found`

Install Streamlit:

```bash
pip install streamlit
```

Then run:

```bash
python -m streamlit run app.py
```

### Voice input does not work

Allow microphone access for the local app in your browser. The first voice
request needs an internet connection to download the local English speech model.
After the download, transcription runs locally.

### The chatbot says it cannot identify a company

Use one of the supported names or tickers: Microsoft, MSFT, Tesla, TSLA, Apple, AAPL.

### The chatbot gives an unexpected year

If you omit the year, it defaults to the latest available year (2025). For highest/lowest questions, it also defaults to FY2025. Include a year explicitly to avoid ambiguity.

---

## 19. Acknowledgements

- **BCG Virtual Experience Program** for the project brief and structure.
- **U.S. Securities and Exchange Commission (SEC EDGAR)** for public company filings.
- **Microsoft, Tesla, and Apple** for their published Form 10-K annual reports.
- **Pandas** and **Streamlit** open-source communities.

---

## License

This project is provided for educational purposes as part of the BCG Virtual Experience Program. The financial data belongs to the respective companies and is sourced from public SEC filings.
