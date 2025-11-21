from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('webinars', '0001_initial'),
        ('offlineevents', '0002_alter_offlineeventparticipant_options_and_more'),
        ('eduprograms', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='eduprogramsessionitem',
            name='offline_event',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='+', to='offlineevents.offlineevent', verbose_name='OfflineEvent'),
        ),
        migrations.AddField(
            model_name='eduprogramsessionitem',
            name='webinar',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='+', to='webinars.webinar', verbose_name='Webinar'),
        ),
    ]
