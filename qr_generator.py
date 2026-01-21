#!/usr/bin/env python3
"""
QR Code Generator for UTM Campaign URLs

Generates QR codes from CSV data or manual input with Google Analytics
UTM campaign parameters.

Usage:
    # From CSV - all rows
    python qr_generator.py --csv data.csv

    # From CSV - date filtered
    python qr_generator.py --csv data.csv --from-date 2026-01-01 --to-date 2026-01-31

    # Manual single URL
    python qr_generator.py --url "https://example.com" --source "facebook" --medium "social" --campaign "winter-sale"
"""

import argparse
import csv
import os
import re
import sys
from datetime import datetime
from urllib.parse import urlencode, urlparse, urlunparse, parse_qs

try:
    import qrcode
except ImportError:
    print("Error: qrcode library not installed. Run: pip install qrcode[pil]")
    sys.exit(1)


def sanitize_filename(name: str) -> str:
    """Convert a string to a safe filename."""
    # Replace spaces with underscores
    name = name.replace(" ", "_")
    # Remove or replace unsafe characters
    name = re.sub(r'[<>:"/\\|?*]', '', name)
    # Limit length
    return name[:100].lower()


def build_utm_url(base_url: str, source: str, medium: str, campaign: str,
                  term: str = None, content: str = None) -> str:
    """Build a URL with UTM parameters."""
    # Parse the base URL
    parsed = urlparse(base_url)

    # Get existing query parameters
    existing_params = parse_qs(parsed.query)

    # Build UTM parameters
    utm_params = {
        'utm_source': source,
        'utm_medium': medium,
        'utm_campaign': campaign,
    }

    if term:
        utm_params['utm_term'] = term
    if content:
        utm_params['utm_content'] = content

    # Merge existing params with UTM params (UTM params take precedence)
    for key, value in existing_params.items():
        if key not in utm_params:
            utm_params[key] = value[0] if len(value) == 1 else value

    # Build the new query string
    query_string = urlencode(utm_params)

    # Reconstruct the URL
    new_url = urlunparse((
        parsed.scheme,
        parsed.netloc,
        parsed.path,
        parsed.params,
        query_string,
        parsed.fragment
    ))

    return new_url


