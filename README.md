# 📊 Marks Analysis

This project is a Streamlit-powered dashboard for analyzing undergraduate marks data from Savitribai Phule Pune University. It helps students explore semester-wise performance, review subject-wise results, and plan their academic future with clarity.

![Dashboard](snapshots/1.png)

## ✨ Highlights

- 📈 Visual analysis of semester-wise marks and performance
- 🧠 Easy subject-wise result review
- 🎯 A special Target SGPA feature placed below the first-screen dashboard to help users estimate the performance needed to reach a desired SGPA
- 📂 Support for uploading cleaned semester CSV files

![Target SGPA](snapshots/2.png)

## 🤖 Claude.ai Prompt for PDF to CSV Conversion

Use the following prompt with Claude.ai to convert university result PDFs into clean semester-wise CSV files:

```
I'm uploading my university marksheet PDF (Savitribai Phule Pune University undergraduate results, All Sem).

Please extract each semester's data and output separate CSV content for each semester, clearly labeled (e.g., "## Sem 1", "## Sem 2", etc.).

Each CSV must follow this exact structure — no deviations:

Course Code,Course Name,Co. Type,Tot. Crd,Earn. Crd,Grade,Credit Pts

Rules:
- "Co. Type" must use these exact values: TH, PR, TW, OR, TW+PR, TW+OR, AC — match what's printed in the PDF exactly
- "Tot. Crd" and "Earn. Crd" should be integers
- "Credit Pts" should be an integer (grade point × earned credits)
- If a subject has multiple rows (e.g., TH + PR listed separately), keep them as separate rows with the same Course Code and Course Name
- Audit/non-credit courses (like Environmental Studies, Code of Conduct) should be included with Grade "AC" and Credit Pts "0"
- Do not merge, skip, or summarize any subject rows
- Do not add any extra columns or a totals/SGPA row
- Output raw CSV text (no markdown code fences, no extra commentary between rows)

Output all semesters sequentially, each preceded by a ## Sem N header line (outside the CSV block).
```

## 🍴 Fork and Clone the Project

1. Fork this repository on GitHub.
2. Clone your fork to your local machine:

```bash
git clone https://github.com/Jaidatt007/data-analysis-and-business-intelligence.git
cd "UG Marks Analysis"
```

## 🚀 Setup with uv

Initialize the project:

```bash
uv init
```

Create a virtual environment:

```bash
uv venv
```

Activate the virtual environment:

On Windows Command Prompt:

```cmd
.venv\Scripts\activate
```

Install dependencies:

```bash
uv add -r requirements.txt
```

Run the app:

```bash
streamlit run app.py
```

