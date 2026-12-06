import os
import re
import pickle
import pandas as pd
import numpy as np
import nltk
from nltk.corpus import stopwords
from sklearn.preprocessing import LabelEncoder
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

# Ensure NLTK stopwords
try:
    stop_words = set(stopwords.words("english"))
except LookupError:
    nltk.download("stopwords", quiet=True)
    stop_words = set(stopwords.words("english"))

def clean_text(text: str) -> str:
    url_pattern = re.compile(r"https?://\S+|www\.\S+")
    email_pattern = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
    clean = url_pattern.sub("", str(text))
    clean = email_pattern.sub("", clean)
    clean = re.sub(r"[^\w\s]", "", clean)
    words = clean.split()
    return " ".join(word for word in words if word.lower() not in stop_words)

def main():
    ml_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(ml_dir, "Resume.csv")
    
    print(f"[INFO] Loading dataset from: {csv_path}")
    df = pd.read_csv(csv_path)
    print(f"[INFO] Dataset shape: {df.shape}")
    print("[INFO] Category distribution:\n", df["Category"].value_counts())
    
    # Text preprocessing
    print("[INFO] Cleaning resume texts...")
    df["Cleaned_Resume"] = df["Resume"].apply(clean_text)
    
    # Label encoding
    le = LabelEncoder()
    df["Category_Id"] = le.fit_transform(df["Category"])
    
    category_map = {int(idx): str(cat) for idx, cat in enumerate(le.classes_)}
    print("\n[INFO] Generated Category Mapping (14 roles):")
    for idx, cat in category_map.items():
        print(f"    {idx}: \"{cat}\",")
        
    # Feature extraction via TF-IDF
    print("\n[INFO] Fitting TF-IDF Vectorizer...")
    tfidf = TfidfVectorizer(max_features=2500, ngram_range=(1, 2))
    X_tfidf = tfidf.fit_transform(df["Cleaned_Resume"])
    y = df["Category_Id"].values
    
    print(f"[INFO] TF-IDF Matrix shape: {X_tfidf.shape}")
    
    # Train / Test Split
    X_train, X_test, y_train, y_test = train_test_split(
        X_tfidf, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Train Logistic Regression model
    print("[INFO] Training Logistic Regression model...")
    model = LogisticRegression(max_iter=1000, C=2.0, random_state=42)
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"\n[EVALUATION] Test Set Accuracy: {acc * 100:.2f}%\n")
    print(classification_report(y_test, y_pred, target_names=le.classes_))
    
    # Full fit for production artifacts
    print("[INFO] Training production model on full dataset...")
    full_model = LogisticRegression(max_iter=1000, C=2.0, random_state=42)
    full_model.fit(X_tfidf, y)
    full_acc = accuracy_score(y, full_model.predict(X_tfidf))
    print(f"[EVALUATION] Full Dataset Fit Accuracy: {full_acc * 100:.2f}%")
    
    # Serialize model and vectorizer
    model_path = os.path.join(ml_dir, "model.pkl")
    tfidf_path = os.path.join(ml_dir, "tfidf.pkl")
    
    with open(model_path, "wb") as f:
        pickle.dump(full_model, f)
    with open(tfidf_path, "wb") as f:
        pickle.dump(tfidf, f)
        
    print(f"[SUCCESS] Saved model to {model_path}")
    print(f"[SUCCESS] Saved TF-IDF to {tfidf_path}")

if __name__ == "__main__":
    main()
