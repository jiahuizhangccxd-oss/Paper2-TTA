# CPER-TTA | Stage 10G · Paper Revision 2

The two manuscripts and two supplements are self-contained LaTeX documents. Run from this directory with a full TeX Live installation including IEEEtran and both Noto Serif CJK SC and Noto Sans CJK SC. The English documents use pdfLaTeX and the Chinese documents use XeLaTeX. Bibliographies are inline. The figures compile from PDF. Editable SVGs are supplied separately.

```sh
set -e
for pass in 1 2
do
  pdflatex -halt-on-error main.tex
  xelatex -halt-on-error main-zh.tex
  pdflatex -halt-on-error supplement.tex
  xelatex -halt-on-error supplement-zh.tex
done
cp main.pdf Paper2-MMTTA-IEEE-Draft.pdf
cp main-zh.pdf Paper2-MMTTA-IEEE-Draft-ZH.pdf
cp supplement.pdf Paper2-MMTTA-IEEE-Supplement.pdf
cp supplement-zh.pdf Paper2-MMTTA-IEEE-Supplement-ZH.pdf
```

| Figure | English | 中文 |
|---|---|---|
| 1. Motivation | Motivation-EN | motCN |
| 2. CPER-TTA (R08+C8) | G13-EN | frameCN |
| 3. Conditional accuracy and directional errors | Evidence-EN | Evidence-ZH |

G13-EN is a legacy filename. The diagram describes CPER-TTA. R1-D5-EN.pdf, if present, is not used by this revision.

## Evidence map

The Stage 10G-FS-Freeze results and operating point remain fixed. P3-C0 is a comparator. ME-5 is reported in S1–S5, including the separation of proposal quality and gate decisions. ME-6B is reported in S6–S8, including the two MCC5 stream orders and the directions of severity errors. See S4 for the discrepancy in the T channel label. The archive supports rebuilding the paper, not rerunning the frozen experiments. Author information remains to be completed.

中文主稿与补充材料分别使用 main-zh.tex 和 supplement-zh.tex。S1–S5 给出辅助头在不同条件下的性能和门控分解，S6–S8 给出故障混淆方向、配对统计及分析边界。S4 说明通道命名差异。编译无需访问冻结实验工作区。
