import unittest
import pandas as pd
from src.data.loader import DataLoader

class TestDataLoading(unittest.TestCase):
    def setUp(self):
        self.loader = DataLoader()
        
    def test_history_loading(self):
        df = self.loader.load_history("20230101", "20230110")
        self.assertFalse(df.empty)
        self.assertIn('close', df.columns)
        
    def test_realtime_loading(self):
        df = self.loader.load_realtime()
        self.assertFalse(df.empty)
        self.assertIn('symbol', df.columns)

if __name__ == '__main__':
    unittest.main()