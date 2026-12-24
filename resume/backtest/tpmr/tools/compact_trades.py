import argparse
import csv
from pathlib import Path

FIELDS = ['entry_date', 'exit_date', 'entry', 'exit', 'setup', 'reason', 'days', 'net_pts']


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with args.input.open(newline='') as source, args.output.open('w', newline='') as target:
        reader = csv.DictReader(source)
        writer = csv.DictWriter(target, fieldnames=FIELDS, lineterminator='\n')
        writer.writeheader()
        for row in reader:
            writer.writerow({field: row[field] for field in FIELDS})


if __name__ == '__main__':
    main()
