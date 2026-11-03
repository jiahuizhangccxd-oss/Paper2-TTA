# HUST预处理权限补查

2026-10-30。load_data默认norm=False返回原信号；norm=True对整条record按通道fit StandardScaler后才切窗。主程序默认False，当前NPY是否确由该参数生成没有运行命令/原始比对证据。

位置：D:/Research/zjh-数据预处理/generate_HUST_datasets.py:load_data L12–46；main L77–90、99–103

边界：若采用norm=True的全record预处理，目标流会预用同record后续统计；这里只是条件性权限风险，不断言现NPY已经泄漏。需核生成参数，或只使用源固定/当前窗可观测的预处理。
