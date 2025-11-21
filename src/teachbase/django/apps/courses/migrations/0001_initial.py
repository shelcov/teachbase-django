from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Course',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(db_index=True, max_length=255, verbose_name='Name')),
                ('description', models.TextField(blank=True, null=True, verbose_name='Description')),
                ('thumb_image', models.ImageField(blank=True, upload_to='', verbose_name='Thumb image')),
                ('cover_image', models.ImageField(blank=True, upload_to='', verbose_name='Cover image')),
                ('total_score', models.PositiveIntegerField(verbose_name='Total score')),
                ('total_tasks', models.PositiveIntegerField(verbose_name='Total tasks')),
                ('duration', models.PositiveIntegerField(blank=True, null=True, verbose_name='Duration')),
                ('created_at', models.DateTimeField(editable=False, verbose_name='Created at')),
                ('updated_at', models.DateTimeField(editable=False, verbose_name='Updated at')),
                ('tb_id', models.IntegerField(editable=False, unique=True, verbose_name='Teachbase ID')),
                ('tb_deleted', models.BooleanField(db_index=True, default=False, editable=False, verbose_name='Deleted from Teachbase')),
                ('tb_metadata', models.JSONField(default=dict, editable=False, verbose_name='Teachbase metadata')),
            ],
            options={
                'verbose_name': 'Course',
                'verbose_name_plural': 'Courses',
                'abstract': False,
            },
        ),
        migrations.CreateModel(
            name='CourseSession',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(db_index=True, max_length=255, verbose_name='Name')),
                ('started_at', models.DateTimeField(blank=True, null=True, verbose_name='Started at')),
                ('finished_at', models.DateTimeField(blank=True, null=True, verbose_name='Finished at')),
                ('access_type', models.CharField(choices=[('open', 'open'), ('privy', 'privy'), ('authorized', 'authorized')], max_length=32, verbose_name='Access type')),
                ('infinitely', models.BooleanField(verbose_name='Infinitely')),
                ('period', models.IntegerField(blank=True, null=True, verbose_name='Period')),
                ('navigation', models.CharField(blank=True, choices=[('free', 'free'), ('sequential', 'sequential'), ('interval', 'interval')], max_length=32, null=True, verbose_name='Navigation')),
                ('finished', models.BooleanField(verbose_name='Finished')),
                ('deadline_type', models.CharField(choices=[('hard', 'hard'), ('soft', 'soft')], max_length=32, verbose_name='Deadline type')),
                ('deadline_soon', models.BooleanField(verbose_name='Deadline is coming soon')),
                ('apply_url', models.URLField(verbose_name='Apply URL')),
                ('tb_id', models.IntegerField(editable=False, unique=True, verbose_name='Teachbase ID')),
                ('tb_deleted', models.BooleanField(db_index=True, default=False, editable=False, verbose_name='Deleted from Teachbase')),
                ('course', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sessions', related_query_name='session', to='courses.course', verbose_name='Course')),
            ],
            options={
                'verbose_name': 'Course session',
                'verbose_name_plural': 'Course sessions',
                'abstract': False,
            },
        ),
        migrations.CreateModel(
            name='CourseSection',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('position', models.PositiveIntegerField(verbose_name='Position')),
                ('name', models.CharField(db_index=True, max_length=255, verbose_name='Name')),
                ('draft', models.BooleanField(verbose_name='Draft')),
                ('tb_id', models.IntegerField(editable=False, unique=True, verbose_name='Teachbase ID')),
                ('tb_deleted', models.BooleanField(db_index=True, default=False, editable=False, verbose_name='Deleted from Teachbase')),
                ('course', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sections', related_query_name='section', to='courses.course', verbose_name='Course')),
            ],
            options={
                'verbose_name': 'Course section',
                'verbose_name_plural': 'Course sections',
                'ordering': ['course', 'position'],
                'abstract': False,
            },
        ),
        migrations.CreateModel(
            name='CourseEntity',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('position', models.PositiveIntegerField(verbose_name='Position')),
                ('name', models.CharField(db_index=True, max_length=255, verbose_name='Name')),
                ('type', models.CharField(choices=[('material', 'material'), ('quiz', 'quiz'), ('task', 'task'), ('scorm', 'SCORM'), ('poll', 'poll')], max_length=32, verbose_name='Entity type')),
                ('tb_id', models.IntegerField(editable=False, unique=True, verbose_name='Teachbase ID')),
                ('tb_deleted', models.BooleanField(db_index=True, default=False, editable=False, verbose_name='Deleted from Teachbase')),
                ('section', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='entities', related_query_name='entity', to='courses.coursesection', verbose_name='Course section')),
            ],
            options={
                'verbose_name': 'Course entity',
                'verbose_name_plural': 'Course entities',
                'ordering': ['section', 'position'],
                'abstract': False,
            },
        ),
    ]
