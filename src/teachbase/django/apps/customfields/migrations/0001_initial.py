from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='CustomField',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=255, verbose_name='Name')),
                ('type', models.CharField(choices=[('string', 'string'), ('number', 'number'), ('date', 'date')], max_length=32, verbose_name='Type')),
                ('position', models.PositiveIntegerField(verbose_name='Position')),
                ('visible', models.BooleanField(default=True, verbose_name='Visible')),
                ('editable', models.BooleanField(default=True, verbose_name='Editable')),
                ('tb_id', models.IntegerField(blank=True, editable=False, null=True, unique=True, verbose_name='Teachbase ID')),
                ('tb_deleted', models.BooleanField(db_index=True, default=False, editable=False, verbose_name='Deleted from Teachbase')),
            ],
            options={
                'verbose_name': 'Custom field',
                'verbose_name_plural': 'Custom fields',
                'abstract': False,
            },
        ),
    ]
