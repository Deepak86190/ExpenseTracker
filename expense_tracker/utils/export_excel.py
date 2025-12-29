import pandas as pd

def export_to_excel(expenses):
    df = pd.DataFrame(expenses)
    path = "expenses.xlsx"
    df.to_excel(path, index=False)
    return path
