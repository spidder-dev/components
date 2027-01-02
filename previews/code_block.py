from spidder import component, div
from components.code_block import CodeBlock

SALES = '''@component
def Sales():
    rows, loading, error = fetch("/api/sales")
    return Card(
        BarChart(rows or [], x="month", y="total"),
        title="Sales by month",
    )'''

TOTALS = '''def total(rows):
    return sum(rows)
    return sum(r[1] for r in rows)'''

ORDER = '''{
  "id": 1042,
  "paid": true,
  "items": ["tea", "milk"]
}'''


@component
def CodeBlockDemo():
    return div(
        CodeBlock(SALES, language="python", name="app.py", marked=[3]),
        CodeBlock(TOTALS, language="python", name="totals.py", removed=[2], added=[3]),
        CodeBlock(ORDER, language="json", line_numbers=False),
        CodeBlock("pip install spidder", prompt="$"),
        className="flex w-full max-w-xl flex-col gap-5",
    )
