# scripts/train_regressor.py
import os
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
import joblib

os.makedirs('models', exist_ok=True)
df = pd.read_csv('data/sample_dataset.csv')
df['asking_price'] = df['asking_price'].fillna(df['asking_price'].median())
X = pd.get_dummies(df[['category','condition']].astype(str))
X['age_months'] = df['age_months'].fillna(0).astype(int)
y = df['asking_price'].astype(float)
if len(df) < 3:
    print('Not enough data to train; need >=3 rows.')
else:
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    print('MAE:', mean_absolute_error(y_test, pred))
    joblib.dump(model, 'models/price_rf.joblib')
    print('Saved model to models/price_rf.joblib')
