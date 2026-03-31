from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('localization', '0009_alter_city_options_state_alter_city_unique_together_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='localizedpromotion',
            name='discount_percentage',
            field=models.DecimalField(
                blank=True,
                decimal_places=2,
                help_text='Discount percentage to apply at checkout (e.g., 20.00 for 20% off)',
                max_digits=5,
                null=True,
            ),
        ),
    ]
