import boto3
import csv
import json
import os

# Get user input for profile
profile_name = input("Enter AWS profile name (or press Enter for default): ").strip()

# Initialize DynamoDB client
if profile_name:
    session = boto3.Session(profile_name=profile_name)
    dynamodb = session.client('dynamodb', region_name='us-east-1')
    print(f"Using AWS profile: {profile_name}")
    output_folder = os.path.join("output", profile_name)
else:
    dynamodb = boto3.client('dynamodb', region_name='us-east-1')
    print("Using default AWS profile")
    output_folder = os.path.join("output", "default")

# Create output folder if it doesn't exist
os.makedirs(output_folder, exist_ok=True)

table_name = 'bo.wlps'

# Function to scan DynamoDB table for specific column
def get_all_values_from_dynamodb(column_name):
    values_in_db = set()

    try:
        # Scan the table
        response = dynamodb.scan(
            TableName=table_name,
            ProjectionExpression=column_name
        )

        # Process first batch
        for item in response['Items']:
            if column_name in item:
                if 'S' in item[column_name]:  # String type
                    values_in_db.add(item[column_name]['S'])
                elif 'N' in item[column_name]:  # Number type
                    values_in_db.add(item[column_name]['N'])

        # Handle pagination if there are more items
        while 'LastEvaluatedKey' in response:
            response = dynamodb.scan(
                TableName=table_name,
                ProjectionExpression=column_name,
                ExclusiveStartKey=response['LastEvaluatedKey']
            )

            for item in response['Items']:
                if column_name in item:
                    if 'S' in item[column_name]:
                        values_in_db.add(item[column_name]['S'])
                    elif 'N' in item[column_name]:
                        values_in_db.add(item[column_name]['N'])

    except Exception as e:
        print(f"Error scanning DynamoDB table for {column_name}: {e}")
        return set()

    return values_in_db

# Function to read CSV and find unmapped values
def process_column(csv_filename, column_name, output_filename):
    # Read CSV file
    csv_values = set()
    try:
        with open(csv_filename, 'r') as file:
            reader = csv.reader(file)
            next(reader, None)  # Skip header row
            for row in reader:
                if row:  # Skip empty rows
                    csv_values.add(row[0].strip())  # Assuming value is in first column
    except FileNotFoundError:
        print(f"Warning: {csv_filename} not found, skipping {column_name}")
        return None

    # Get values from DynamoDB
    db_values = get_all_values_from_dynamodb(column_name)

    # Find unmapped values (in CSV but not in DynamoDB)
    unmapped_values = csv_values - db_values

    # Save unmapped values to file
    output_path = os.path.join(output_folder, output_filename)
    with open(output_path, 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([f'unmapped_{column_name}'])  # Header
        for value in sorted(unmapped_values):
            writer.writerow([value])

    return {
        'csv_count': len(csv_values),
        'db_count': len(db_values),
        'unmapped_count': len(unmapped_values),
        'output_file': output_path
    }

# Process all three columns
columns_to_process = [
    ('resources/two_letter_combinations.csv', 'prefix', 'unmapped_prefixes.csv'),
    ('resources/four_letter_combinations.csv', 'wlpID', 'unmapped_wlpids.csv'),
    ('resources/three_integer_combinations.csv', 'contraSubAccount', 'unmapped_contra_subaccounts.csv')
]

print(f"\nProcessing DynamoDB table: {table_name}")
print(f"Output folder: {output_folder}/")
print("=" * 60)

for csv_file, column_name, output_file in columns_to_process:
    print(f"\nProcessing {column_name}...")
    result = process_column(csv_file, column_name, output_file)

    if result:
        print(f"Total {column_name} in CSV: {result['csv_count']}")
        print(f"Total {column_name} in DynamoDB: {result['db_count']}")
        print(f"Unmapped {column_name}: {result['unmapped_count']}")
        print(f"Results saved to: {result['output_file']}")

print(f"\n" + "=" * 60)
print("Processing complete!")
