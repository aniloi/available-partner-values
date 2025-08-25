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

# Function to scan DynamoDB table for inactive records in specific column
def get_inactive_values_from_dynamodb(column_name):
    inactive_values = set()

    try:
        # Scan the table with filter for active = 0
        response = dynamodb.scan(
            TableName=table_name,
            ProjectionExpression=f'{column_name}, active',
            FilterExpression='active = :active_val',
            ExpressionAttributeValues={
                ':active_val': {'N': '0'}
            }
        )

        # Process first batch
        for item in response['Items']:
            if column_name in item and 'active' in item:
                if 'S' in item[column_name]:  # String type
                    inactive_values.add(item[column_name]['S'])
                elif 'N' in item[column_name]:  # Number type
                    inactive_values.add(item[column_name]['N'])

        # Handle pagination if there are more items
        while 'LastEvaluatedKey' in response:
            response = dynamodb.scan(
                TableName=table_name,
                ProjectionExpression=f'{column_name}, active',
                FilterExpression='active = :active_val',
                ExpressionAttributeValues={
                    ':active_val': {'N': '0'}
                },
                ExclusiveStartKey=response['LastEvaluatedKey']
            )

            for item in response['Items']:
                if column_name in item and 'active' in item:
                    if 'S' in item[column_name]:
                        inactive_values.add(item[column_name]['S'])
                    elif 'N' in item[column_name]:
                        inactive_values.add(item[column_name]['N'])

    except Exception as e:
        print(f"Error scanning DynamoDB table for inactive {column_name}: {e}")
        return set()

    return inactive_values

# Function to read CSV and find inactive values
def process_inactive_column(csv_filename, column_name, output_filename):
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

    # Get inactive values from DynamoDB
    inactive_db_values = get_inactive_values_from_dynamodb(column_name)

    # Find CSV values that match inactive records in DynamoDB
    inactive_csv_values = csv_values & inactive_db_values

    # Save inactive values to file
    output_path = os.path.join(output_folder, output_filename)
    with open(output_path, 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([f'inactive_{column_name}'])  # Header
        for value in sorted(inactive_csv_values):
            writer.writerow([value])

    return {
        'csv_count': len(csv_values),
        'inactive_db_count': len(inactive_db_values),
        'inactive_csv_count': len(inactive_csv_values),
        'output_file': output_path
    }

# Process all three columns for inactive records
columns_to_process = [
    ('resources/two_letter_combinations.csv', 'prefix', 'inactive_prefixes.csv'),
    ('resources/four_letter_combinations.csv', 'wlpID', 'inactive_wlpids.csv'),
    ('resources/three_integer_combinations.csv', 'contraSubAccount', 'inactive_contra_subaccounts.csv')
]

print(f"\nProcessing DynamoDB table: {table_name}")
print(f"Looking for records where 'active' = 0")
print(f"Output folder: {output_folder}/")
print("=" * 60)

for csv_file, column_name, output_file in columns_to_process:
    print(f"\nProcessing inactive {column_name}...")
    result = process_inactive_column(csv_file, column_name, output_file)

    if result:
        print(f"Total {column_name} in CSV: {result['csv_count']}")
        print(f"Total inactive {column_name} in DynamoDB: {result['inactive_db_count']}")
        print(f"CSV values that are inactive in DynamoDB: {result['inactive_csv_count']}")
        print(f"Results saved to: {result['output_file']}")

print(f"\n" + "=" * 60)
print("Inactive records processing complete!")
