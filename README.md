# Unmapped and Inactive Value Finder for New Partner Onboarding

This repository provides Python scripts to compare values from CSV files against the DynamoDB `bo.wlps` table and output unmapped/inactive values for `wlpID`, `prefix`, and `contraSubAccount` keys.

## Features

- Reads combinations from CSV files (2-letter, 4-letter, 3-integer).
- Scans a DynamoDB table for existing values.
- Outputs unmapped values to CSV files in a profile-specific output folder.

## Prerequisites

- Python 3.7+
- [pip](https://pip.pypa.io/en/stable/)
- AWS credentials configured (via `~/.aws/credentials` or environment variables)
- Access to the target DynamoDB table

## Setup

1. **Clone the repository:**

```bash
git clone git@github.com:aniloi/available-partner-values.git
```

2. **Create and activate a virtual environment**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. **Install dependencies:**

```bash
pip install boto3
```

3. **Prepare resources:**
   Ensure the following CSV files exist in the `resources/` folder:
   - `two_letter_combinations.csv`
   - `four_letter_combinations.csv`
   - `three_integer_combinations.csv`

   You can generate these using the provided scripts or your own method.

4. **Configure AWS credentials:**
   - Set up your AWS credentials using the AWS CLI or by editing `~/.aws/credentials`.
   - Make sure you have permission to scan the DynamoDB table.

## Usage

Run the script:

```bash
python find_unmapped_partner_values.py
```
or
```bash
python find_inactive_partner_values.py
```

- When prompted, enter your AWS profile name (or press Enter to use the default profile).
- The script will process each column and output unmapped values to the `output/<profile_name>/` directory.

## Output

- Unmapped values are saved as CSV files in the `output/<profile_name>/` folder:
  - `unmapped_prefixes.csv`
  - `unmapped_wlpids.csv`
  - `unmapped_contra_subaccounts.csv`
- Inactive values are saved as CSV files in the `output/<profile_name>/` folder:
  - `inactive_prefixes.csv`
  - `inactive_wlpids.csv`
  - `inactive_contra_subaccounts.csv`