# 向量检索实验：在另一台机器上跑 BGE-M3 对照

目标：用正式评估（60 条 case）判定向量检索是否值得接入。
判定标准（2026-11-28 定）：修好 #9284、给出拒答信号、不破坏已通过的 57 条，
三条同时满足才算赢。实验分两步：先编码（`embed_bge_m3.py`），再评判
（`eval_vector.py`）。两个脚本都在 `scripts/` 下，README 脚本表有简介。

## 前置条件（另一台机器）

- Git、Python 3.12、pip；能访问 github.com 与 huggingface.co。
- 空闲内存约 4 GB（编码峰值约 2.5–3 GB；低于这个数会 OOM）。
- 磁盘至少 5 GB 空闲（torch 约 540 MB、sentence-transformers 及依赖约几百 MB、
  BGE-M3 模型文件约 1–2.3 GB、仓库本身约 50 MB）。
- CPU 即可（脚本自动检测 CUDA，有 GPU 会用，没 GPU 走 CPU，慢一些但能跑）。

## 第 0 步：把代码弄到新机器

```bash
git clone https://github.com/daxian-dbw/pwsh-issue-kb.git
cd pwsh-issue-kb
git log --oneline -1   # 确认在最新 main
ls scripts/embed_bge_m3.py scripts/eval_vector.py   # 两个脚本必须在
```

注意：两个向量脚本写于 2026-11-29，起初只在原来那台机器上，未提交。
如果 `ls` 找不到它们，说明还没推送——先在原机器上提交并推送（或用
scp/rsync 把两个文件拷进 `scripts/`），再继续。

## 第 1 步：装依赖（顺序重要：先装 CPU 版 torch）

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt   # numpy 2.5.5、sentence-transformers 6.3.0 等
python3 -c "import torch, sentence_transformers, numpy; print(torch.__version__)"
```

顺序不能反：先装 requirements.txt 的话，sentence-transformers 会顺带从
PyPI 拉 CUDA 版 torch（约 800 MB，本机没 GPU，白白占地方）。
如果 pip 报错 `/tmp` 空间不足（原机器的 /tmp 只有 512 MB），把构建目录
指到别处再装：`TMPDIR=~/workspace/tmp pip install ...`。

## 第 2 步：冒烟测试（只编 5 条）

```bash
python3 scripts/embed_bge_m3.py --limit 5
```

期望输出里有 `records: 5`、`device: cpu`（或 cuda）、`encoded (5, 1024)`，
并写出 `data/vectors_bge_m3.npz`。第一次跑会先从 HuggingFace 下载
BAAI/bge-m3，存到 `~/.cache/huggingface`，之后离线也能用。
这一步是验证依赖、模型下载、内存都 OK；5 条很快，几十秒。

## 第 3 步：全量编码（2,046 条记录）

```bash
python3 scripts/embed_bge_m3.py
```

期望：`records: 2046`、`encoded (2046, 1024)`、`wrote
data/vectors_bge_m3.npz`（约 8 MB）。CPU 上几分钟完成（视核数而定）。
每条记录一段文本（标题 + 摘要 + 详情），一个向量，不做切分——最长
记录 443 token，远没到模型 8,192 的上限。写盘是原子化的（先写临时
文件再替换），中途失败不会留半个文件。

## 第 4 步：先跑 BM25 基线（不用模型，验证评估脚本本身）

```bash
python3 scripts/eval_vector.py --mode bm25
```

期望：与 `scripts/eval_formal.py` 一致，57/60（duplicate 25/25、QA
21/22、decision 11/11、abstain 0/2）。如果这里不是 57/60，先停下——
说明评估脚本或数据有问题，向量模式的结果也不可信。

## 第 5 步：跑完整三方对照

```bash
python3 scripts/eval_vector.py
```

默认 `--mode all`，三种方式各跑一遍：BM25、纯向量（余弦相似度）、
混合（BM25 前 50 + 向量前 50，用 RRF `1/(60+排名)` 合并，取前 5 计分）。
查询默认带 BGE 的检索指令（`Represent this sentence for searching
relevant passages: `）；想做消融对比可加 `--no-instruction` 再跑一次。
结果写进 `data/eval_vector_result.json`（`params` / `modes` / `focus`
三节），耗时约一两分钟（主要是加载模型）。

## 第 6 步：读结果（三件事）

打开 `data/eval_vector_result.json`，看：

1. **`modes.hybrid` 与 `modes.vector` 的通过数 vs 57**——有没有破坏
   原来通过的 case？混合模式的通过数如果低于 57，说明向量拖垮了
   BM25（此前用随机向量合成测试时，混合曾跌到 51/60，证明合并对
   向量质量敏感）。
2. **`focus` 里 #9284**——这是 BM25 唯一丢的 QA case（Export-Csv
   换行导致输出非法，换说法就查不到）。看它在向量/混合模式下的排
   名是否进了前 5。
3. **`focus.abstention_cosine`**——两个必须拒答的 case（Haiku、z/OS）
   的 top-1 余弦相似度，对比能答的 case 的最小值 / p10 / 中位数。
   只有拒答的分数明显低于能答的，阈值才存在，拒答才做得出来。

三条同时满足，向量才值得接入；否则保持 BM25。

## 第 7 步：把结果带回来

需要带回来的只有两个文件：`data/eval_vector_result.json`（结论）
和 `data/vectors_bge_m3.npz`（向量本身，之后复用或接入 serving 时用）。
两个都是生成物，**不要提交进 git**（`.npz` 约 8 MB，可随时用第 3 步
重算；结果 JSON 同理）。建议在 `.gitignore` 里加两行：

```
data/vectors_*.npz
data/eval_vector_result.json
```

## 故障排查

- **OOM / 被系统杀掉**：内存不够。关掉其他占内存的程序，或换一台
  内存更大的机器；不要改小 batch——batch 32 已经很小，瓶颈是模型
  本身（FP32 权重 2.27 GB + 开销）。
- **pip 装了 CUDA 版 torch**：装 requirements.txt 之前没先装 CPU 版。
  卸载重装：`pip uninstall torch`，再按第 1 步顺序装。
- **下载模型失败**：确认能访问 huggingface.co；公司网络可能需要代理。
  模型缓存在 `~/.cache/huggingface`，拷走这个目录就能离线复用。
- **`FileNotFoundError: data/vectors_bge_m3.npz`**：第 3 步没跑或没跑完，
  先跑 `embed_bge_m3.py`。
- **向量/混合模式 exit 2**：缺依赖或缺向量文件，按报错里的安装指引装。
