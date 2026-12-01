# 向量检索实验：跑 BGE-M3 对照

目标：用两套评估判定向量检索是否值得接入。

判定标准（2026-11-29 更新，三条同时满足才算赢）：

1. **正式集不退化**：`data/eval_formal.json`（60 条）的通过数不低于
   **57/60**；混合模式尤其不能低于 57。
2. **扩展集有可解释提升**：`data/eval_vector_ext.json`（50 条）的
   paraphrase 类（paraphrase_qa 18 条 + paraphrase_decision 10 条）找回
   更多 BM25 漏掉的 case，同时 exact_term 8 条不退化；记录级指标
   （`expected_record_id`）不能和 issue 级差得太远。
3. **给出拒答信号**：`focus.abstention_cosine` 里 abstain（尤其
   abstain_near）的 top-1 余弦明显低于可回答 case；看 `separation` 与
   `best_threshold` 是否有稳定可分性。

实验分两步：先编码（`embed_bge_m3.py`），再评判（`eval_vector.py`）。
两个脚本都在 `scripts/` 下，README 脚本表有简介。

> **首轮结果（2026-11-30）**：正式集向量/混合 58/60，扩展集混合可回答题
> 36/36；`#9284` 已找回；但硬拒答阈值不成立。完整数据与判定见
> `docs/VECTOR_RESULT.md`。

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
ls scripts/embed_bge_m3.py scripts/eval_vector.py data/eval_vector_ext.json
```

两个向量脚本与扩展评估集都在当前工作树中；如果 clone 后找不到，说明
还没提交/推送，先同步代码。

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
并写出 `data/generated/vectors_bge_m3.npz`。第一次跑会先从 HuggingFace 下载
BAAI/bge-m3，存到 `~/.cache/huggingface`，之后离线也能用。
这一步是验证依赖、模型下载、内存都 OK；5 条很快，几十秒。

## 第 3 步：全量编码（2,046 条记录）

```bash
python3 scripts/embed_bge_m3.py
```

期望：`records: 2046`、`encoded (2046, 1024)`、`wrote
data/generated/vectors_bge_m3.npz`（约 8 MB）。CPU 上几分钟完成（视核数而定）。
每条记录一段文本（标题 + 摘要 + 详情），一个向量，不做切分——最长
记录 443 token，远没到模型 8,192 的上限。写盘是原子化的（先写临时
文件再替换），中途失败不会留半个文件。

## 第 4 步：先跑 BM25 基线（不用模型，验证评估脚本本身）

```bash
python3 scripts/eval_vector.py --mode bm25
python3 scripts/eval_vector.py --mode bm25 --cases data/eval_vector_ext.json \
    --out /tmp/eval_vector_ext_bm25.json
```

正式集期望：与 `scripts/eval_formal.py` 一致，57/60（duplicate 25/25、
QA 21/22、decision 11/11、abstain 0/2）。如果这里不是 57/60，先停下——
说明评估脚本或数据有问题，向量模式的结果也不可信。

扩展集期望：**33/50**，分类基线是 paraphrase_qa 16/18、exact_term
8/8、paraphrase_decision 7/10；记录级 27/36。BM25 在扩展集上漏掉
5 条可回答 case（14605、16874、10231、19121、27544），这正是向量
要有提升空间的地方；如果向量连这些也找不回，就没有接入理由。

## 第 5 步：跑完整三方对照

```bash
# 正式集（验收门）
python3 scripts/eval_vector.py

# 扩展集（向量实验专用，结果单独存）
python3 scripts/eval_vector.py --cases data/eval_vector_ext.json \
    --out data/generated/eval_vector_ext_result.json
