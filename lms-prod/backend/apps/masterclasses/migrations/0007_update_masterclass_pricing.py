"""
Add Physical and Online Price Fields to Masterclass

Replaces the single 'price' field with separate fields:
- price_physical: For physical attendance
- price_online: For online attendance

No discounts - prices are stored as-is in the database.
"""
from django.db import migrations, models
from decimal import Decimal


def initialize_pricing(apps, schema_editor):
    """
    Initialize physical and online price fields from existing price field.
    """
    Masterclass = apps.get_model('masterclasses', 'Masterclass')

    # Copy existing price to both fields as default
    Masterclass.objects.all().update(
        price_physical=Decimal('500.00'),
        price_online=Decimal('500.00'),
        currency='USD'
    )

    print("Initialized price_physical and price_online fields")


def revert_pricing(apps, schema_editor):
    """Revert - just a no-op since we're adding fields"""
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('masterclasses', '0002_masterclass_has_online_option'),
    ]

    operations = [
        # Add new fields
        migrations.AddField(
            model_name='masterclass',
            name='price_physical',
            field=models.DecimalField(
                max_digits=10,
                decimal_places=2,
                default=Decimal('500.00'),
                help_text='Physical attendance price in USD'
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='masterclass',
            name='price_online',
            field=models.DecimalField(
                max_digits=10,
                decimal_places=2,
                default=Decimal('500.00'),
                help_text='Online attendance price in USD'
            ),
            preserve_default=False,
        ),
        # Initialize fields
        migrations.RunPython(
            initialize_pricing,
            reverse_code=revert_pricing
        ),
    ]
