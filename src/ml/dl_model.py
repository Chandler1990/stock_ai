import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
from config.settings import Config
from abc import ABC, abstractmethod

class LSTMStockModel(nn.Module):
    def __init__(self, input_size=6, hidden_size=64, num_layers=2):
        super().__init__()
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_size, 1)
        
    def forward(self, x):
        out, _ = self.lstm(x)
        out = self.fc(out[:, -1, :])
        return torch.sigmoid(out)

class DeepStockModel(BaseModel):
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = LSTMStockModel(
            input_size=len(Config.FEATURES),
            hidden_size=Config.DL_HIDDEN_SIZE,
            num_layers=Config.DL_NUM_LAYERS
        ).to(self.device)
        self.optimizer = torch.optim.Adam(self.model.parameters(), lr=Config.DL_LEARNING_RATE)
        self.criterion = nn.BCELoss()
        
    def train(self, X, y):
        self.model.train()
        dataset = TensorDataset(
            torch.FloatTensor(X.values).unsqueeze(1),
            torch.FloatTensor(y.values)
        )
        loader = DataLoader(dataset, batch_size=Config.DL_BATCH_SIZE, shuffle=True)
        
        for epoch in range(Config.DL_EPOCHS):
            for inputs, targets in loader:
                inputs = inputs.to(self.device)
                targets = targets.to(self.device)
                
                self.optimizer.zero_grad()
                outputs = self.model(inputs)
                loss = self.criterion(outputs.squeeze(), targets)
                loss.backward()
                self.optimizer.step()
                
        return self

    def predict(self, X):
        self.model.eval()
        with torch.no_grad():
            inputs = torch.FloatTensor(X.values).unsqueeze(1).to(self.device)
            outputs = self.model(inputs)
            return outputs.squeeze().cpu().numpy()

    def evaluate(self, X, y):
        predictions = self.predict(X)
        return accuracy_score(y, predictions.round())
