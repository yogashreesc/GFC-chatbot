"""
GFC Financial Chatbot - Rule-Based Prototype
BCG Virtual Experience Program

A command-line chatbot that answers predefined financial questions using
SEC Form 10-K data for Microsoft, Tesla, and Apple (FY2023-FY2025).

Run:
    python chatbot.py
"""

from __future__ import annotations

import os
import re
from typing import Dict, List, Optional, Tuple

import pandas as pd

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "financial_data_2023_2025.csv")

COMPANY_ALIASES = {
    "microsoft": "Microsoft", "msft": "Microsoft", "micro soft": "Microsoft",
    "tesla": "Tesla", "tsla": "Tesla",
    "apple": "Apple", "aapl": "Apple",
}

METRIC_ALIASES = [
    ("NetIncome", ["net income", "net profit", "profit", "earnings", "bottom line"]),
    ("OperatingCashFlow", ["operating cash flow", "cash flow from operations",
                           "operating cash", "cash flow"]),
    ("TotalLiabilities", ["total liabilities", "liabilities"]),
    ("TotalAssets", ["total assets", "assets"]),
    ("Revenue", ["total revenue", "revenue", "sales", "top line", "turnover"]),
]

METRIC_LABELS = {
    "Revenue": "total revenue",
    "NetIncome": "net income",
    "TotalAssets": "total assets",
    "TotalLiabilities": "total liabilities",
    "OperatingCashFlow": "operating cash flow",
}

METRIC_HELP = (
    "revenue, net income, total assets, total liabilities, "
    "or operating cash flow"
)

COMPANY_HELP = "Microsoft, Tesla, or Apple"

GREETING_PATTERN = (
    r"(?:hi+|hey+|hello+|hola|namaste|good (?:morning|afternoon|evening))"
)

HELP_TEXT = f"""
I can answer questions about Microsoft, Tesla, and Apple for fiscal years 2023, 2024, and 2025.

Available metrics:
  - Total revenue
  - Net income
  - Total assets
  - Total liabilities
  - Operating cash flow

Try questions like:
  - Tell me about Apple
  - When was Microsoft founded?
  - What products does Tesla make?
  - What was Microsoft's revenue in 2025?
  - What was Apple's net income in 2024?
  - What were Tesla's total assets in 2025?
  - Compare Microsoft's revenue in 2023 and 2025.
  - Compare Microsoft and Apple revenue in 2025.
  - Compare all three companies' revenue in 2025.
  - Which company had the highest net income?
  - Which company had the lowest operating cash flow in 2024?
  - Tell me about all three companies

Follow-up questions work too:
  - What about 2024?
  - And Tesla?
  - What about net income?

Commands:
  help      Show this help message
  examples  Show example questions
  companies List supported companies
  reset     Clear conversation memory
  quit      Exit the chatbot
""".strip()

EXAMPLES_TEXT = """
Example questions:
  - Hiiii there!
  - How are you?
  - Tell me about Apple
  - What products does Tesla make?
  - When was Microsoft founded?
  - What was Microsoft's revenue in 2025?
  - What was Apple's net income in 2024?
  - Compare Microsoft's revenue in 2023 and 2025.
  - Compare all three companies' revenue in 2025.
  - Which company had the highest net income?
  - Tell me about all three companies.
""".strip()


