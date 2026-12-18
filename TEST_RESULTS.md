# Test Results

Command:

```bash
python -m unittest -v
```

Result:

```text
.................................
----------------------------------------------------------------------
Ran 33 tests in 0.411s

OK
```

## Test Coverage

### Data layer (4 tests)

- Nine unique company-year records.
- No duplicate company-year pairs.
- No missing core values.
- All five financial metrics are numeric.

### Single lookups (5 tests)

- Microsoft revenue FY2025 = 281,724.
- Apple net income FY2024 = 93,736.
- Tesla total assets FY2025 = 137,806.
- Apple operating cash flow FY2025 = 111,482.
- Missing year defaults to the latest available year.

### Comparisons (4 tests)

- Same company across two years.
- Two companies in one year.
- Highest net income in the latest year.
- Lowest operating cash flow in FY2024.

### Company profiles and greetings (13 tests)

- `hii` returns a greeting response.
- Extended greetings such as "Hiiii there!" are recognized.
- Common small talk, thanks, and goodbye receive friendly replies.
- `hii what was Apple's revenue in 2025?` returns the Apple revenue.
- Apple profile includes the founding date, founders, and headquarters.
- Tesla profile includes Martin Eberhard and Marc Tarpenning.
- Product and company-profile follow-up questions use profile data.
- "Tell me about all three companies" includes Microsoft, Tesla, and Apple.
- Revenue comparison includes all three companies.

### Voice input validation (2 tests)

- Empty audio is rejected clearly.
- Invalid WAV recordings are rejected clearly.

### State and error handling (5 tests)

- Follow-up year keeps the previous company and metric.
- Reset clears conversation memory.
- Unknown company returns a helpful message.
- Ratio questions return a scope limitation message.
- Empty input returns a prompt.

## Manual Checks

| Query | Expected | Result |
|---|---|---|
| hii | Friendly greeting | Pass |
| How are you? | Friendly small-talk response | Pass |
| What products does Tesla make? | Tesla profile with products | Pass |
| Tell me about Apple | Founded April 1, 1976; Cupertino HQ; latest financials | Pass |
| Who founded Tesla? | Martin Eberhard and Marc Tarpenning | Pass |
| Tell me about all three companies | Summary of Microsoft, Tesla, Apple | Pass |
| What was Microsoft's revenue in 2025? | 281,724 | Pass |
| What was Apple's net income in 2024? | 93,736 | Pass |
| Compare Microsoft's revenue in 2023 and 2025. | 211,915 and 281,724 | Pass |
| Compare all three companies' revenue in 2025. | Values for all three companies | Pass |
| Voice: "What products does Tesla make?" | Local transcription triggers the Tesla profile | Pass |
| Which company had the highest net income? | Apple, 112,010 | Pass |
| What about 2024? | Keeps prior company and metric | Pass |
| Unknown company: Amazon | Helpful error message | Pass |
