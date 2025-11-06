import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import joblib
import numpy as np

np.random.seed(42)

N=500
data={
    "followers_count": np.random.randint(0,10000,N),
    "following_count": np.random.randint(0,500,N),
    "has_profile_pic": np.random.randint(0,2,N),
    "posts_count": np.random.randint(0,500,N), 
    "is_varified": np.random.randint(0,2,N),
    "label": np.random.randint(0,2,N),
    
}

df=pd.DataFrame(data)


x=df.drop("label",axis=1)
y=df["label"]

x_train,x_test,y_train,y_test=train_test_split(x,y,test_size=0.2,random_state=42)


clf=RandomForestClassifier(n_estimators=100,random_state=42)

clf.fit(x_train,y_train)

acc=clf.score(x_test,y_test)
print(f"toy model accuracy :{acc*100 : 2f}%")

joblib.dump(clf,"model/model.joblib")
print("model saved as model/model.joblib")