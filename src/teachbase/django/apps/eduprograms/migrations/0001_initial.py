from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('courses', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='EduProgram',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(db_index=True, max_length=255, verbose_name='Name')),
                ('archived', models.BooleanField(verbose_name='Archived')),
                ('success_score', models.PositiveIntegerField(verbose_name='Success score')),
                ('total_score', models.PositiveIntegerField(verbose_name='Total score')),
                ('icon_image', models.ImageField(blank=True, upload_to='', verbose_name='Icon image')),
                ('thumb_image', models.ImageField(blank=True, upload_to='', verbose_name='Thumb image')),
                ('bg_image', models.ImageField(blank=True, upload_to='', verbose_name='Background image')),
                ('created_at', models.DateTimeField(editable=False, verbose_name='Created at')),
                ('updated_at', models.DateTimeField(editable=False, verbose_name='Updated at')),
                ('tb_id', models.IntegerField(editable=False, unique=True, verbose_name='Teachbase ID')),
                ('tb_deleted', models.BooleanField(db_index=True, default=False, editable=False, verbose_name='Deleted from Teachbase')),
                ('tb_metadata', models.JSONField(default=dict, editable=False, verbose_name='Teachbase metadata')),
            ],
            options={
                'verbose_name': 'Program',
                'verbose_name_plural': 'Programs',
                'abstract': False,
            },
        ),
        migrations.CreateModel(
            name='EduProgramSession',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(db_index=True, max_length=255, verbose_name='Name')),
                ('started_at', models.DateTimeField(verbose_name='Started at')),
                ('finished_at', models.DateTimeField(blank=True, null=True, verbose_name='Finished at')),
                ('navigation', models.CharField(choices=[('free', 'free'), ('time_sequential', 'time sequential'), ('result_sequential', 'result sequential'), ('progress_sequential', 'progress sequential')], max_length=32, verbose_name='Navigation')),
                ('state', models.CharField(choices=[('planned', 'planned'), ('current', 'current'), ('archived', 'archived')], max_length=32, verbose_name='State')),
                ('access_type', models.CharField(choices=[('open', 'open'), ('privy', 'privy'), ('authorized', 'authorized')], max_length=32, verbose_name='Access type')),
                ('tb_id', models.IntegerField(editable=False, unique=True, verbose_name='Teachbase ID')),
                ('tb_deleted', models.BooleanField(db_index=True, default=False, editable=False, verbose_name='Deleted from Teachbase')),
                ('program', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sessions', related_query_name='session', to='eduprograms.eduprogram', verbose_name='Program')),
            ],
            options={
                'verbose_name': 'Program session',
                'verbose_name_plural': 'Program sessions',
                'abstract': False,
            },
        ),
        migrations.CreateModel(
            name='EduProgramSessionItem',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('position', models.PositiveIntegerField(verbose_name='Position')),
                ('name', models.CharField(db_index=True, max_length=255, verbose_name='Name')),
                ('type', models.CharField(choices=[('course', 'course'), ('webinar', 'webinar'), ('offline_event', 'offline event')], max_length=32, verbose_name='Item type')),
                ('tb_id', models.IntegerField(editable=False, unique=True, verbose_name='Teachbase ID')),
                ('tb_deleted', models.BooleanField(db_index=True, default=False, editable=False, verbose_name='Deleted from Teachbase')),
                ('course_session', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='+', to='courses.coursesession', verbose_name='Course session')),
                ('session', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='items', related_query_name='item', to='eduprograms.eduprogramsession', verbose_name='Program session')),
            ],
            options={
                'verbose_name': 'Program session item',
                'verbose_name_plural': 'Program session items',
                'ordering': ['session', 'position'],
                'abstract': False,
            },
        ),
        migrations.CreateModel(
            name='EduProgramItem',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('position', models.PositiveIntegerField(verbose_name='Position')),
                ('name', models.CharField(db_index=True, max_length=255, verbose_name='Name')),
                ('type', models.CharField(choices=[('course', 'course'), ('webinar', 'webinar'), ('offline_event', 'offline event')], max_length=32, verbose_name='Item type')),
                ('tb_id', models.IntegerField(editable=False, unique=True, verbose_name='Teachbase ID')),
                ('tb_deleted', models.BooleanField(db_index=True, default=False, editable=False, verbose_name='Deleted from Teachbase')),
                ('course', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='+', to='courses.course', verbose_name='Course')),
                ('program', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='items', related_query_name='item', to='eduprograms.eduprogram', verbose_name='Program')),
            ],
            options={
                'verbose_name': 'Program item',
                'verbose_name_plural': 'Program items',
                'ordering': ['program', 'position'],
                'abstract': False,
            },
        ),
    ]