def generate_qr_code(url: str, output_path: str, size: int = 10) -> None:
    """Generate a QR code image for the given URL."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=size,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    img.save(output_path)


def parse_date(date_str: str) -> datetime:
    """Parse a date string in various formats."""
    formats = [
        '%Y-%m-%d',      # 2026-01-21
        '%m/%d/%y',      # 1/21/26
        '%m/%d/%Y',      # 1/21/2026
        '%d/%m/%Y',      # 21/01/2026
        '%Y/%m/%d',      # 2026/01/21
    ]

    for fmt in formats:
        try:
            return datetime.strptime(date_str.strip(), fmt)
        except ValueError:
            continue

    raise ValueError(f"Unable to parse date: {date_str}")


def process_csv(csv_path: str, output_dir: str, from_date: datetime = None,
                to_date: datetime = None) -> list:
    """Process a CSV file and generate QR codes."""
    results = []

    with open(csv_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)

        # Normalize column names (handle variations)
        fieldnames = reader.fieldnames
        if not fieldnames:
            print("Error: CSV file is empty or has no headers")
            return results

        # Create column mapping (case-insensitive)
        col_map = {}
        for col in fieldnames:
            col_lower = col.lower().strip()
            if 'date' in col_lower:
                col_map['date'] = col
            elif 'website' in col_lower or col_lower == 'url' or 'base' in col_lower:
                col_map['url'] = col
            elif 'source' in col_lower:
                col_map['source'] = col
            elif 'medium' in col_lower:
                col_map['medium'] = col
            elif 'campaign' in col_lower:
                col_map['campaign'] = col
            elif 'term' in col_lower:
                col_map['term'] = col
            elif 'content' in col_lower and 'utm' not in col_lower.replace('content', ''):
                col_map['content'] = col

        row_num = 0
        for row in reader:
            row_num += 1

            # Extract values using column mapping
            date_str = row.get(col_map.get('date', ''), '').strip()
            base_url = row.get(col_map.get('url', ''), '').strip()
            source = row.get(col_map.get('source', ''), '').strip()
            medium = row.get(col_map.get('medium', ''), '').strip()
            campaign = row.get(col_map.get('campaign', ''), '').strip()
            term = row.get(col_map.get('term', ''), '').strip()
            content = row.get(col_map.get('content', ''), '').strip()

            # Skip rows with missing required fields
            if not base_url or not source or not medium or not campaign:
                print(f"  Skipping row {row_num}: missing required fields")
                continue

            # Filter by date if specified
            if date_str and (from_date or to_date):
                try:
                    row_date = parse_date(date_str)
                    if from_date and row_date < from_date:
                        continue
                    if to_date and row_date > to_date:
                        continue
                except ValueError as e:
                    print(f"  Warning row {row_num}: {e}")

            # Build the UTM URL
            utm_url = build_utm_url(base_url, source, medium, campaign, term, content)

            # Generate filename
            filename = f"{sanitize_filename(source)}_{sanitize_filename(campaign)}.png"
            output_path = os.path.join(output_dir, filename)

            # Handle duplicate filenames
            counter = 1
            base_output_path = output_path
            while os.path.exists(output_path):
                name, ext = os.path.splitext(base_output_path)
                output_path = f"{name}_{counter}{ext}"
                counter += 1

            # Generate QR code
            generate_qr_code(utm_url, output_path)

            results.append({
                'row': row_num,
                'source': source,
                'campaign': campaign,
                'url': utm_url,
                'file': output_path
            })

            print(f"  Generated: {os.path.basename(output_path)}")

    return results


def manual_generate(url: str, source: str, medium: str, campaign: str,
                    term: str, content: str, output_dir: str) -> dict:
    """Generate a single QR code from manual input."""
    # Build the UTM URL
    utm_url = build_utm_url(url, source, medium, campaign, term, content)

    # Generate filename
    filename = f"{sanitize_filename(source)}_{sanitize_filename(campaign)}.png"
    output_path = os.path.join(output_dir, filename)

    # Generate QR code
    generate_qr_code(utm_url, output_path)

    return {
        'source': source,
        'campaign': campaign,
        'url': utm_url,
        'file': output_path
    }


def main():
    parser = argparse.ArgumentParser(
        description='Generate QR codes for URLs with UTM campaign parameters',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --csv campaigns.csv
  %(prog)s --csv campaigns.csv --from-date 2026-01-01 --to-date 2026-01-31
  %(prog)s --url "https://example.com" --source fb --medium social --campaign winter
        """
    )

    # Input modes
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument('--csv', metavar='FILE', help='Path to CSV file')
    input_group.add_argument('--url', help='Base URL for manual mode')

    # CSV filtering options
    parser.add_argument('--from-date', metavar='DATE',
                        help='Start date filter (YYYY-MM-DD)')
    parser.add_argument('--to-date', metavar='DATE',
                        help='End date filter (YYYY-MM-DD)')

    # Manual mode UTM parameters
    parser.add_argument('--source', help='UTM source (required for manual mode)')
    parser.add_argument('--medium', help='UTM medium (required for manual mode)')
    parser.add_argument('--campaign', help='UTM campaign (required for manual mode)')
    parser.add_argument('--term', help='UTM term (optional)')
    parser.add_argument('--content', help='UTM content (optional)')

    # Output options
    parser.add_argument('--output', '-o', default='output',
                        help='Output directory (default: output)')

    args = parser.parse_args()

    # Create output directory
    os.makedirs(args.output, exist_ok=True)

    if args.csv:
        # CSV mode
        print(f"Processing CSV: {args.csv}")

        if not os.path.exists(args.csv):
            print(f"Error: CSV file not found: {args.csv}")
            sys.exit(1)

        # Parse date filters
        from_date = None
        to_date = None
        if args.from_date:
            try:
                from_date = datetime.strptime(args.from_date, '%Y-%m-%d')
                print(f"  From date: {from_date.date()}")
            except ValueError:
                print(f"Error: Invalid from-date format. Use YYYY-MM-DD")
                sys.exit(1)
        if args.to_date:
            try:
                to_date = datetime.strptime(args.to_date, '%Y-%m-%d')
                print(f"  To date: {to_date.date()}")
            except ValueError:
                print(f"Error: Invalid to-date format. Use YYYY-MM-DD")
                sys.exit(1)

        results = process_csv(args.csv, args.output, from_date, to_date)

        print(f"\nGenerated {len(results)} QR code(s) in '{args.output}/'")

    else:
        # Manual mode
        if not all([args.source, args.medium, args.campaign]):
            print("Error: Manual mode requires --source, --medium, and --campaign")
            sys.exit(1)

        print(f"Generating QR code for: {args.url}")

        result = manual_generate(
            args.url, args.source, args.medium, args.campaign,
            args.term, args.content, args.output
        )

        print(f"\nGenerated: {result['file']}")
        print(f"URL: {result['url']}")


if __name__ == '__main__':
    main()