```

默认 `--mode all`，三种方式各跑一遍：BM25、纯向量（余弦相似度）、
混合（BM25 前 50 + 向量前 50，用 RRF `1/(60+排名)` 合并，取前 5 计分）。
查询默认带 BGE 的检索指令（`Represent this sentence for searching
relevant passages: `）；想做消融对比可加 `--no-instruction` 再跑一次。
结果分别写进 `data/generated/eval_vector_result.json` 与
`data/generated/eval_vector_ext_result.json`（均为 `params` / `modes` / `focus`
三节），耗时约一两分钟（主要是加载模型）。

扩展集 50 条的构成：

| category | 条数 | 用途 |
|---|---|---|
| `paraphrase_qa` | 18 | 换说法问已有答案，避开记录原词；测语义召回 |
| `exact_term` | 8 | cmdlet / 参数 / 版本 / 报错原文；测 BM25 强项是否被向量拖累 |
| `paraphrase_decision` | 10 | 换说法问设计决策；测“为什么这样设计”的语义召回 |
| `abstain_far` | 8 | 完全域外（OpenVMS、Solaris/SPARC、AIX、ChromeOS、RISC-V、Windows Phone、ESXi、Arduino） |
| `abstain_near` | 6 | 近域但 KB 无答案（Windows XP、.NET Framework 3.5、Windows Server 2008、CentOS 6、Ubuntu 16.04、Debian 8） |

扩展集**不是**新的验收门；正式集 57/60 仍是唯一硬门。扩展集的作用是
把“向量到底有没有用、在哪里有用、拒答阈值是否可分”变成可比较的数字。

## 第 6 步：读结果

先看正式集 `data/generated/eval_vector_result.json`：

1. **`modes.hybrid` 与 `modes.vector` 的通过数 vs 57**——有没有破坏
   原来通过的 case？混合模式的通过数如果低于 57，说明向量拖垮了
   BM25（此前用随机向量合成测试时，混合曾跌到 51/60，证明合并对
   向量质量敏感）。
2. **`focus` 里 #9284**——这是 BM25 唯一丢的 QA case（Export-Csv
   换行导致输出非法，换说法就查不到）。看它在向量/混合模式下的排
   名是否进了前 5。

再看扩展集 `data/generated/eval_vector_ext_result.json`：

3. **`modes.<mode>.summary.by_category`**——逐类对比 BM25 / 向量 /
   混合。重点看：
   - `paraphrase_qa` 与 `paraphrase_decision`：向量/混合是否把 BM25
     漏掉的 5 条（14605、16874、10231、19121、27544）找回，且没有
     引入新的失败；
   - `exact_term`：必须保持 8/8（或至少不低于 BM25）；下降说明向量
     在精确术语上拖后腿；
   - `record-level`：`expected_record_id` 是否命中；issue 级过但记录
     级不过，说明命中了同 issue 的兄弟记录，不是目标结论。
4. **`focus.abstention_cosine`**——现在有 14 条 abstain，按
   `abstain_far` / `abstain_near` 分组。看：
   - 各类 abstain 的 top-1 余弦 vs 可回答 case 的 min / p10 / median；
   - `separation = 可回答 min − abstain max`：`> 0` 才存在完美阈值；
   - `best_threshold`：扫描得到的阈值、balanced accuracy、可回答通过
     率、abstain 通过率。近域 abstain（如 Ubuntu 16.04）分数通常更
     高，如果它和可回答 case 重叠，阈值就做不出来。
5. **失败清单**——脚本会打印每个 FAIL 的 `top5` 与
   `record_rank`；把失败归到“没召回 / 召回错 / 命中兄弟记录”三类，
   作为下一轮（换模型、改文本拼装、切 chunk、加 reranker）的依据。

三条验收标准（见文首）同时满足，向量才值得接入；否则保持 BM25。
正式集下降是硬回滚条件，扩展集提升只是“值得继续”的证据，不能拿扩展
集分数替代正式集。

## 第 7 步：把结果带回来

需要带回来三个文件：

- `data/generated/eval_vector_result.json`（正式集结论）
- `data/generated/eval_vector_ext_result.json`（扩展集结论）
- `data/generated/vectors_bge_m3.npz`（向量本身，之后复用或接入 serving 时用）

三个都是生成物，**不要提交进 git**（`.npz` 约 8.5 MB，可随时用第 3 步
重算；结果 JSON 同理）。它们都在 `data/generated/`；`.gitignore` 排除
该目录下除 `README.md` 外的所有文件，文件清单见 `data/generated/README.md`。

## 故障排查

- **OOM / 被系统杀掉**：内存不够。关掉其他占内存的程序，或换一台
  内存更大的机器；不要改小 batch——batch 32 已经很小，瓶颈是模型
  本身（FP32 权重 2.27 GB + 开销）。
- **pip 装了 CUDA 版 torch**：装 requirements.txt 之前没先装 CPU 版。
  卸载重装：`pip uninstall torch`，再按第 1 步顺序装。
- **下载模型失败**：确认能访问 huggingface.co；公司网络可能需要代理。
  模型缓存在 `~/.cache/huggingface`，拷走这个目录就能离线复用。
- **`FileNotFoundError: data/generated/vectors_bge_m3.npz`**：第 3 步没跑或没跑完，
  先跑 `embed_bge_m3.py`。
- **向量/混合模式 exit 2**：缺依赖或缺向量文件，按报错里的安装指引装。
