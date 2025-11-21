from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('courses', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Program',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(db_index=True, max_length=255, verbose_name='Name')),
                ('description', models.TextField(blank=True, null=True, verbose_name='Description')),
                ('started_at', models.DateTimeField(blank=True, null=True, verbose_name='Started at')),
                ('finished_at', models.DateTimeField(blank=True, null=True, verbose_name='Finished at')),
                ('infinitely', models.BooleanField(verbose_name='Infinitely')),
                ('navigation', models.CharField(choices=[('free', 'free'), ('sequential', 'sequential'), ('interval', 'interval')], max_length=32, verbose_name='Navigation')),
                ('program_navigation', models.CharField(choices=[('free', 'free'), ('sequential', 'sequential')], max_length=32, verbose_name='Program navigation')),
                ('finished', models.BooleanField(verbose_name='Finished')),
                ('cover_image', models.ImageField(blank=True, upload_to='', verbose_name='Cover image')),
                ('thumb_image', models.ImageField(blank=True, upload_to='', verbose_name='Thumb image')),
                ('bg_image', models.ImageField(blank=True, upload_to='', verbose_name='Background image')),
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
            name='ProgramSession',
            fields=[
                ('course_session', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, primary_key=True, related_name='program_session', serialize=False, to='courses.coursesession', verbose_name='Course session')),
                ('position', models.PositiveIntegerField(verbose_name='Position')),
                ('tb_deleted', models.BooleanField(db_index=True, default=False, editable=False, verbose_name='Deleted from Teachbase')),
                ('program', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sessions', related_query_name='session', to='programs.program', verbose_name='Program')),
            ],
            options={
                'verbose_name': 'Program session',
                'verbose_name_plural': 'Program sessions',
                'abstract': False,
            },
        ),
    ]
