# 贝叶斯证据实验室

下载仓库并解压，再双击 `index.html`。网页会读取同目录的 `model.js`，其中已包含模型参数和八个演示病例。打开网页无需下载原始数据、安装依赖或运行训练脚本。

选择“咳嗽、咳痰”再加入咽痛，可以观察五类合成病例的后验排序如何变化。也可载入八个演示病例之一，比较测试集标签与模型第一名。每项证据可设为未知、有或无，网络图和对数得分会随之更新。

## 仓库文件

| 文件 | 用途 |
| --- | --- |
| `index.html`、`style.css` | 网页入口和界面样式 |
| `app.js` | 浏览器端的后验计算、证据切换和结果展示 |
| `model.js` | 已训练的五类模型参数和演示病例 |
| `experiment.py` | 从原始数据重新训练模型并评估 |
| `cases.py` | 挑选测试病例，并用直接枚举核对两例后验 |
| `README.md` | 运行与复现说明 |

## 复现实验

```sh
python3 experiment.py /path/to/ddxplus-raw
```

将 `/path/to/ddxplus-raw` 换成你的课程数据目录。该目录需要包含 `train.csv`、`test.csv` 和 `release_evidences.json`。脚本保留原训练集和测试集的划分，从中筛选五种类别和 16 项布尔证据。训练时将未列出的布尔证据编码为 0，评估时分别比较未列出项按未知和按 0 处理的结果。

脚本会重新生成 `model.js`，并在本地创建 `results/` 目录，写入以下三个文件：

- `network.json` 保存 17 个节点的取值域、父节点和条件概率表。
- `metrics.json` 保存准确率、宏平均召回率和混淆矩阵。矩阵的行是测试标签，列是预测类别，类别顺序见 `model.js`。
- `cases.json` 保存八个测试病例的证据、标签和后验。

课程参考 [AIIntroduceCourse 第四章](https://github.com/Interstellar6/AIIntroduceCourse/tree/e0c3914378c9dfc0ecfc266fcd07d02798e33eed/ch4-kr)。数据来源 [DDXPlus 原项目](https://github.com/mila-iqia/ddxplus)。原始 CSV 放在课程提供的数据目录。
