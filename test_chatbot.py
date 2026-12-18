"""Unit tests for the GFC Financial Chatbot."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from chatbot import FinancialChatbot


class TestDataLayer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bot = FinancialChatbot()

    def test_dataset_has_nine_records(self):
        self.assertEqual(len(self.bot.df), 9)

    def test_company_year_pairs_are_unique(self):
        self.assertEqual(self.bot.df.duplicated(subset=["Company", "FiscalYear"]).sum(), 0)

    def test_no_missing_core_values(self):
        cols = ["Revenue", "NetIncome", "TotalAssets", "TotalLiabilities", "OperatingCashFlow"]
        self.assertEqual(int(self.bot.df[cols].isnull().sum().sum()), 0)

    def test_values_are_numeric(self):
        for col in ["Revenue", "NetIncome", "TotalAssets", "TotalLiabilities", "OperatingCashFlow"]:
            self.assertTrue(str(self.bot.df[col].dtype).startswith(("int", "float")))


class TestSingleLookups(unittest.TestCase):
    def setUp(self):
        self.bot = FinancialChatbot()

    def test_microsoft_revenue_2025(self):
        response = self.bot.process("What was Microsoft's revenue in 2025?")
        self.assertIn("281,724", response)

    def test_apple_net_income_2024(self):
        response = self.bot.process("What was Apple's net income in 2024?")
        self.assertIn("93,736", response)

    def test_tesla_assets_2025(self):
        response = self.bot.process("What were Tesla's total assets in 2025?")
        self.assertIn("137,806", response)

    def test_apple_operating_cash_flow_2025(self):
        response = self.bot.process("What was Apple's operating cash flow in 2025?")
        self.assertIn("111,482", response)

    def test_missing_year_defaults_to_latest(self):
        response = self.bot.process("What was Microsoft's revenue?")
        self.assertIn("281,724", response)


class TestComparisons(unittest.TestCase):
    def setUp(self):
        self.bot = FinancialChatbot()

    def test_same_company_two_years(self):
        response = self.bot.process("Compare Microsoft's revenue in 2023 and 2025.")
        self.assertIn("211,915", response)
        self.assertIn("281,724", response)

    def test_two_companies_one_year(self):
        response = self.bot.process("Compare Microsoft and Apple revenue in 2025.")
        self.assertIn("281,724", response)
        self.assertIn("416,161", response)

    def test_highest_net_income_latest_year(self):
        response = self.bot.process("Which company had the highest net income?")
        self.assertIn("Apple", response)
        self.assertIn("112,010", response)

    def test_lowest_operating_cash_flow_2024(self):
        response = self.bot.process("Which company had the lowest operating cash flow in 2024?")
        self.assertIn("Tesla", response)
        self.assertIn("14,923", response)


class TestConversationState(unittest.TestCase):
    def setUp(self):
        self.bot = FinancialChatbot()

    def test_follow_up_year_keeps_company_and_metric(self):
        self.bot.process("What was Apple's net income in 2025?")
        response = self.bot.process("What about 2024?")
        self.assertIn("Apple", response)
        self.assertIn("93,736", response)

    def test_reset_clears_state(self):
        self.bot.process("What was Tesla's revenue in 2025?")
        self.bot.reset()
        self.assertIsNone(self.bot.last_company)
        self.assertIsNone(self.bot.last_metric)
        self.assertIsNone(self.bot.last_year)


class TestCompanyProfiles(unittest.TestCase):
    def setUp(self):
        self.bot = FinancialChatbot()

    def test_greeting_hii(self):
        response = self.bot.process("hii")
        self.assertIn("GFC Financial Chatbot", response)

    def test_repeated_greeting_with_there(self):
        response = self.bot.process("Hiiii there!")
        self.assertIn("Hello!", response)

    def test_greeting_with_question(self):
        response = self.bot.process("hii what was Apple's revenue in 2025?")
        self.assertIn("416,161", response)

    def test_how_are_you_small_talk(self):
        response = self.bot.process("How are you?")
        self.assertIn("doing well", response)

    def test_thanks_small_talk(self):
        response = self.bot.process("Thanks!")
        self.assertIn("You're welcome", response)

    def test_goodbye_small_talk(self):
        response = self.bot.process("Goodbye")
        self.assertIn("Goodbye", response)

    def test_apple_profile(self):
        response = self.bot.process("Tell me about Apple")
        self.assertIn("April 1, 1976", response)
        self.assertIn("Steve Jobs", response)
        self.assertIn("Cupertino", response)

    def test_tesla_founders(self):
        response = self.bot.process("Who founded Tesla?")
        self.assertIn("Martin Eberhard", response)
        self.assertIn("Marc Tarpenning", response)

    def test_tesla_products_question(self):
        response = self.bot.process("What products does Tesla make?")
        self.assertIn("Model Y", response)

    def test_profile_follow_up_uses_last_company(self):
        self.bot.process("Tell me about Apple")
        response = self.bot.process("Who is the CEO?")
        self.assertIn("John Ternus", response)

    def test_all_three_profiles(self):
        response = self.bot.process("Tell me about all three companies")
        self.assertIn("Microsoft", response)
        self.assertIn("Tesla", response)
        self.assertIn("Apple", response)

    def test_three_company_revenue_comparison(self):
        response = self.bot.process("Compare all three companies' revenue in 2025.")
        self.assertIn("281,724", response)
        self.assertIn("94,827", response)
        self.assertIn("416,161", response)
        self.assertIn("Apple had the highest", response)

    def test_common_company_list_question(self):
        response = self.bot.process("What are the companies?")
        self.assertIn("Microsoft", response)
        self.assertIn("Tesla", response)
        self.assertIn("Apple", response)


class TestErrorHandling(unittest.TestCase):
    def setUp(self):
        self.bot = FinancialChatbot()

    def test_unknown_company(self):
        response = self.bot.process("What was Amazon's revenue in 2025?")
        self.assertIn("could not identify a company", response)

    def test_ratio_not_supported(self):
        response = self.bot.process("What was Microsoft's profit margin?")
        self.assertIn("not in this rule-based chatbot", response)

    def test_empty_query(self):
        response = self.bot.process("")
        self.assertIn("Please type", response)


if __name__ == "__main__":
    unittest.main(verbosity=2)
