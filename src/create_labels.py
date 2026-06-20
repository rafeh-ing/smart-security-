import json

data = json.load(
    open("processed/ml/training_candidates.json")
)


for x in data:
    x["label"] = None


json.dump(
    data,
    open("processed/ml/labeled.json","w"),
    indent=2
)

print("Created:",len(data))

