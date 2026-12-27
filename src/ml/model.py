import joblib
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import accuracy_score
from tqdm import tqdm
from config.settings import Config

from abc import ABC, abstractmethod

class BaseModel(ABC):
    @abstractmethod
    def train(self, X, y):
        pass
        
    @abstractmethod
    def predict(self, X):
        pass
        
    @abstractmethod
    def evaluate(self, X, y):
        pass

class StockModel(BaseModel):
    def __init__(self):
        self.model = GradientBoostingClassifier(**Config.MODEL_PARAMS)
        self.features = [
            'pct_chg', 'volume_ratio', 'turnover',
            'pressure_break', 'MACD_12_26_9', 'MACDs_12_26_9'
        ]

    def train(self, X, y):
        if len(X) == 0 or len(y) == 0:
            raise ValueError("训练数据为空，请检查数据处理流程。")
        
        best_score = 0
        tscv = TimeSeriesSplit(n_splits=5)
        
        for train_idx, test_idx in tqdm(tscv.split(X), total=tscv.get_n_splits(), desc="训练进度"):
            X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
            y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]
            
            self.model.fit(X_train, y_train)
            score = self.model.score(X_test, y_test)
            
            if score > best_score:
                best_score = score
                joblib.dump(self.model, 'best_model.pkl')
                
        print(f"最佳验证准确率: {best_score:.2%}")
        return self

    def predict(self, X):
        model = joblib.load('best_model.pkl')
        return model.predict_proba(X)[:, 1]

    def evaluate(self, X, y):
        y_pred = self.model.predict(X)
        return accuracy_score(y, y_pred)
