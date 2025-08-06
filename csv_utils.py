import pandas as pd
import os
from email_validator import validate_email, EmailNotValidError

class CSVProcessor:
    def __init__(self):
        self.required_columns = ['name', 'email']
    
    def validate_csv_structure(self, file_path):
        """Validate CSV file structure and content"""
        try:
            # Read CSV file
            df = pd.read_csv(file_path)
            
            # Check if file is empty
            if df.empty:
                return False, "CSV file is empty"
            
            # Convert column names to lowercase for case-insensitive matching
            df.columns = df.columns.str.lower().str.strip()
            
            # Check required columns
            missing_columns = []
            for col in self.required_columns:
                if col not in df.columns:
                    missing_columns.append(col)
            
            if missing_columns:
                return False, f"Missing required columns: {', '.join(missing_columns)}"
            
            # Validate data
            validation_errors = []
            
            for index, row in df.iterrows():
                row_num = index + 2  # +2 because pandas is 0-indexed and we skip header
                
                # Check if name is empty
                if pd.isna(row['name']) or str(row['name']).strip() == '':
                    validation_errors.append(f"Row {row_num}: Name is empty")
                
                # Check if email is empty
                if pd.isna(row['email']) or str(row['email']).strip() == '':
                    validation_errors.append(f"Row {row_num}: Email is empty")
                else:
                    # Validate email format
                    try:
                        # Use check_deliverability=False to skip DNS validation for example domains
                        validate_email(str(row['email']).strip(), check_deliverability=False)
                    except EmailNotValidError:
                        validation_errors.append(f"Row {row_num}: Invalid email format - {row['email']}")
            
            if validation_errors:
                return False, "Validation errors:\n" + "\n".join(validation_errors[:10])  # Show first 10 errors
            
            return True, f"CSV file is valid. Found {len(df)} participants."
            
        except Exception as e:
            return False, f"Error reading CSV file: {str(e)}"
    
    def process_csv(self, file_path):
        """Process CSV file and return participant data"""
        try:
            # First validate the file
            is_valid, message = self.validate_csv_structure(file_path)
            if not is_valid:
                return None, message
            
            # Read and process the CSV
            df = pd.read_csv(file_path)
            df.columns = df.columns.str.lower().str.strip()
            
            # Clean and prepare data
            participants = []
            for index, row in df.iterrows():
                participant = {
                    'name': str(row['name']).strip(),
                    'email': str(row['email']).strip().lower()
                }
                participants.append(participant)
            
            # Remove duplicates based on email
            unique_participants = []
            seen_emails = set()
            
            for participant in participants:
                if participant['email'] not in seen_emails:
                    unique_participants.append(participant)
                    seen_emails.add(participant['email'])
            
            return unique_participants, f"Successfully processed {len(unique_participants)} unique participants"
            
        except Exception as e:
            return None, f"Error processing CSV file: {str(e)}"
    
    def generate_sample_csv(self, file_path):
        """Generate a sample CSV file for reference"""
        sample_data = {
            'name': ['John Doe', 'Jane Smith', 'Alice Johnson', 'Bob Wilson'],
            'email': ['john.doe@example.com', 'jane.smith@example.com', 'alice.johnson@example.com', 'bob.wilson@example.com']
        }
        
        df = pd.DataFrame(sample_data)
        df.to_csv(file_path, index=False)
        return file_path
