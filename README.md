# CSV Processor

Transform, filter, and analyze CSV files from the command line.

## Features

- Filter rows by column value
- Sort data
- Select specific columns
- Aggregate and summarize
- Remove duplicates
- Add computed columns
- Analyze CSV structure
- Zero dependencies

## Usage

### Filter data
```bash
python csv_processor.py -i data.csv -f status eq active
python csv_processor.py -i data.csv -f price gt 100
python csv_processor.py -i data.csv -f name contains "John"
```

### Sort data
```bash
python csv_processor.py -i data.csv -s price -r
```

### Select columns
```bash
python csv_processor.py -i data.csv -c name,email,price
```

### Remove duplicates
```bash
python csv_processor.py -i data.csv -d email
```

### Aggregate data
```bash
python csv_processor.py -i data.csv -a category price sum total
# Groups by 'category', sums 'price', outputs to 'total'
```

### Analyze structure
```bash
python csv_processor.py -i data.csv --analyze
```

### Output options
```bash
# As JSON
python csv_processor.py -i data.csv --json

# Save to file
python csv_processor.py -i data.csv -o output.csv

# Show first 10 rows
python csv_processor.py -i data.csv --head 10
```

## Use Cases

- Data cleaning
- Report generation
- Database prep
- Excel alternative
- Quick analysis

## Support

If this tool helps you, consider supporting development:
- GitHub Sponsors: @aidencole
- Ko-fi: ko-fi.com/aidencole
