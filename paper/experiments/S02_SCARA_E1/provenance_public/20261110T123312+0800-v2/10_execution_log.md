# 审计执行记录的公开摘要

历史审计基线 Git commit 为 `7a9c6933e6383667d20ba107b128ee748e657096`。原审计读取原始 TDMS 及索引，复核既有 NPY 的通道、切片和振动取模重放，完成时退出码为 0。逐值复核最大绝对差为 0。记录身份核验支持候选集合的物理对象隔离。完整命令、来源清单、重建行区间和校验记录保存在内部。

公开脚本用于在获得数据授权后复核单个容器的方法。调用者在本机提供输入和既有 NPY 中的授权对照起始行。代码位置与哈希见 [代码来源](05_code_provenance.csv)。

```powershell
python -B ./audit_scara_tdms.py --tdms $env:SCARA_TDMS
python -B ./audit_scara_tdms.py --tdms $env:SCARA_TDMS --npy $env:SCARA_EXISTING_NPY --row-start $env:SCARA_NPY_ROW_START
```

命令从本公开目录运行，输出聚合核验值。原始采集与逐窗电振共时状态仍为 `UNVERIFIED`。
