from django.db import migrations, models
import django.db.models.expressions


class Migration(migrations.Migration):

    dependencies = [
        ('courses', '0002_alter_courseentity_tb_id'),
    ]

    operations = [
        migrations.AddConstraint(
            model_name='courseentity',
            constraint=models.UniqueConstraint(django.db.models.expressions.F('tb_id'), django.db.models.expressions.F('type'), condition=models.Q(('tb_deleted', False)), name='courses_courseentity_tb_id_type_uniq'),
        ),
    ]
