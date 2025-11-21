from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('offlineevents', '0001_initial'),
    ]

    operations = [
        migrations.AlterModelOptions(
            name='offlineeventparticipant',
            options={'verbose_name': 'Offline event participant', 'verbose_name_plural': 'Offline event participants'},
        ),
        migrations.AlterModelOptions(
            name='offlineeventstat',
            options={'verbose_name': 'Offline event stat', 'verbose_name_plural': 'Offline events stats'},
        ),
    ]
