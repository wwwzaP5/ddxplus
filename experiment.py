"""使用标准库从官方两个 split 重建模型、测试指标和可审计的示例。"""
import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLASSES = {"URTI": "上呼吸道感染", "Bronchitis": "支气管炎", "Pneumonia": "肺炎",
           "Influenza": "流感", "Allergic sinusitis": "过敏性鼻窦炎"}
FEATURES = dict(zip(
    "E_181 E_97 E_201 E_77 E_66 E_94 E_50 E_144 E_161 E_88 E_219 E_214 E_79 E_123 E_222 E_41".split(),
    "鼻塞或清涕 咽痛 咳嗽 有色或增多的痰 明显呼吸困难 寒战 多汗 弥漫性肌痛 食欲下降 明显乏力 夜间加重 呼气喘鸣 吸烟 COPD史 日常二手烟暴露 近期类似症状接触史".split()))
INDEX = {code: bit for bit, code in enumerate(FEATURES)}
N = len(FEATURES)

def read_split(path):
    # 只提取目标类别的独立布尔项。多值代码如 E_55_@_V_62 不等于 E_55。
    counts = [Counter() for _ in CLASSES]
    indices = {name: i for i, name in enumerate(CLASSES)}
    total = 0
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            total += 1
            label = indices.get(row["PATHOLOGY"])
            if label is None:
                continue
            tokens = {v.strip().strip("'").strip('"') for v in row["EVIDENCES"].strip("[]").split(",")}
            mask = sum(1 << INDEX[k] for k in tokens if k in INDEX)
            counts[label][mask] += 1
    return counts, total

def train(counts):
    sizes = [sum(group.values()) for group in counts]
    total = sum(sizes)
    prob = []
    for group, size in zip(counts, sizes):
        positives = [sum(count for mask, count in group.items() if mask & (1 << j)) for j in range(N)]
        prob.append([(k + 1) / (size + 2) for k in positives])
    return {"classes": list(CLASSES.values()), "features": list(FEATURES.values()),
            "codes": list(FEATURES), "prior": [size / total for size in sizes], "p": prob}

def posterior(model, evidence):
    scores = []
    for prior, probs in zip(model["prior"], model["p"]):
        score = math.log(prior)
        for j, answer in evidence.items():
            score += math.log(probs[j]) if answer else math.log1p(-probs[j])
        scores.append(score)
    weights = [math.exp(v - max(scores)) for v in scores]
    return [v / sum(weights) for v in weights]

def evaluate(model, test, strategy):
    matrix = [[0] * len(CLASSES) for _ in CLASSES]
    cache = {}
    for y, group in enumerate(test):
        for mask, count in group.items():
            if mask not in cache:
                evidence = {j: bool(mask & (1 << j)) for j in range(N)}
                if strategy == "positive":
                    evidence = {j: True for j, value in evidence.items() if value}
                if strategy == "prior":
                    evidence = {}
                probs = posterior(model, evidence)
                cache[mask] = max(range(len(probs)), key=probs.__getitem__)
            matrix[y][cache[mask]] += count
    hits = sum(row[i] for i, row in enumerate(matrix))
    return {"accuracy": hits / sum(map(sum, matrix)), "matrix": matrix,
            "macro_recall": sum(row[i] / sum(row) for i, row in enumerate(matrix)) / len(matrix)}

def main(folder):
    dictionary = json.loads((folder / "release_evidences.json").read_text())
    assert all(dictionary[k]["data_type"] == "B" for k in FEATURES)
    train_rows, n_train = read_split(folder / "train.csv")
    model = train(train_rows)
    test_rows, n_test = read_split(folder / "test.csv")
    from cases import casebook
    selected = casebook(model, test_rows)
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results/cases.json").write_text(json.dumps(selected, ensure_ascii=False, indent=2))
    nodes = [{"id":"D", "domain":model["classes"], "parents":[], "p":model["prior"]}]
    for j, code in enumerate(FEATURES):
        nodes.append({"id":code, "name":FEATURES[code], "parents":["D"], "domain":[0,1],
                      "cpt":{name:[1-model["p"][i][j],model["p"][i][j]] for i,name in enumerate(model["classes"])}})
    (ROOT / "results/network.json").write_text(json.dumps(nodes, ensure_ascii=False, indent=2))
    metrics = {key: evaluate(model, test_rows, key) for key in ("prior", "positive", "full")}
    metrics.update(raw=[n_train, n_test], train=[sum(v.values()) for v in train_rows],
                   test=[sum(v.values()) for v in test_rows])
    assert all(abs(a-b)<1e-12 for a,b in zip(posterior(model, {}), model["prior"]))
    (ROOT / "model.js").write_text("const MODEL = " + json.dumps(model, ensure_ascii=False, indent=2) + ";\nconst CASES = " + json.dumps(selected, ensure_ascii=False, indent=2) + ";\n")
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results/metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2))
    print("训练 / 测试", sum(metrics["train"]), sum(metrics["test"]))
    for key in ("prior","positive","full"):
        print(key, metrics[key]["accuracy"], metrics[key]["macro_recall"])

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path, help="包含两个 CSV 和证据字典的 ddxplus-raw 文件夹")
    main(parser.parse_args().folder)
