from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.db.models.expressions


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('courses', '0003_courseentity_courses_courseentity_tb_id_type_uniq'),
    ]

    operations = [
        migrations.CreateModel(
            name='UserCourseSessionStat',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('completed', models.BooleanField(db_index=True, verbose_name='Is completed')),
                ('success', models.BooleanField(db_index=True, verbose_name='Is completed successfully')),
                ('time_spent', models.PositiveIntegerField(verbose_name='Time spent')),
                ('score', models.PositiveIntegerField(verbose_name='User score')),
                ('score_percent', models.PositiveIntegerField(verbose_name='Percentage of the maximum score')),
                ('progress', models.PositiveIntegerField(verbose_name='User progress')),
                ('progress_percent', models.PositiveIntegerField(verbose_name='Percentage of the maximum progress')),
                ('cert_file', models.FileField(blank=True, upload_to='', verbose_name='Certificate file')),
                ('last_activity', models.DateTimeField(blank=True, null=True, verbose_name='User’s last activity')),
                ('created_at', models.DateTimeField(editable=False, verbose_name='Created at')),
                ('updated_at', models.DateTimeField(editable=False, verbose_name='Updated at')),
                ('tb_id', models.IntegerField(editable=False, unique=True, verbose_name='Teachbase ID')),
                ('tb_deleted', models.BooleanField(db_index=True, default=False, editable=False, verbose_name='Deleted from Teachbase')),
                ('tb_metadata', models.JSONField(default=dict, editable=False, verbose_name='Teachbase metadata')),
                ('course_session', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='+', to='courses.coursesession', verbose_name='Course session')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='+', to=settings.AUTH_USER_MODEL, verbose_name='User')),
            ],
            options={
                'verbose_name': 'User course session stat',
                'verbose_name_plural': 'User course session stats',
                'abstract': False,
            },
        ),
        migrations.CreateModel(
            name='UserCourseEntityStat',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('type', models.CharField(choices=[('material', 'material'), ('quiz', 'quiz'), ('task', 'task'), ('scorm', 'SCORM'), ('poll', 'poll')], max_length=32, verbose_name='Entity type')),
                ('completed', models.BooleanField(db_index=True, verbose_name='Is completed')),
                ('success', models.BooleanField(db_index=True, null=True, verbose_name='Is completed successfully')),
                ('score', models.PositiveIntegerField(null=True, verbose_name='User score')),
                ('score_percent', models.PositiveIntegerField(null=True, verbose_name='Percentage of the maximum score')),
                ('effective', models.BooleanField(db_index=True, default=True, verbose_name='Is effective')),
                ('created_at', models.DateTimeField(editable=False, verbose_name='Created at')),
                ('updated_at', models.DateTimeField(editable=False, verbose_name='Updated at')),
                ('tb_id', models.IntegerField(db_index=True, editable=False, verbose_name='Teachbase ID')),
                ('tb_deleted', models.BooleanField(db_index=True, default=False, editable=False, verbose_name='Deleted from Teachbase')),
                ('course_entity', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='+', to='courses.courseentity', verbose_name='Course entity')),
                ('user_course_session_stat', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='+', to='coursestats.usercoursesessionstat', verbose_name='User course session stat')),
            ],
            options={
                'verbose_name': 'User course entity stat',
                'verbose_name_plural': 'User course entity stats',
                'abstract': False,
            },
        ),
        migrations.AddConstraint(
            model_name='usercourseentitystat',
            constraint=models.UniqueConstraint(django.db.models.expressions.F('tb_id'), django.db.models.expressions.F('type'), condition=models.Q(('tb_deleted', False)), name='coursestats_usercourseentitystat_tb_id_type_uniq'),
        ),
    ]
