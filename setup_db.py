"""
Run this script after applying migrations to:
1. Clear old records before 2026
2. Insert new 2026 sample data
3. Create admin and demo customer accounts
"""
import os, sys, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'balajiopticals.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth.models import User
from opticalcrm.models import *

print("=== Setting up database ===")

# ---- Clear old records ----
print("Clearing old data...")
purchase_details.objects.all().delete()
barcode_list.objects.all().delete()
inventory.objects.all().delete()
frame.objects.filter().delete()
glass.objects.filter().delete()
goggles.objects.filter().delete()
try:
    contact_lens.objects.all().delete()
    lens_solution.objects.all().delete()
    customer_order.objects.all().delete()
    customer_order_item.objects.all().delete()
    customer_prescription.objects.all().delete()
    customer_notification.objects.all().delete()
except Exception as e:
    print(f"  (new models not yet migrated: {e})")
print("Old data cleared.")

# ---- Create superuser ----
if not User.objects.filter(username='admin').exists():
    u = User.objects.create_superuser('admin','admin@balajiopticals.com','admin@123')
    u.is_staff = True; u.save()
    print("Admin created: username=admin  password=admin@123")
else:
    print("Admin already exists")

# ---- New Frames (2026) ----
print("Adding frames...")
frames_data = [
    ('FRM01','Ray-Ban Classic Wayfarer','Ray-Ban','Male','Black',54,'Plastic','Wayfarer',2800,4500),
    ('FRM02','Ray-Ban Aviator','Ray-Ban','Male','Silver',58,'Metal','Aviator',3200,5200),
    ('FRM03','Titan Rimless Elegance','Titan','Female','Gold',52,'Metal','Rimless',1800,3200),
    ('FRM04','Lenskart Air Classic','Lenskart','Male','Gunmetal',55,'Metal','Rectangle',1200,2200),
    ('FRM05','Vogue Butterfly Frame','Vogue','Female','Rose Gold',50,'Metal','Butterfly',2200,3800),
    ('FRM06','Peter Jones Cat Eye','Peter Jones','Female','Tortoise',51,'Acetate','Cat Eye',1600,2900),
    ('FRM07','John Jacobs Oval','John Jacobs','Other','Crystal',53,'Acetate','Oval',1400,2600),
    ('FRM08','Fastrack Sports Frame','Fastrack','Male','Blue',56,'TR-90','Rectangle',900,1800),
    ('FRM09','Titan Octagon Bold','Titan','Male','Brown',57,'Acetate','Octagon',2000,3600),
    ('FRM10','Lenskart Kids Fun','Lenskart','Other','Red',44,'Plastic','Rectangle',600,1200),
]
for d in frames_data:
    frame.objects.create(product_code=d[0],frame_name=d[1],company_name=d[2],
                         gender=d[3],color=d[4],size=d[5],material=d[6],
                         shape=d[7],purchase_price=d[8],retail_price=d[9])
print(f"  {len(frames_data)} frames added")

# ---- New Glasses/Lenses ----
print("Adding glasses...")
glasses_data = [
    ('GL001','CR-39 Single Vision','Essilor','Anti-Reflection','Clear','CR-39','1.50',800,1600,'GL001BC'),
    ('GL002','Polycarbonate SV','Hoya','AR + Scratch','Clear','Polycarbonate','1.59',1000,2000,'GL002BC'),
    ('GL003','Hi-Index Thin Lens','Zeiss','Blue-Cut AR','Clear','Hi-Index','1.67',1800,3500,'GL003BC'),
    ('GL004','Bifocal D-Seg Lens','Essilor','AR','Clear','CR-39','1.50',1200,2400,'GL004BC'),
    ('GL005','Progressive Lens','Hoya','Premium AR','Clear','Hi-Index','1.60',3000,6000,'GL005BC'),
    ('GL006','Tinted Sun Lens','Rodenstock','UV400','Brown','Nylon','1.50',900,1800,'GL006BC'),
    ('GL007','Photochromic Lens','Transitions','AR','Photochromic','CR-39','1.50',1500,3000,'GL007BC'),
    ('GL008','Blue-Cut Lens','Lensxpert','Blue Filter','Clear','CR-39','1.56',700,1400,'GL008BC'),
]
for d in glasses_data:
    glass.objects.create(product_code=d[0],glass_details=d[1],company_name=d[2],
                         coting=d[3],color=d[4],material=d[5],index=d[6],
                         purchase_price=d[7],retail_price=d[8],barcode=d[9])
