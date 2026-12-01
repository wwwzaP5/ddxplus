"""从测试集的特征模式中挑选解释用实例，保持汇总测试的口径与样本数不变。"""
from experiment import CLASSES, FEATURES, posterior
import math
from itertools import product

def casebook(model, tests):
    examples = []
    for label, group in enumerate(tests):
        for mask, count in group.items():
            observed = [i for i in range(len(FEATURES)) if mask & (1 << i)]
            if not observed:
                continue
            p = posterior(model, dict.fromkeys(observed, True))
            ranking = sorted(range(len(p)), key=p.__getitem__, reverse=True)
            examples.append(dict(label=label, mask=mask, observed=observed, count=count,
                                 post=p, pred=ranking[0], gap=p[ranking[0]]-p[ranking[1]]))
    chosen = []
    def pick(tag, pool, n, sort_key):
        for ex in sorted(pool, key=sort_key):
            if any(row["mask"] == ex["mask"] or (tag == "典型" and row["tag"] == tag and row["label"] == ex["label"]) for row in chosen):
                continue
            chosen.append(dict(ex,tag=tag))
            n-=1
            if n==0:
                break
    pick("稀疏", (e for e in examples if len(e["observed"])<=2), 2,
         lambda e:(-e["count"],e["mask"]))
    pick("接近", (e for e in examples if e["count"]>=3), 3, lambda e:(e["gap"],-e["count"]))
    pick("典型", (e for e in examples if e["pred"]==e["label"] and e["count"]>=5), 3,
         lambda e:(-e["post"][e["pred"]],-e["count"]))
    for ex in chosen:
        obs=ex["observed"]
        ex["raw"]=[p*math.prod(model["p"][i][j] for j in obs) for i,p in enumerate(model["prior"])]
        ex["z"]=sum(ex["raw"])
        assert all(abs(raw/ex["z"]-post)<1e-10 for raw,post in zip(ex["raw"],ex["post"]))
    # 独立检查稀疏与混淆各一例：逐个枚举未给出的叶节点组合。
    for ex in (chosen[0], chosen[3]):
        unknown = [j for j in range(len(FEATURES)) if j not in ex["observed"]]
        for i, row in enumerate(model["p"]):
            mass = math.fsum(
                math.prod(row[j] if flag else 1 - row[j] for j, flag in zip(unknown, flags))
                for flags in product((False, True), repeat=len(unknown))
            )
            assert math.isclose(mass, 1.0, rel_tol=0, abs_tol=1e-12)
            joint = ex["raw"][i] * mass
            assert math.isclose(joint / ex["z"], ex["post"][i], rel_tol=0, abs_tol=1e-12)
    return chosen
