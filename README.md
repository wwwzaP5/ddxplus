# 贝叶斯证据实验室

双击 `index.html` 即可离线打开。选择“咳嗽、咳痰”，再加入咽痛，观察后验排序如何变化。也可选择八个测试病例之一，查看原始类别标签和模型第一名。每个输入项可以设为未知、有或无。网络图会更新证据状态，右侧可展开五类对数得分。

程序针对 DDXPlus 合成病例中的五个类别，用于学习朴素贝叶斯网络。模型结果只描述这五个候选类别。

## 复现实验

```sh
python3 experiment.py /path/to/ddxplus-raw
```

准备含 `train.csv`、`test.csv`、`release_evidences.json` 的课程原始数据目录。训练脚本会筛选五种类别并保留各原始文件的划分。只读取 PATHOLOGY 与 EVIDENCES，检查 16 个证据代码的类型为布尔值。训练时将证据表里未列出的布尔代码编码为 0。交互输入中的未知独立处理，消去对应叶节点。测试报告单独比较“未列出视为未知”与“未列出编码为 0”。

- `experiment.py` 负责训练、后验计算和汇总指标。
- `cases.py` 挑选测试病例并逐项求和核验两例的精确推理。
- `results/network.json` 定义 17 个节点的域、父节点和概率表，二元条件概率依 0、1 排列。
- `results/metrics.json` 记录准确率、宏平均召回率和混淆矩阵。矩阵的行是真实类别，列是预测类别，顺序见 `model.js`。
- `results/cases.json` 记录八例证据及后验。标签来自测试集，同一特征组合可能出现在不同标签下。
- `model.js` 由脚本生成，浏览器直接读取，打开网页无需安装依赖。
- `app.js` 在浏览器内计算后验和前两名的先验、证据对数优势。

课程参考 [AIIntroduceCourse 第四章](https://github.com/Interstellar6/AIIntroduceCourse/tree/e0c3914378c9dfc0ecfc266fcd07d02798e33eed/ch4-kr)。数据来源 [DDXPlus 原项目](https://github.com/mila-iqia/ddxplus)。原始 CSV 放在课程提供的数据目录。