print(f"  {len(glasses_data)} glasses added")

# ---- New Goggles ----
print("Adding goggles...")
goggles_data = [
    ('GOG01','Ray-Ban','Black',62,'Aviator','Male','Acetate',3000,5500),
    ('GOG02','Oakley Holbrook','Brown',60,'Wrap','Male','O-Matter',4000,7500),
    ('GOG03','Fastrack','Grey',58,'Wayfarer','Male','Plastic',700,1400),
    ('GOG04','Vogue','Pink',56,'Butterfly','Female','Plastic',1200,2200),
    ('GOG05','Titan Raga','Gold',55,'Oval','Female','Metal',1500,2800),
    ('GOG06','Carrera','Blue',61,'Sports','Male','TR-90',2500,4800),
]
for d in goggles_data:
    goggles.objects.create(product_code=d[0],company_name=d[1],color=d[2],
                           size=d[3],type=d[4],gender=d[5],material=d[6],
                           purchase_price=d[7],retail_price=d[8])
print(f"  {len(goggles_data)} goggles added")

# ---- Contact Lenses ----
print("Adding contact lenses...")
cl_data = [
    ('CL001','Acuvue Oasys','Daily','Clear','1 day','-6.00 to +6.00',350,650,30),
    ('CL002','Bausch & Lomb SofLens','Monthly','Clear','30 days','-12.00 to +6.00',500,950,6),
    ('CL003','Alcon Air Optix','Monthly','Clear','30 days','-10.00 to +6.00',600,1100,6),
    ('CL004','Acuvue Define','Daily','Hazel','1 day','Plano',400,750,30),
    ('CL005','FreshLook Colors','Monthly','Blue','30 days','Plano',700,1300,3),
    ('CL006','Bausch & Lomb ULTRA','Monthly','Clear','30 days','-9.00 to +6.00',800,1500,3),
    ('CL007','CooperVision Biofinity','Monthly','Clear','30 days','-12.00 to +8.00',700,1300,3),
]
for i, d in enumerate(cl_data):
    contact_lens.objects.create(
        product_code=d[0], brand=d[1], lens_type=d[2], color=d[3],
        duration=d[4], power_range=d[5], purchase_price=d[6],
        retail_price=d[7], stock=d[8]
    )
print(f"  {len(cl_data)} contact lenses added")

# ---- Lens Solutions ----
print("Adding lens solutions...")
sol_data = [
    ('SL001','Bausch & Lomb ReNu','360','Multi-Purpose',250,480,20),
    ('SL002','Alcon Opti-Free','355','Multi-Purpose',280,520,15),
    ('SL003','AMO Complete','360','Multi-Purpose',230,440,18),
    ('SL004','Bausch & Lomb Sensitive','240','Sensitive Formula',300,580,12),
    ('SL005','I-Care Saline','500','Saline',120,220,25),
]
for d in sol_data:
    lens_solution.objects.create(
        product_code=d[0], brand=d[1], volume_ml=int(d[2]),
        solution_type=d[3], purchase_price=d[4], retail_price=d[5], stock=d[6]
    )
print(f"  {len(sol_data)} lens solutions added")

# ---- Inventory entries ----
print("Adding inventory...")
for f in frame.objects.all():
    inventory.objects.get_or_create(
        product_code=f.product_code,
        defaults={'product':'Frame','description':f.frame_name,'available_stock':10}
    )
for g in goggles.objects.all():
    inventory.objects.get_or_create(
        product_code=g.product_code,
        defaults={'product':'Goggles','description':g.company_name,'available_stock':8}
    )
print("  Inventory created")

# ---- Demo Customer ----
print("Creating demo customer...")
if not User.objects.filter(username='customer@demo.com').exists():
    cu = User.objects.create_user('customer@demo.com','customer@demo.com','customer@123',
                                  first_name='Raj',last_name='Sharma')
    cu.save()
    cust = customer_details.objects.create(
        first_name='Raj', middle_name='', last_name='Sharma',
        mobileno='9876543210', email_id='customer@demo.com',
        address='123 MG Road', city='Pune', state='Maharashtra',
        user_account=cu.id
    )
    print(f"  Demo customer: email=customer@demo.com  password=customer@123")
else:
    print("  Demo customer already exists")

print("\n=== Setup complete! ===")
print("Run: python manage.py runserver")
print("Admin:    http://127.0.0.1:8000/login   (admin / admin@123)")
print("Customer: http://127.0.0.1:8000/customer/login   (customer@demo.com / customer@123)")