COMPANY_PROFILES = {
    "Microsoft": {
        "founded": "April 4, 1975, in Albuquerque, New Mexico, USA",
        "founders": "Bill Gates and Paul Allen",
        "hq": "Redmond, Washington, USA",
        "ceo": "Satya Nadella",
        "industry": "Software, cloud computing, artificial intelligence, and consumer technology",
        "products": "Windows, Microsoft 365, Azure, Xbox, LinkedIn, and Copilot",
        "ticker": "MSFT (NASDAQ)",
        "fiscal_year": "Ends June 30",
        "summary": ("Microsoft develops operating systems, productivity software, cloud "
                    "infrastructure, gaming products, and enterprise AI services. Azure "
                    "and Microsoft 365 are major sources of recurring revenue."),
    },
    "Apple": {
        "founded": "April 1, 1976, in Los Altos, California, USA",
        "founders": "Steve Jobs, Steve Wozniak, and Ronald Wayne",
        "hq": "Apple Park, Cupertino, California, USA",
        "ceo": "John Ternus (as of late 2026)",
        "industry": "Consumer electronics, software, and digital services",
        "products": "iPhone, Mac, iPad, Apple Watch, AirPods, Apple TV, and Apple services",
        "ticker": "AAPL (NASDAQ)",
        "fiscal_year": "Ends in late September",
        "summary": ("Apple designs and sells smartphones, computers, tablets, wearables, "
                    "and digital services. The iPhone is its largest product business, "
                    "while services such as the App Store and iCloud add recurring revenue."),
    },
    "Tesla": {
        "founded": "July 1, 2003, in San Carlos, California, USA",
        "founders": "Martin Eberhard and Marc Tarpenning",
        "hq": "Austin, Texas, USA",
        "ceo": "Elon Musk",
        "industry": "Electric vehicles, energy storage, and clean energy",
        "products": "Model S, Model 3, Model X, Model Y, Cybertruck, energy storage, and solar products",
        "ticker": "TSLA (NASDAQ)",
        "fiscal_year": "Ends December 31",
        "summary": ("Tesla designs and manufactures electric vehicles and energy products. "
                    "It also operates a fast-charging network and sells battery storage and "
                    "solar systems. Elon Musk joined in 2004 and became CEO in 2008."),
    },
}

# ---------------------------------------------------------------------------
# Chatbot
# ---------------------------------------------------------------------------

