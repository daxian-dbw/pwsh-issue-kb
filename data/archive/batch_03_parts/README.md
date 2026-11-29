# batch_03 旧拆分残留（已归档，2026-11-27）

这 5 个文件（共 84 条记录）是 batch_03 在抽取过程中的旧拆分残留，与主文件
`data/knowledge_full_batch_03.json` 内容重复，但置信度已过时
（如 PS-10683-1 在 part_1 里是 medium，主文件已是 high）。

`scripts/merge_batches.py` 只读 `knowledge_full_batch_[0-9][0-9].json` 这 33 个
标准文件，合并结果从不受它们影响；但它们曾误导核查（21–25 组报告里
"同一 record_id 置信度打架"的假象就是它们造成的），故移入此处归档，
不再参与任何核查与合并。按用户要求保留全部数据，不删除。
