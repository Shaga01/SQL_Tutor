# Export Guide (PDF for Canvas)

Use the IEEE LaTeX file for true double-column formatting.

## Preferred Method: IEEE LaTeX (Double Column)

Main source:
- `report/SQL_Tutor_Thesis_Report_IEEE.tex`

Figures (PNG):
- `report/figures/system_block_diagram.png`
- `report/figures/evaluation_piechart.png`

### Compile with pdflatex

```bash
cd /Users/shashwat/Desktop/sql-tutor-capstone/report
pdflatex SQL_Tutor_Thesis_Report_IEEE.tex
pdflatex SQL_Tutor_Thesis_Report_IEEE.tex
```

Output:
- `report/SQL_Tutor_Thesis_Report_IEEE.pdf`

Rename for submission:
- `Shashwat_Gautam_SQL_Tutor_Report.pdf`

## If pdflatex is not installed

Open `report/SQL_Tutor_Thesis_Report_IEEE.tex` in Overleaf:
1. Create new project in Overleaf
2. Upload the `.tex` file and both PNG figures
3. Compile
4. Download PDF

## Optional Markdown version

You can still use:
- `report/SQL_Tutor_Thesis_Report.md`

But Markdown export is not strictly guaranteed to preserve true two-column IEEE style. For the course requirement, prefer the LaTeX IEEE file.
