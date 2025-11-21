from django.db import migrations, models
import django.db.models.expressions


class Migration(migrations.Migration):

    dependencies = [
        ('coursestats', '0001_initial'),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name='usercourseentitystat',
            name='coursestats_usercourseentitystat_tb_id_type_uniq',
        ),
        migrations.AddConstraint(
            model_name='usercourseentitystat',
            constraint=models.UniqueConstraint(django.db.models.expressions.F('tb_id'), django.db.models.expressions.F('type'), name='coursestats_usercourseentitystat_tb_id_type_uniq'),
        ),
    ]
