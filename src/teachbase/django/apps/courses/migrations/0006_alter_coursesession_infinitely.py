from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('courses', '0005_alter_coursesession_apply_url'),
    ]

    operations = [
        migrations.AlterField(
            model_name='coursesession',
            name='infinitely',
            field=models.BooleanField(null=True, verbose_name='Infinitely'),
        ),
    ]