class FinancialChatbot:
    """Rule-based financial chatbot with simple conversation memory."""

    def __init__(self, csv_path: str = DATA_FILE) -> None:
        self.csv_path = csv_path
        self.df = self._load_data(csv_path)
        self.records: Dict[Tuple[str, int], dict] = {}
        for _, row in self.df.iterrows():
            self.records[(row["Company"], int(row["FiscalYear"]))] = row.to_dict()

        self.last_company: Optional[str] = None
        self.last_metric: Optional[str] = None
        self.last_year: Optional[int] = None

    # -- data -------------------------------------------------------------

    @staticmethod
    def _load_data(path: str) -> pd.DataFrame:
        if not os.path.exists(path):
            raise FileNotFoundError(
                f"Dataset not found: {path}\n"
                "Place financial_data_2023_2025.csv in the same folder as chatbot.py."
            )
        df = pd.read_csv(path)
        required = {"Company", "FiscalYear", "Revenue", "NetIncome",
                    "TotalAssets", "TotalLiabilities", "OperatingCashFlow"}
        missing = required.difference(df.columns)
        if missing:
            raise ValueError(f"Dataset is missing columns: {sorted(missing)}")
        return df

    def available_years(self, company: str) -> List[int]:
        return sorted(int(y) for y in self.df.loc[self.df.Company == company, "FiscalYear"])

    # -- parsing ----------------------------------------------------------

    @staticmethod
    def normalize(text: str) -> str:
        text = text.lower().strip()
        text = text.replace("\u2019", "'").replace("\u2018", "'")
        text = re.sub(r"[^a-z0-9' ]+", " ", text)
        return re.sub(r"\s+", " ", text).strip()

    def extract_companies(self, text: str) -> List[str]:
        found: List[Tuple[int, str]] = []
        for alias, company in COMPANY_ALIASES.items():
            for match in re.finditer(rf"\b{re.escape(alias)}\b", text):
                found.append((match.start(), company))
        found.sort()
        result: List[str] = []
        for _, company in found:
            if company not in result:
                result.append(company)
        return result

    @staticmethod
    def extract_years(text: str) -> List[int]:
        years = [int(y) for y in re.findall(r"\b(20(?:23|24|25))\b", text)]
        result: List[int] = []
        for year in years:
            if year not in result:
                result.append(year)
        return result

    @staticmethod
    def extract_metric(text: str) -> Optional[str]:
        for metric, aliases in METRIC_ALIASES:
            for alias in aliases:
                if re.search(rf"\b{re.escape(alias)}\b", text):
                    return metric
        return None

    # -- formatting -------------------------------------------------------

    @staticmethod
    def money(value: float) -> str:
        value = float(value)
        sign = "-" if value < 0 else ""
        value = abs(value)
        return f"{sign}${value:,.0f} million"

    @staticmethod
    def billions(value: float) -> str:
        return f"${float(value) / 1000:,.1f} billion"

    def source_line(self, company: str, year: int) -> str:
        row = self.records.get((company, year))
        if not row:
            return ""
        return (f"Source: {company} FY{year} Form 10-K, filed "
                f"{row['FilingDate']} (fiscal year ended {row['FiscalYearEnd']}).")

    def lookup(self, company: str, metric: str, year: int) -> str:
        record = self.records.get((company, year))
        if record is None:
            return (f"I do not have {company}'s {METRIC_LABELS[metric]} for FY{year}. "
                    f"Available years are {', '.join(map(str, self.available_years(company)))}.")
        value = record[metric]
        label = METRIC_LABELS[metric]
        verb = "were" if metric in {"TotalAssets", "TotalLiabilities"} else "was"
        return (
            f"{company}'s {label} in fiscal year {year} {verb} "
            f"{self.money(value)} (about {self.billions(value)}).\n"
            f"{self.source_line(company, year)}"
        )

    # -- rules ------------------------------------------------------------

    def process(self, query: str) -> str:
        """Return a response for a user query."""
        raw = query.strip()
        if not raw:
            return "Please type a financial question. Type 'help' to see examples."

        text = self.normalize(raw)
        if not text:
            return "Please type a financial question. Type 'help' to see examples."

        greeting_pattern = rf"{GREETING_PATTERN}(?: there)?"
        if re.fullmatch(greeting_pattern, text):
            return ("Hello! I am the GFC Financial Chatbot. I can tell you about "
                    "Microsoft, Tesla, and Apple, including their company history and "
                    "financial results for FY2023-FY2025.\n"
                    "Try: 'Tell me about Apple' or 'What was Microsoft's revenue in 2025?'\n"
                    "Type 'help' or 'examples' to see more.")

        # Allow a greeting before a real question.
        text = re.sub(rf"^{greeting_pattern}[, ]+", "", text)

        if text in {"how are you", "how are you doing", "how is it going", "whats up", "what's up"}:
            return ("I'm doing well, thanks for asking! I can help with company profiles "
                    "and financial questions about Microsoft, Tesla, and Apple.")
        if text in {"thanks", "thank you", "thanks a lot", "thank you so much"}:
            return "You're welcome! Ask me about a company profile or its financial results."
        if text in {"bye", "goodbye", "see you", "see you later"}:
            return "Goodbye! Come back any time with a question about Microsoft, Tesla, or Apple."
        if text in {"who are you", "what are you", "what is your name"}:
            return ("I'm the GFC Financial Chatbot. I answer company-profile and financial "
                    "questions about Microsoft, Tesla, and Apple.")
        if text in {
            "help", "menu", "what can you do", "what questions can i ask",
            "can you help me",
        }:
            return HELP_TEXT
        if text in {"examples", "example", "example questions"}:
            return EXAMPLES_TEXT
        if text in {
            "companies", "company list", "company names", "which companies",
            "what companies", "what are the companies", "list companies",
        }:
            return ("I support three companies: Microsoft Corporation, Tesla, Inc., "
                    "and Apple Inc.")

        if re.search(r"\b(margin|ratio|percentage|percent)\b", text):
            return ("This prototype reports the five core financial statement metrics. "
                    "Calculated ratios such as profit margin and debt-to-assets are covered "
                    "in the analysis notebook, not in this rule-based chatbot.")

        companies = self.extract_companies(text)
        years = self.extract_years(text)
        metric = self.extract_metric(text)
        if not companies and re.search(r"\b(?:all three|all 3|the three)\b", text):
            companies = list(COMPANY_PROFILES)

        # Company profile / history question
        profile_terms = [
            "founded", "founder", "history", "headquarters", "head office",
            "headquartered", "ceo", "chief executive", "profile",
            "information", "what does", "what is", "who owns", "who is", "who was",
            "when was", "when did", "products", "product", "sell", "make",
            "industry", "ticker", "stock symbol", "stock ticker", "based", "located",
            "where is", "where are",
        ]
        profile_question = (
            text.startswith(("about ", "tell me about "))
            or any(term in text for term in profile_terms)
        )
        if (metric is None and profile_question
                and not re.search(r"\b(compare|versus|vs|highest|lowest)\b", text)):
            if len(companies) >= 3 or (not companies and re.search(r"\b(all|three|3)\b", text)):
                return self.all_company_profiles()
            if companies:
                return self.company_profile(companies[0])
            if self.last_company:
                return self.company_profile(self.last_company)

        # Highest / lowest question
        if re.search(r"\b(highest|largest|most|maximum|top|lowest|least|smallest|minimum)\b", text):
            return self._answer_extreme(text, metric, years)

        # Comparison question
        if (re.search(r"\b(compare|comparison|versus|vs|difference|changed|change|growth|grew)\b", text)
                or len(companies) >= 2 or len(years) >= 2):
            comparison = self._answer_comparison(companies, metric, years)
            if comparison:
                return comparison

        # Explicit single lookup
        if companies and metric and years:
            return self._answer_single(companies[0], metric, years[0])

        # Company and metric given, but no year: default to the latest year
        if companies and metric:
            latest = max(self.available_years(companies[0]))
            return self._answer_single(companies[0], metric, latest)

        # Follow-up handling ("what about 2024", "and Tesla", "what about net income")
        follow_up = self._answer_follow_up(text, companies, metric, years)
        if follow_up:
            return follow_up

        # Partial lookup using memory or sensible defaults
        return self._answer_partial(companies, metric, years)

    def company_profile(self, company: str) -> str:
        """Return a plain-language company profile plus the latest metrics."""
        profile = COMPANY_PROFILES[company]
        latest = max(self.available_years(company))
        record = self.records[(company, latest)]
        self._remember(company, None, latest)
        return (
            f"**{company} - Company Profile**\n"
            f"- Founded: {profile['founded']}\n"
            f"- Founders: {profile['founders']}\n"
            f"- Headquarters: {profile['hq']}\n"
            f"- CEO: {profile['ceo']}\n"
            f"- Industry: {profile['industry']}\n"
            f"- Key products and services: {profile['products']}\n"
            f"- Stock ticker: {profile['ticker']}\n"
            f"- Fiscal year: {profile['fiscal_year']}\n"
            f"- What it does: {profile['summary']}\n\n"
            f"**Latest reported financials (FY{latest}, USD millions)**\n"
            f"- Revenue: {self.money(record['Revenue'])}\n"
            f"- Net income: {self.money(record['NetIncome'])}\n"
            f"- Total assets: {self.money(record['TotalAssets'])}\n"
            f"- Total liabilities: {self.money(record['TotalLiabilities'])}\n"
            f"- Operating cash flow: {self.money(record['OperatingCashFlow'])}\n"
            f"{self.source_line(company, latest)}"
        )

    def all_company_profiles(self) -> str:
        """Return a short profile of all three supported companies."""
        lines = ["**The three companies covered by this chatbot**\n"]
        for company in ["Microsoft", "Tesla", "Apple"]:
            p = COMPANY_PROFILES[company]
            latest = max(self.available_years(company))
            revenue = self.records[(company, latest)]["Revenue"]
            lines.append(
                f"**{company}** - founded {p['founded']} by {p['founders']}. "
                f"Headquartered in {p['hq']}. CEO: {p['ceo']}. "
                f"FY{latest} revenue: {self.money(revenue)}.\n"
            )
        lines.append("Ask 'Tell me about Microsoft', 'Tell me about Tesla', or "
                     "'Tell me about Apple' for the full profile.")
        return "\n".join(lines)

    def _remember(self, company: Optional[str], metric: Optional[str],
                  year: Optional[int]) -> None:
        if company:
            self.last_company = company
        if metric:
            self.last_metric = metric
        if year:
            self.last_year = year

    def _answer_single(self, company: str, metric: str, year: int) -> str:
        self._remember(company, metric, year)
        return self.lookup(company, metric, year)

    def _answer_extreme(self, text: str, metric: Optional[str],
                        years: List[int]) -> str:
        if metric is None:
            metric = self.last_metric
        if metric is None:
            return ("Please include a metric, for example: "
                    "'Which company had the highest net income in 2025?'")

        year = years[0] if years else 2025
        rows = self.df[self.df.FiscalYear == year]
        if rows.empty:
            return f"I do not have data for fiscal year {year}."

        if re.search(r"\b(lowest|least|smallest|minimum)\b", text):
            row = rows.loc[rows[metric].idxmin()]
            direction = "lowest"
        else:
            row = rows.loc[rows[metric].idxmax()]
            direction = "highest"

        self._remember(str(row.Company), metric, year)
        label = METRIC_LABELS[metric]
        return (
            f"{row.Company} had the {direction} {label} in fiscal year {year}, "
            f"at {self.money(row[metric])}.\n"
            f"{self.source_line(str(row.Company), year)}"
        )

    def _answer_comparison(self, companies: List[str], metric: Optional[str],
                           years: List[int]) -> Optional[str]:
        metric = metric or self.last_metric
        company = companies[0] if companies else self.last_company

        # Compare companies in one year
        if len(companies) >= 2 and len(years) <= 1:
            year = years[0] if years else (self.last_year or 2025)
            if metric is None:
                return ("Please include the metric you want to compare, for example: "
                        "'Compare Microsoft and Apple revenue in 2025.'")
            missing = [company for company in companies if (company, year) not in self.records]
            if missing:
                return f"I do not have data for {', '.join(missing)} in fiscal year {year}."
            values = [
                (company, float(self.records[(company, year)][metric]))
                for company in companies
            ]
            label = METRIC_LABELS[metric]
            leader, leader_value = max(values, key=lambda item: item[1])
            self._remember(leader, metric, year)
            if len(values) > 2:
                lines = [f"{label.title()} comparison for FY{year} (USD millions):"]
                lines.extend(f"- {name}: {self.money(value)}" for name, value in values)
                lines.append(
                    f"{leader} had the highest {label} at {self.money(leader_value)}."
                )
                lines.append(f"Sources: {', '.join(companies)} FY{year} Form 10-K filings.")
                return "\n".join(lines)

            (a, va), (b, vb) = values
            high, low = max(va, vb), min(va, vb)
            gap = high - low
            pct = (gap / abs(low) * 100) if low else None
            gap_text = f" a difference of {self.money(gap)}"
            if pct is not None:
                gap_text += f" ({pct:.2f}% higher)"
            return (
                f"In fiscal year {year}, {a}'s {label} was {self.money(va)}, "
                f"while {b}'s was {self.money(vb)}.\n"
                f"{leader} was higher by{gap_text}.\n"
                f"Sources: {a} and {b} FY{year} Form 10-K filings."
            )

        # One company across two years
        if company and len(years) >= 2:
            if metric is None:
                return ("Please include the metric you want to compare, for example: "
                        "'Compare Microsoft's revenue in 2023 and 2025.'")
            y1, y2 = years[0], years[1]
            if (company, y1) not in self.records or (company, y2) not in self.records:
                return f"I do not have both years for {company}."
            v1 = float(self.records[(company, y1)][metric])
            v2 = float(self.records[(company, y2)][metric])
            change = v2 - v1
            pct = (change / abs(v1) * 100) if v1 else None
            direction = "increased" if change > 0 else ("decreased" if change < 0 else "stayed flat")
            pct_text = f" ({pct:+.2f}%)" if pct is not None else ""
            label = METRIC_LABELS[metric]
            self._remember(company, metric, y2)
            return (
                f"{company}'s {label} {direction} from {self.money(v1)} in FY{y1} "
                f"to {self.money(v2)} in FY{y2}, a change of {self.money(abs(change))}{pct_text}.\n"
                f"Sources: {company} FY{y1} and FY{y2} Form 10-K filings."
            )

        # One company, no explicit years: compare first and last available year
        if company and metric and not years:
            available = self.available_years(company)
            if len(available) >= 2:
                y1, y2 = available[0], available[-1]
                v1 = float(self.records[(company, y1)][metric])
                v2 = float(self.records[(company, y2)][metric])
                change = v2 - v1
                pct = (change / abs(v1) * 100) if v1 else None
                direction = "increased" if change > 0 else ("decreased" if change < 0 else "stayed flat")
                pct_text = f" ({pct:+.2f}%)" if pct is not None else ""
                self._remember(company, metric, y2)
                return (
                    f"Over FY{y1}-FY{y2}, {company}'s {METRIC_LABELS[metric]} {direction} "
                    f"from {self.money(v1)} to {self.money(v2)}, a change of "
                    f"{self.money(abs(change))}{pct_text}."
                )

        # Two companies across two years
        if len(companies) >= 2 and len(years) >= 2:
            if metric is None:
                return "Please include the metric you want to compare."
            a, b = companies[0], companies[1]
            lines = [f"{METRIC_LABELS[metric].title()} comparison (USD millions):"]
            for y in years[:2]:
                va = self.records.get((a, y), {}).get(metric)
                vb = self.records.get((b, y), {}).get(metric)
                lines.append(f"  FY{y}: {a} {self.money(va) if va is not None else 'N/A'} | "
                             f"{b} {self.money(vb) if vb is not None else 'N/A'}")
            self._remember(a, metric, years[-1])
            return "\n".join(lines)

        return None

    def _answer_follow_up(self, text: str, companies: List[str],
                          metric: Optional[str], years: List[int]) -> Optional[str]:
        about_year = re.search(r"\b(?:what about|how about|and|in)\s+(20(?:23|24|25))\b", text)
        about_company = re.search(
            r"\b(?:what about|how about|and|same for)\s+(microsoft|msft|tesla|tsla|apple|aapl)\b",
            text)
        about_metric = self.extract_metric(text)

        if about_year or (about_company and self.last_metric):
            company = companies[0] if companies else self.last_company
            metric2 = metric or self.last_metric
            year = years[0] if years else (self.last_year or 2025)
            if company and metric2:
                return self._answer_single(company, metric2, year)

        if about_metric and self.last_company and not companies:
            year = years[0] if years else (self.last_year or 2025)
            return self._answer_single(self.last_company, about_metric, year)

        return None

    def _answer_partial(self, companies: List[str], metric: Optional[str],
                        years: List[int]) -> str:
        company = companies[0] if companies else self.last_company
        metric2 = metric or self.last_metric
        year = years[0] if years else (self.last_year or 2025)

        if company is None:
            return ("I could not identify a company. Please mention Microsoft, Tesla, "
                    "or Apple. Type 'examples' to see sample questions.")
        if metric2 is None:
            return (f"I found {company}, but I need a metric. Please choose {METRIC_HELP}. "
                    "For example: 'What was Microsoft's revenue in 2025?'")

        return self._answer_single(company, metric2, year)

    def reset(self) -> None:
        self.last_company = None
        self.last_metric = None
        self.last_year = None


# ---------------------------------------------------------------------------
# Command-line interface
# ---------------------------------------------------------------------------

def main() -> None:
    print("=" * 68)
    print(" GFC FINANCIAL CHATBOT - Rule-Based Prototype")
    print(" Microsoft | Tesla | Apple  |  Fiscal Years 2023-2025")
    print("=" * 68)
    print("Type a question, or type 'help' for instructions. Type 'quit' to exit.\n")

    try:
        bot = FinancialChatbot()
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}")
        return

    while True:
        try:
            query = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nChatbot: Goodbye!")
            break

        if not query:
            continue
        if query.lower() in {"quit", "exit", "bye"}:
            print("Chatbot: Goodbye! Thank you for using the GFC Financial Chatbot.")
            break
        if query.lower() == "reset":
            bot.reset()
            print("Chatbot: Conversation memory cleared.\n")
            continue

        response = bot.process(query)
        print(f"\nChatbot: {response}\n")


if __name__ == "__main__":
    main()
