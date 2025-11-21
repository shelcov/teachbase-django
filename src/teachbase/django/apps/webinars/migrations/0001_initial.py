from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Webinar',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(db_index=True, max_length=1000, verbose_name='Name')),
                ('description', models.TextField(blank=True, null=True, verbose_name='Description')),
                ('icon_url', models.URLField(max_length=1024, verbose_name='Icon url')),
                ('bg_url', models.URLField(max_length=1024, verbose_name='Background url')),
                ('password', models.CharField(blank=True, max_length=127, null=True, verbose_name='Password')),
                ('state', models.CharField(choices=[('waiting', 'waiting'), ('started', 'started'), ('failure', 'failure'), ('finished', 'finished'), ('completed', 'completed'), ('overdue', 'overdue')], max_length=32, verbose_name='State')),
                ('provider', models.CharField(choices=[('zoom', 'zoom'), ('webinar_ru', 'webinar_ru'), ('clickmeeting', 'clickmeeting'), ('trueconf', 'trueconf'), ('ms_teams', 'ms_teams')], max_length=32, verbose_name='Provider')),
                ('access_type', models.CharField(choices=[('open', 'open'), ('privy', 'privy'), ('authorized', 'authorized')], max_length=32, verbose_name='Access type')),
                ('frequency', models.CharField(choices=[('one_time', 'one_time'), ('permanent', 'permanent'), ('recurring', 'recurring')], max_length=32, verbose_name='Webinar frequency')),
                ('duration', models.IntegerField(verbose_name='Duration')),
                ('room_pin', models.IntegerField(blank=True, null=True, verbose_name='Room pin')),
                ('started_at', models.DateTimeField(blank=True, null=True, verbose_name='Started at')),
                ('finished_at', models.DateTimeField(blank=True, null=True, verbose_name='Finished at')),
                ('time_zone', models.CharField(blank=True, max_length=32, null=True, verbose_name='Time Zone')),
                ('external_id', models.CharField(blank=True, max_length=512, null=True, verbose_name='External ID')),
                ('tb_id', models.IntegerField(editable=False, unique=True, verbose_name='Teachbase ID')),
                ('tb_deleted', models.BooleanField(db_index=True, default=False, editable=False, verbose_name='Deleted from Teachbase')),
                ('tb_metadata', models.JSONField(default=dict, editable=False, verbose_name='Teachbase metadata')),
            ],
            options={
                'verbose_name': 'Webinar',
                'verbose_name_plural': 'Webinars',
                'abstract': False,
            },
        ),
        migrations.CreateModel(
            name='WebinarUserStat',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('joined_at', models.DateTimeField(blank=True, null=True, verbose_name='Joined at')),
                ('leaved_at', models.DateTimeField(blank=True, null=True, verbose_name='Leaved at')),
                ('time_spent', models.PositiveIntegerField(blank=True, null=True, verbose_name='Time spent')),
                ('attended', models.BooleanField(default=False, verbose_name='Attended')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='webinar_user_stats', related_query_name='webinar_user_stat', to=settings.AUTH_USER_MODEL, verbose_name='User')),
                ('webinar', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='webinar_user_stats', related_query_name='webinar_user_stat', to='webinars.webinar', verbose_name='Webinar')),
            ],
            options={
                'verbose_name': 'Aggregated webinar user stat',
                'verbose_name_plural': 'Aggregated webinar users stats',
                'abstract': False,
            },
        ),
        migrations.CreateModel(
            name='WebinarPersonalLink',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('join_url', models.URLField(max_length=1024, verbose_name='Join URL')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='webinar_links', related_query_name='webinar_link', to=settings.AUTH_USER_MODEL, verbose_name='User')),
                ('webinar', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='+', to='webinars.webinar', verbose_name='Webinar')),
            ],
            options={
                'verbose_name': 'Webinar personal link',
                'verbose_name_plural': 'Webinar personal links',
                'abstract': False,
            },
        ),
        migrations.CreateModel(
            name='WebinarParticipant',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('role', models.CharField(choices=[('1', 'listener'), ('2', 'presenter')], max_length=32, verbose_name='Role')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='+', to=settings.AUTH_USER_MODEL, verbose_name='User')),
                ('webinar', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='participants', related_query_name='participant', to='webinars.webinar', verbose_name='Webinar')),
            ],
            options={
                'verbose_name': 'Webinar participant',
                'verbose_name_plural': 'Webinar participants',
                'abstract': False,
            },
        ),
    ]
