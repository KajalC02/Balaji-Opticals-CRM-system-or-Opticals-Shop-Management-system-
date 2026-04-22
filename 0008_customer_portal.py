from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('opticalcrm', '0007_glass_barcode'),
    ]

    operations = [
        migrations.AddField(
            model_name='customer_details',
            name='user_account',
            field=models.IntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='frame',
            name='image',
            field=models.CharField(blank=True, max_length=300, null=True),
        ),
        migrations.AddField(
            model_name='glass',
            name='image',
            field=models.CharField(blank=True, max_length=300, null=True),
        ),
        migrations.AddField(
            model_name='goggles',
            name='image',
            field=models.CharField(blank=True, max_length=300, null=True),
        ),
        migrations.CreateModel(
            name='contact_lens',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('product_name', models.CharField(default='Contact Lens', max_length=100)),
                ('product_code', models.CharField(max_length=5)),
                ('brand', models.CharField(max_length=100)),
                ('lens_type', models.CharField(max_length=100)),
                ('color', models.CharField(blank=True, max_length=100, null=True)),
                ('duration', models.CharField(blank=True, max_length=100, null=True)),
                ('power_range', models.CharField(blank=True, max_length=100, null=True)),
                ('purchase_price', models.IntegerField(blank=True, null=True)),
                ('retail_price', models.IntegerField(blank=True, null=True)),
                ('stock', models.IntegerField(default=0)),
                ('description', models.CharField(blank=True, max_length=300, null=True)),
            ],
        ),
        migrations.CreateModel(
            name='lens_solution',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('product_name', models.CharField(default='Lens Solution', max_length=100)),
                ('product_code', models.CharField(max_length=5)),
                ('brand', models.CharField(max_length=100)),
                ('volume_ml', models.IntegerField(blank=True, null=True)),
                ('solution_type', models.CharField(blank=True, max_length=100, null=True)),
                ('purchase_price', models.IntegerField(blank=True, null=True)),
                ('retail_price', models.IntegerField(blank=True, null=True)),
                ('stock', models.IntegerField(default=0)),
                ('description', models.CharField(blank=True, max_length=300, null=True)),
            ],
        ),
        migrations.CreateModel(
            name='customer_order',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('customer_id', models.IntegerField()),
                ('customer_name', models.CharField(max_length=200)),
                ('order_date', models.DateTimeField(auto_now_add=True)),
                ('total_amount', models.IntegerField(default=0)),
                ('status', models.CharField(choices=[('pending', 'Pending'), ('confirmed', 'Confirmed'), ('processing', 'Processing'), ('ready', 'Ready for Pickup'), ('delivered', 'Delivered'), ('cancelled', 'Cancelled')], default='pending', max_length=20)),
                ('payment_status', models.CharField(choices=[('unpaid', 'Unpaid'), ('paid', 'Paid'), ('partial', 'Partial')], default='unpaid', max_length=20)),
                ('payment_method', models.CharField(blank=True, max_length=50, null=True)),
                ('notes', models.TextField(blank=True, null=True)),
                ('notification_sent', models.BooleanField(default=False)),
            ],
        ),
        migrations.CreateModel(
            name='customer_order_item',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('order_id', models.IntegerField()),
                ('product_type', models.CharField(max_length=50)),
                ('product_id', models.IntegerField()),
                ('product_name', models.CharField(max_length=200)),
                ('quantity', models.IntegerField(default=1)),
                ('price', models.IntegerField()),
            ],
        ),
        migrations.CreateModel(
            name='customer_prescription',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('customer_id', models.IntegerField()),
                ('date', models.DateField(auto_now_add=True)),
                ('RDSPH', models.CharField(max_length=10)),
                ('RDCYL', models.CharField(max_length=10)),
                ('RDAXIS', models.CharField(max_length=10)),
                ('RADD', models.CharField(blank=True, max_length=10, null=True)),
                ('LDSPH', models.CharField(max_length=10)),
                ('LDCYL', models.CharField(max_length=10)),
                ('LDAXIS', models.CharField(max_length=10)),
                ('LADD', models.CharField(blank=True, max_length=10, null=True)),
                ('notes', models.TextField(blank=True, null=True)),
            ],
        ),
        migrations.CreateModel(
            name='customer_notification',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('customer_id', models.IntegerField()),
                ('message', models.CharField(max_length=500)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('is_read', models.BooleanField(default=False)),
                ('notification_type', models.CharField(default='order', max_length=50)),
            ],
        ),
    ]
