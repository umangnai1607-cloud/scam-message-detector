import pandas as pd
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

url = "https://raw.githubusercontent.com/justmarkham/pycon-2016-tutorial/master/data/sms.tsv"
eng = pd.read_csv(url, sep="\t", header=None, names=["label", "text"])
ind = pd.read_csv("indian_data.csv", encoding="utf-8")

eng["label"] = eng["label"].replace({"spam": "scam"})
ind["label"] = ind["label"].replace({"spam": "scam"})

train = pd.concat([eng] + [ind] * 5, ignore_index=True)

vec = TfidfVectorizer(lowercase=True, analyzer="char_wb", ngram_range=(2, 5), min_df=2)
model = LogisticRegression(max_iter=1000, class_weight="balanced")
model.fit(vec.fit_transform(train["text"]), train["label"])

joblib.dump((model, vec), "model.joblib")
print("Model save ho gaya: model.joblib")