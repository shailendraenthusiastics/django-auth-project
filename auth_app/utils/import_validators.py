import re
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

def validate_row(row, index):
    errors = []

    def add_err(field, msg):
        errors.append(f"Row {index}: {field} {msg}")

    # username
    if not row.get('username'):
        add_err('username', 'is required')
    
    if row.get('first_name') and not row['first_name'].isalpha():
        add_err('first_name', 'must contain only letters')
    if row.get('last_name') and not row['last_name'].isalpha():
        add_err('last_name', 'must contain only letters')
    
    try:
        validate_email(row.get('email', ''))
    except ValidationError:
        add_err('email', 'is not valid')
    
    phone = row.get('phone', '')
    if not re.fullmatch(r'[6-9]\d{9}', phone):
        add_err('phone', 'must be 10 digits starting with 6/7/8/9')
    elif re.search(r'(\d)\1{3}', phone):
        add_err('phone', 'must not contain four identical consecutive digits (e.g., 9999)')
    
    if row.get('gender', '').lower() not in ['male', 'female', 'other']:
        add_err('gender', 'must be Male/Female/Other')
    
    if not re.fullmatch(r'\d{6}', row.get('pin_code', '')):
        add_err('pin_code', 'must be 6 digits')
    
    if not row.get('city'):
        add_err('city', 'is required')
    if not row.get('state'):
        add_err('state', 'is required')
    
    if not row.get('hobbies'):
        add_err('hobbies', 'is required')

    return errors