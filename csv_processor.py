#!/usr/bin/env python3
"""
CSV Processor - Transform, filter, and analyze CSV files.
"""

import csv
import json
import argparse
from typing import List, Dict, Any, Callable


def read_csv(filepath: str) -> List[Dict]:
    """Read CSV file and return list of dicts."""
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return list(reader)


def write_csv(filepath: str, data: List[Dict], fieldnames: List[str] = None):
    """Write list of dicts to CSV file."""
    if not data:
        return
    fieldnames = fieldnames or list(data[0].keys())
    with open(filepath, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)


def filter_csv(data: List[Dict], column: str, value: str, operator: str = 'eq') -> List[Dict]:
    """Filter CSV data by column value."""
    result = []
    for row in data:
        row_val = row.get(column, '')
        if operator == 'eq' and row_val == value:
            result.append(row)
        elif operator == 'contains' and value in str(row_val):
            result.append(row)
        elif operator == 'startswith' and str(row_val).startswith(value):
            result.append(row)
        elif operator == 'endswith' and str(row_val).endswith(value):
            result.append(row)
        elif operator == 'gt' and float(row_val) > float(value):
            result.append(row)
        elif operator == 'lt' and float(row_val) < float(value):
            result.append(row)
    return result


def sort_csv(data: List[Dict], column: str, reverse: bool = False) -> List[Dict]:
    """Sort CSV data by column."""
    return sorted(data, key=lambda x: x.get(column, ''), reverse=reverse)


def select_columns(data: List[Dict], columns: List[str]) -> List[Dict]:
    """Select specific columns from CSV data."""
    return [{col: row.get(col, '') for col in columns} for row in data]


def aggregate_csv(data: List[Dict], group_by: str, aggregate_col: str, func: str = 'sum') -> List[Dict]:
    """Aggregate CSV data by group."""
    groups = {}
    for row in data:
        key = row.get(group_by, '')
        if key not in groups:
            groups[key] = []
        try:
            groups[key].append(float(row.get(aggregate_col, 0)))
        except ValueError:
            groups[key].append(0)
    
    result = []
    for key, values in groups.items():
        if func == 'sum':
            val = sum(values)
        elif func == 'avg':
            val = sum(values) / len(values) if values else 0
        elif func == 'count':
            val = len(values)
        elif func == 'min':
            val = min(values) if values else 0
        elif func == 'max':
            val = max(values) if values else 0
        else:
            val = sum(values)
        result.append({group_by: key, f'{aggregate_col}_{func}': round(val, 2)})
    return result


def add_column(data: List[Dict], new_col: str, formula: Callable) -> List[Dict]:
    """Add new column with computed values."""
    for row in data:
        row[new_col] = formula(row)
    return data


def dedupe_csv(data: List[Dict], column: str) -> List[Dict]:
    """Remove duplicate rows based on column."""
    seen = set()
    result = []
    for row in data:
        val = row.get(column)
        if val not in seen:
            seen.add(val)
            result.append(row)
    return result


def analyze_csv(data: List[Dict]) -> Dict:
    """Get basic analysis of CSV data."""
    if not data:
        return {'rows': 0, 'columns': 0}
    
    columns = list(data[0].keys())
    numeric_cols = []
    for col in columns:
        try:
            for row in data[:10]:
                float(row.get(col, 0))
            numeric_cols.append(col)
        except ValueError:
            pass
    
    return {
        'rows': len(data),
        'columns': len(columns),
        'numeric_columns': numeric_cols
    }


def main():
    parser = argparse.ArgumentParser(
        description="Transform, filter, and analyze CSV files"
    )
    parser.add_argument('input', nargs='?', help='Input CSV file')
    parser.add_argument('-i', '--input', help='Input CSV file')
    parser.add_argument('-o', '--output', help='Output CSV file')
    parser.add_argument('-f', '--filter', nargs=3, metavar=('COL', 'OP', 'VAL'),
                        help='Filter: column operator value (eq, contains, gt, lt)')
    parser.add_argument('-s', '--sort', nargs='?', const='name', metavar='COLUMN',
                        help='Sort by column (use -r for reverse)')
    parser.add_argument('-r', '--reverse', action='store_true', help='Reverse sort')
    parser.add_argument('-c', '--columns', help='Select columns (comma-separated)')
    parser.add_argument('-a', '--aggregate', nargs=4, metavar=('GROUP', 'COL', 'FUNC', 'OUT'),
                        help='Aggregate: group_col value_col func out_col')
    parser.add_argument('-d', '--dedupe', metavar='COLUMN', help='Remove duplicates by column')
    parser.add_argument('--analyze', action='store_true', help='Analyze CSV structure')
    parser.add_argument('--json', action='store_true', help='Output as JSON')
    parser.add_argument('--head', type=int, help='Show first N rows')
    
    args = parser.parse_args()
    
    data = []
    if args.input:
        data = read_csv(args.input)
    
    if not data and args.filter:
        print("Error: Input file required for filtering")
        return
    
    if args.analyze and data:
        result = analyze_csv(data)
        print(json.dumps(result, indent=2) if args.json else 
              f"Rows: {result['rows']}, Columns: {result['columns']}, Numeric: {result['numeric_columns']}")
        return
    
    if args.filter and data:
        col, op, val = args.filter
        data = filter_csv(data, col, val, op)
    
    if args.sort and data:
        data = sort_csv(data, args.sort, args.reverse)
    
    if args.columns and data:
        cols = args.columns.split(',')
        data = select_columns(data, cols)
    
    if args.dedupe and data:
        data = dedupe_csv(data, args.dedupe)
    
    if args.aggregate and data:
        group_col, val_col, func, out_col = args.aggregate
        data = aggregate_csv(data, group_col, val_col, func)
        # Rename output column
        for row in data:
            row[out_col] = row.pop(f'{val_col}_{func}')
    
    if args.head and data:
        data = data[:args.head]
    
    if args.json:
        print(json.dumps(data, indent=2))
    elif args.output and data:
        write_csv(args.output, data)
        print(f"Saved {len(data)} rows to {args.output}")
    elif data:
        # Pretty print
        if data:
            headers = list(data[0].keys())
            print(','.join(headers))
            for row in data[:20]:
                print(','.join(str(row.get(h, '')) for h in headers))
            if len(data) > 20:
                print(f"... ({len(data)} total rows)")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
