SPENDING_DATA = "2024/spending_extract_full.csv"
REVENUE_DATA = "2024/revenue_extract_full.csv"
SEP = " \u2192 "

import csv, json
from pathlib import Path

# Path to the current file
current_file = Path(__file__)

sankey = {}
total_spend = 0
spending_data = {}
total_revenue = 0
revenue_data = {}

def parse_csv(file: str) -> tuple[dict, float]:
    total = 0.0
    output_data = {}
    # group dollar amounts into common portfolios/groupings (`level_1` in the csv). if there is a 
    # single entry for a portolfio in `level_1`, the amount gets directly reported 
    with open(file) as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            amount = int(row["expenditures"])/1000000
            total += amount
            children = output_data.get(row["level_1"], [])
            if row["level_2"] == "":
                output_data[row["level_1"]] = amount
            else:
                children.append({
                    "name": row["level_1"] + SEP + row["level_2"],
                    "amount": amount
                })
                output_data[row["level_1"]] = children
    return output_data, total

def format_spending(key, value):
    """ Formats the kv pair as a dict like 
    `{name: key, children: value}` when `value` is a list of child values, 
    and like `{name: key, amount: value}` when `value` is an int.
    """
    out = {"name": key}
    if type(value) is list:
        out["children"] = value
    else:
        out["amount"] = value
    return out

spending_data, total_spend = parse_csv(current_file.parent/SPENDING_DATA)
revenue_data, total_revenue = parse_csv(current_file.parent/REVENUE_DATA)

# generate the sankey json structure
output = {
    "total": total_spend,
    "spending": total_spend,
    "revenue": total_revenue,
    "spending_data": { "name": "Spending", "children": [format_spending(key, value) for key, value in spending_data.items()] },
    "revenue_data": { "name": "Revenue", "children": [format_spending(key, value) for key, value in revenue_data.items()] }
    
}

# save the generated structure to json
with open('sankey.json', 'w') as f:
    json.dump(output, f)