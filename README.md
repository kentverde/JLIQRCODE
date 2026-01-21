# QR Code Generator for UTM Campaign URLs

A Python CLI tool that generates QR codes from CSV data or manual input, embedding Google Analytics UTM campaign parameters into URLs.

## Features

- **CSV batch processing** - Generate multiple QR codes from a spreadsheet
- **Manual mode** - Create single QR codes via command line
- **Date filtering** - Process only rows within a specified date range
- **Auto URL building** - Constructs UTM URLs from base URL + parameters
- **Smart column detection** - Flexibly maps CSV columns by name

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### From CSV (all rows)

```bash
python qr_generator.py --csv campaigns.csv
```

### From CSV (filtered by date)

```bash
python qr_generator.py --csv campaigns.csv --from-date 2026-01-01 --to-date 2026-01-31
```

### Manual single URL

```bash
python qr_generator.py --url "https://example.com" --source "facebook" --medium "social" --campaign "winter-sale"
```

### With optional UTM parameters

```bash
python qr_generator.py --url "https://example.com" \
  --source "email" \
  --medium "newsletter" \
  --campaign "january-promo" \
  --term "deals" \
  --content "header-link"
```

### Custom output directory

```bash
python qr_generator.py --csv campaigns.csv --output my_qr_codes/
```

## CSV Format

The tool expects a CSV with these columns:

| Column | Required | Description |
|--------|----------|-------------|
| Date | No | Date for filtering (supports multiple formats) |
| Website URL | Yes | Base URL before UTM parameters |
| Source | Yes | `utm_source` - Traffic source (e.g., google, facebook, newsletter) |
| Medium | Yes | `utm_medium` - Marketing medium (e.g., cpc, email, social) |
| Campaign | Yes | `utm_campaign` - Campaign name |
| Term | No | `utm_term` - Paid search keywords |
| Content | No | `utm_content` - Differentiate links pointing to same URL |
| Notes | No | For your reference (ignored by tool) |

### Example CSV

```csv
Date,Website URL,Source,Medium,Campaign,Term,Content,Notes
1/21/26,https://www.example.com/,GES21,Swatch,Campaign Name X,,,Trade show
1/22/26,https://www.example.com/products,Email,Newsletter,Winter Sale,deals,header,Monthly email
```

## Output

- QR codes are saved as PNG images in the `output/` directory (default)
- Filenames follow the pattern: `{source}_{campaign}.png`
- Duplicate filenames are automatically numbered (e.g., `source_campaign_1.png`)

## UTM Parameters Reference

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `utm_source` | Identifies the traffic source | google, facebook, newsletter |
| `utm_medium` | Identifies the marketing medium | cpc, email, social, qr-code |
| `utm_campaign` | Identifies the campaign name | spring-sale, product-launch |
| `utm_term` | Identifies paid search keywords | running+shoes |
| `utm_content` | Differentiates similar content/links | logo-link, text-link |

## Command Reference

```
usage: qr_generator.py [-h] (--csv FILE | --url URL) [--from-date DATE]
                       [--to-date DATE] [--source SOURCE] [--medium MEDIUM]
                       [--campaign CAMPAIGN] [--term TERM] [--content CONTENT]
                       [--output OUTPUT]

options:
  -h, --help            show this help message and exit
  --csv FILE            Path to CSV file
  --url URL             Base URL for manual mode
  --from-date DATE      Start date filter (YYYY-MM-DD)
  --to-date DATE        End date filter (YYYY-MM-DD)
  --source SOURCE       UTM source (required for manual mode)
  --medium MEDIUM       UTM medium (required for manual mode)
  --campaign CAMPAIGN   UTM campaign (required for manual mode)
  --term TERM           UTM term (optional)
  --content CONTENT     UTM content (optional)
  --output OUTPUT, -o OUTPUT
                        Output directory (default: output)
```
