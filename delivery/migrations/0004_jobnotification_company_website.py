from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('delivery', '0003_jobapplication'),
    ]

    operations = [
        migrations.AddField(
            model_name='jobnotification',
            name='company_website',
            field=models.URLField(blank=True, default='', max_length=500),
        ),
    ]
