import re
from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _


class CustomPasswordValidator:
    """
    Password rules:
    - Minimum 8 characters
    - At least 1 uppercase letter
    - At least 1 lowercase letter
    - At least 1 number
    - At least 1 special character (@)
    """

    def validate(self, password, user=None):
        pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@])[A-Za-z\d@]{8,}$'
        if not re.match(pattern, password):
            raise ValidationError(
                _(
                    "Password must be at least 8 characters long, "
                    "contain at least 1 uppercase letter (A-Z), "
                    "1 lowercase letter (a-z), "
                    "1 number (0-9), "
                    "and 1 special character (@)."
                ),
                code='password_invalid_format',
            )

    def get_help_text(self):
        return _(
            "Your password must contain at least 8 characters, "
            "1 uppercase letter (A-Z), "
            "1 lowercase letter (a-z), "
            "1 number (0-9), "
            "and 1 special character (@)."
        )




def validate_phone(phone):
    if not phone.isdigit():
        raise ValidationError(
            'Please enter only numbers.'
        )
    if not re.fullmatch(r'[6-9]\d{9}', phone):
        raise ValidationError(
            'Enter a valid 10-digit phone number starting with 6, 7, 8 or 9.'
        )
    if re.search(r'(\d)\1{3}', phone):
        raise ValidationError(
            'Phone number can not caontain the same digit 4 times continuously.'
        )


def validate_city(city):
    if city != city.strip():
        raise ValidationError("City should not contain leading or trailing spaces.")
    
    if re.search(r'\d', city):
        raise ValidationError("Please enter characters only.")

    if not re.fullmatch(r'[A-Za-z]+( [A-Za-z]+)*', city):
        raise ValidationError("City should contain only alphabetical characters.")


def validate_name(name, field_name="Name"):
    if name != name.strip():
        raise ValidationError(
            f"{field_name} should not contain leading or trailing spaces."
        )

    if re.search(r'\s{2,}', name):
        raise ValidationError(
            f"{field_name} should not contain multiple spaces."
        )
    
    if re.search(r'\d', name):
        raise ValidationError(
            f"Please enter characters only."
        )

    if not re.fullmatch(r'[A-Za-z]+( [A-Za-z]+)*', name):
        raise ValidationError(
            f"{field_name} should contain only alphabetical characters."
        )


def validate_address(address):
    
    if re.search(r' {3,}', address):
        raise ValidationError("Address should not contain excessive consecutive spaces.")


def validate_pin_code(pin_code):
    regex = r'^[1-9][0-9]{2}\s?[0-9]{3}$'
    if not re.match(regex, pin_code):
        raise ValidationError(
            "Enter a valid Indian Pin Code (e.g. 302001 )"
        )
def validate_row(row, row_num):
    errors = []

    if not re.fullmatch(r'[A-Za-z ]+', row['first_name']):
        errors.append(f"Row {row_num}: First name must contain only characters")

    if not re.fullmatch(r'[A-Za-z ]+', row['last_name']):
        errors.append(f"Row {row_num}: Last name must contain only characters")

    if not re.fullmatch(r'[6-9]\d{9}', row['phone']):
        errors.append(f"Row {row_num}: Phone must be 10 digits and start with 6/7/8/9")

    if not re.fullmatch(r'^[^\s@]+@[^\s@]+\.[^\s@]+$', row['email']):
        errors.append(f"Row {row_num}: Email address is invalid")

    if not re.fullmatch(r'^[1-9][0-9]{2}\s?[0-9]{3}$', row['pin_code']):
        errors.append(f"Row {row_num}: Pin code is invalid")

    return errors