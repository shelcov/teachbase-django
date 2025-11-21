from django.db import migrations, models
import django.db.models.deletion
import django.db.models.expressions
import django.db.models.functions.text


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='LabelGroup',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=255, verbose_name='Name')),
                ('created_at', models.DateTimeField(blank=True, editable=False, null=True, verbose_name='Created at')),
                ('updated_at', models.DateTimeField(blank=True, editable=False, null=True, verbose_name='Updated at')),
                ('tb_id', models.IntegerField(blank=True, editable=False, null=True, unique=True, verbose_name='Teachbase ID')),
                ('tb_deleted', models.BooleanField(db_index=True, default=False, editable=False, verbose_name='Deleted from Teachbase')),
            ],
            options={
                'verbose_name': 'Group',
                'verbose_name_plural': 'Groups',
                'abstract': False,
            },
        ),
        migrations.CreateModel(
            name='Label',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(db_index=True, max_length=255, verbose_name='Name')),
                ('created_at', models.DateTimeField(blank=True, editable=False, null=True, verbose_name='Created at')),
                ('updated_at', models.DateTimeField(blank=True, editable=False, null=True, verbose_name='Updated at')),
                ('tb_id', models.IntegerField(blank=True, editable=False, null=True, unique=True, verbose_name='Teachbase ID')),
                ('tb_deleted', models.BooleanField(db_index=True, default=False, editable=False, verbose_name='Deleted from Teachbase')),
                ('group', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='labels', related_query_name='label', to='labels.labelgroup', verbose_name='Group')),
            ],
            options={
                'verbose_name': 'Subgroup',
                'verbose_name_plural': 'Subgroups',
                'ordering': ['group', 'name'],
                'abstract': False,
            },
        ),
        migrations.AddConstraint(
            model_name='label',
            constraint=models.UniqueConstraint(django.db.models.expressions.F('group'), django.db.models.functions.text.Lower('name'), condition=models.Q(('tb_deleted', False)), name='labels_label_group_name_uniq'),
        ),
    ]
