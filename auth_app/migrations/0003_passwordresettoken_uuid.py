"""
Migration to update PasswordResetToken model to use UUID tokens
"""
from django.db import migrations, models
import uuid


class Migration(migrations.Migration):

    dependencies = [
        ('auth_app', '0002_add_profile_image'),
    ]

    operations = [
        migrations.AlterField(
            model_name='passwordresettoken',
            name='token',
            field=models.CharField(default=uuid.uuid4, max_length=100, unique=True),
        ),
    ]
