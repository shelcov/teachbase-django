from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('customfields', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='UserCustomField',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('raw_value', models.JSONField(null=True, verbose_name='value')),
                ('custom_field', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='+', to='customfields.customfield', verbose_name='Custom field')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='+', to=settings.AUTH_USER_MODEL, verbose_name='User')),
            ],
            options={
                'verbose_name': 'User custom field',
                'verbose_name_plural': 'User custom fields',
                'abstract': False,
                'unique_together': {('user', 'custom_field')},
            },
        ),
    ]
