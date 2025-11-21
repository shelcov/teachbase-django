from django.db import migrations, models
import django.db.models.expressions


class Migration(migrations.Migration):

    dependencies = [
        ('courses', '0003_courseentity_courses_courseentity_tb_id_type_uniq'),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name='courseentity',
            name='courses_courseentity_tb_id_type_uniq',
        ),
        migrations.AddConstraint(
            model_name='courseentity',
            constraint=models.UniqueConstraint(django.db.models.expressions.F('tb_id'), django.db.models.expressions.F('type'), name='courses_courseentity_tb_id_type_uniq'),
        ),
    ]
