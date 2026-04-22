from django.shortcuts import render,redirect,HttpResponseRedirect
from opticalcrm import models , forms
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.db.models import Q, Sum, Count
from django.contrib.auth import authenticate ,login,logout,update_session_auth_hash
from django.contrib.auth.forms import AuthenticationForm , PasswordChangeForm
from django.contrib.auth.models import auth, User
from django.template.loader import get_template
from django.utils import timezone
import io

try:
    from xhtml2pdf import pisa
except ImportError:
    pisa = None


# ====================================================
# ====================== Login =======================
# ====================================================
def index(request):
    return render(request,'index.html')
    
def sbologin(request):
    if request.method == "POST":
        fm=forms.LoginForm(request=request, data=request.POST)
        if fm.is_valid():
            uname=fm.cleaned_data['username']
            upass=fm.cleaned_data['password']
            user = authenticate(username=uname, password=upass)
            if user is not None:
                login(request,user)
                return redirect('AfterLogin')
    else:
        fm=forms.LoginForm()
    return render(request, 'login.html', {'form': fm})

def AfterLogin(request):
    if request.user.is_superuser == True:
        return redirect('main')


def sbologout(request):
    logout(request)
    return HttpResponseRedirect('/')

# ====================================================
# ==================== Dashboard =====================
# ====================================================
def fun(request):
    if request.user.is_authenticated:
        customers_count = models.customer_details.objects.all().count()
        pbarcode_count = models.barcode_list.objects.filter(status='no').count()
        invoices = models.invoice.objects.all()
        sales_count = invoices.count()

        total_payable_amount = 0
        total_profit = 0
        total_pending = 0

        for j in invoices:
            total_payable_amount += j.paybleamount or 0
            total_profit += (j.paybleamount or 0) - (j.totalpurch or 0)
            total_pending += j.pendingamount or 0

        pcount = models.invoice_products.objects.all().count()

        # --- Recent Sales: real data from invoice ---
        recent_invoices = models.invoice.objects.all().order_by('-id')[:10]
        recent_sales = []
        for inv in recent_invoices:
            prods = models.invoice_products.objects.filter(invoice_no=inv.billno)
            prod_names = ", ".join([p.product for p in prods]) if prods else "—"
            status = "Delivered" if inv.deliver_status == 'yes' else ("Ready" if inv.order_status == 'yes' else "Pending")
            recent_sales.append({
                'billno': inv.billno,
                'name': inv.name,
                'product': prod_names,
                'amount': inv.paybleamount,
                'status': status,
            })

        # --- Top Selling Products ---
        from collections import Counter
        all_products = models.invoice_products.objects.all()
        product_counter = Counter()
        product_revenue = {}
        product_mrp = {}
        for p in all_products:
            product_counter[p.product + '|' + p.description] += 1
            key = p.product + '|' + p.description
            product_revenue[key] = product_revenue.get(key, 0) + (p.mrp or 0)
            product_mrp[key] = p.mrp or 0
        top_products = []
        for key, count in product_counter.most_common(5):
            parts = key.split('|', 1)
            top_products.append({
                'product': parts[0],
                'description': parts[1] if len(parts) > 1 else '',
                'sold': count,
                'mrp': product_mrp.get(key, 0),
                'revenue': product_revenue.get(key, 0),
            })

        # --- Online Customer Orders count for badge ---
        online_orders_count = models.customer_order.objects.filter(status='pending').count()

        context = {
            'data': customers_count,
            'pb': pbarcode_count,
            'payamount': total_payable_amount,
            'profit': total_profit,
            'total_pending': total_pending,
            'sales_count': sales_count,
            'pcount': pcount,
            'recent_sales': recent_sales,
            'top_products': top_products,
            'online_orders_count': online_orders_count,
        }
        return render(request, 'main.html', context)
    else:
        return redirect('login')


# ====================================================
# ================ Customer function =================
# ====================================================

def add_customer(request):
    if request.user.is_authenticated:
        if request.method == 'POST':
            fname=request.POST['fname']
            mname=request.POST['mname']
            lname=request.POST['lname']
            mobno=request.POST['mobno']
            emailid=request.POST['emailid']
            address=request.POST['address']
            city=request.POST['city']
            state=request.POST['state']
            bdate=request.POST['bdate']
            age=request.POST['age']
            reg=models.customer_details(
                first_name=fname,middle_name=mname,
                last_name=lname,mobileno=mobno,email_id=emailid,address=address,
                city=city,state=state,birthdate=bdate,age=age
                )
            reg.save()
            messages.success(request, 'Customer Added Successfully...')
        return redirect('invoice-generate')
    else:
        return redirect('login')

def customer_list(request):
    if request.user.is_authenticated:
        customer_data = models.customer_details.objects.all()
        return render(request , 'customer/customer_list.html',{'data':customer_data})
    else:
        return redirect('login')

def customer_details_view(request,id):
    if request.user.is_authenticated:
        customer_data = models.customer_details.objects.get(pk=id)
        prescription_data = models.prescription.objects.filter(customer_info=customer_data.id)
        bill_data = models.invoice.objects.filter(custid=customer_data.id)
        return render(request , 'customer/customer_view.html',{'data':customer_data,'dt':prescription_data,'bill':bill_data})
    else:
        return redirect('login')

def customer_add(request):
    if request.user.is_authenticated:
        if request.method == 'POST':
            fname=request.POST['fname']
            mname=request.POST['mname']
            lname=request.POST['lname']
            mobno=request.POST['mobno']
            emailid=request.POST['emailid']
            address=request.POST['address']
            city=request.POST['city']
            state=request.POST['state']
            bdate=request.POST.get('bdate','')
            age=request.POST.get('age','')
            reg=models.customer_details(
                first_name=fname,middle_name=mname,
                last_name=lname,mobileno=mobno,email_id=emailid,address=address,
                city=city,state=state,birthdate=bdate if bdate else None,age=age if age else None
                )
            reg.save()
            messages.success(request, 'Customer Added Successfully...')
        return render(request, 'customer/customer_add.html')
    else:
        return redirect('login')

def customer_update(request,id):
    if request.user.is_authenticated:
        customer_data = models.customer_details.objects.get(pk=id)
        if request.method == 'POST':
            custid=request.POST['custid']
            fname=request.POST['fname']
            mname=request.POST['mname']
            lname=request.POST['lname']
            mobno=request.POST['mobno']
            emailid=request.POST['emailid']
            address=request.POST['address']
            city=request.POST['city']
            state=request.POST['state']
            bdate=request.POST.get('bdate','')
            age=request.POST.get('age','')
            gdata = models.customer_details.objects.get(id=custid)
            gdata.first_name=fname
            gdata.middle_name=mname
            gdata.last_name=lname
            gdata.mobileno=mobno
            gdata.email_id=emailid
            gdata.address=address
            gdata.city=city
            gdata.state=state
            gdata.birthdate=bdate if bdate else None
            gdata.age=age if age else None
            gdata.save()
            messages.success(request, 'Customer Updated Successfully...')

        return render(request , 'customer/customer_update.html',{'data':customer_data})
    else:
        return redirect('login')

# ========================================================
# ====================products============================
# ========================================================

def frame_add(request):
    if request.user.is_authenticated:
        fm = forms.frameForm()
        dt = models.frame.objects.all()
        if request.method == 'POST':
            fm = forms.frameForm(request.POST)
            if fm.is_valid():
                fm.save()
                messages.success(request, 'Frame Added Successfully...')
        else:
            fm = forms.frameForm()
        return render(request, 'products/frame_add.html', {'form': fm, 'data': dt})
    else:
        return redirect('login')

def glass_add(request):
    if request.user.is_authenticated:
        fm = forms.glassForm()
        dt = models.glass.objects.all()
        if request.method == 'POST':
            fm = forms.glassForm(request.POST)
            if fm.is_valid():
                fm.save()
                messages.success(request, 'Glass Added Successfully...')
        else:
            fm = forms.glassForm()
        return render(request, 'products/glasses_add.html', {'form': fm, 'data': dt})
    else:
        return redirect('login')

def goggles_add(request):
    if request.user.is_authenticated:
        fm = forms.gogglesForm()
        dt = models.goggles.objects.all()
        if request.method == 'POST':
            fm = forms.gogglesForm(request.POST)
            if fm.is_valid():
                fm.save()
                messages.success(request, 'Goggles Added Successfully...')
        else:
            fm = forms.gogglesForm()
        return render(request, 'products/goggles_add.html', {'form': fm, 'data': dt})
    else:
        return redirect('login')

def supplier_add(request):
    if request.user.is_authenticated:
        if request.method == 'POST':
            name=request.POST['name']
            mobno=request.POST['mobno']
            emailid=request.POST['emailid']
            address=request.POST['address']
            city=request.POST['city']
            state=request.POST['state']
            reg=models.supplier_details(name=name,mobileno=mobno,emailid=emailid,address=address,city=city,state=state)
            reg.save()
            messages.success(request, 'Supplier Added Successfully...')
        return render(request, 'purchase/supplier_add.html')
    else:
        return redirect('login')

def supplier_list(request):
    if request.user.is_authenticated:
        data = models.supplier_details.objects.all()
        return render(request, 'purchase/supplier_list.html',{'data':data})
    else:
        return redirect('login')

def supplier_update(request,id):
    if request.user.is_authenticated:
        supplier_data = models.supplier_details.objects.get(pk=id)
        if request.method == 'POST':
            sid=request.POST['sid']
            name=request.POST['name']
            mobno=request.POST['mobno']
            emailid=request.POST['emailid']
            address=request.POST['address']
            city=request.POST['city']
            state=request.POST['state']
            gdata = models.supplier_details.objects.get(id=sid)
            gdata.name=name
            gdata.mobileno=mobno
            gdata.emailid=emailid
            gdata.address=address
            gdata.city=city
            gdata.state=state
            gdata.save()
            messages.success(request, 'Supplier Updated Successfully...')
        return render(request , 'purchase/supplier_update.html',{'data':supplier_data})
    else:
        return redirect('login')

def purchase_add(request):
    if request.user.is_authenticated:
        supplier_data = models.supplier_details.objects.all()
        if request.method == 'POST':
            supplier=request.POST['supplier']
            date=request.POST['date']
            billno=request.POST['billno']
            total=request.POST['total']
            length = int(request.POST['getid'])
            for index in range(0, length):
                product = request.POST.get('product'+str(index), '')
                product_code = request.POST.get('product_code'+str(index), '')
                description = request.POST.get('description'+str(index), '')
                quantity = request.POST.get('quantity'+str(index), 0)
                purchase_rs = request.POST.get('purchase_rs'+str(index), '')
                mrp = request.POST.get('mrp'+str(index), '')
                total_purchase_rs = request.POST.get('total_purchase_rs'+str(index), '')
                if product:
                    reg = models.purchase_details(
                        supplier=supplier, date=date, bill_no=billno,
                        product=product, product_code=product_code,
                        description=description, quantity=int(quantity) if quantity else 0,
                        purchase_rs=purchase_rs, mrp=mrp,
                        total_purchase_rs=total_purchase_rs, total_amount=total
                    )
                    reg.save()
                    # update inventory
                    if models.inventory.objects.filter(product_code=product_code).exists():
                        inv = models.inventory.objects.get(product_code=product_code)
                        inv.available_stock += int(quantity) if quantity else 0
                        inv.save()
                    else:
                        inv = models.inventory(
                            product=product, product_code=product_code,
                            description=description, available_stock=int(quantity) if quantity else 0
                        )
                        inv.save()
                    # add to barcode list for frames/goggles
                    if product in ['Frame', 'Goggles']:
                        for q in range(int(quantity) if quantity else 0):
                            bc = models.barcode_list(
                                date=date, product=product, product_code=product_code,
                                description=description
                            )
                            bc.save()
            messages.success(request, 'Purchase Added Successfully...')
        return render(request, 'purchase/purchase_add.html', {'data': supplier_data})
    else:
        return redirect('login')

def pautocomplete(request):
    if request.user.is_authenticated:
        if request.method == 'POST':
            search = request.POST.get('search', '')
            data = models.frame.objects.filter(
                Q(frame_name__icontains=search) | Q(company_name__icontains=search)
            )
            payload = []
            for i in data:
                payload.append(i.frame_name+' '+i.company_name)
            return JsonResponse({'status': 200, 'data': payload})
    else:
        return redirect('login')

def purchaseajax(request):
    if request.user.is_authenticated:
        if request.method == 'POST':
            fname = request.POST['f']
            data = models.frame.objects.filter(
                Q(frame_name__icontains=fname) | Q(company_name__icontains=fname)
            ).first()
            if data:
                payload = [data.product_code, data.company_name, data.color, data.frame_name, data.gender, data.size]
                framed = data.frame_name+' '+data.company_name
                return JsonResponse({'f': framed, 'x': payload})
            return JsonResponse({'f': '', 'x': []})
    else:
        return redirect('login')

def gautocomplete(request):
    if request.user.is_authenticated:
        if request.method == 'POST':
            search = request.POST.get('search', '')
            data = models.glass.objects.filter(
                Q(glass_details__icontains=search) | Q(company_name__icontains=search)
            )
            payload = []
            for i in data:
                payload.append(i.glass_details+' '+i.company_name)
            return JsonResponse({'status': 200, 'data': payload})
    else:
        return redirect('login')

def purchasegajax(request):
    if request.user.is_authenticated:
        if request.method == 'POST':
            gname = request.POST['g']
            glassd = ''
            payload = []
            data = models.glass.objects.filter(
                Q(glass_details__icontains=gname) | Q(company_name__icontains=gname)
            )
            if data:
                for i in data:
                    glassd = i.glass_details+' '+i.company_name
                    data = [i.product_code, i.company_name, i.color, i.glass_details, i.coting, i.design]
                    payload.append(data)
            return JsonResponse({'g': glassd, 'x': payload})
    else:
        return redirect('login')

def ggautocomplete(request):
    if request.user.is_authenticated:
        if request.method == 'POST':
            search = request.POST.get('search', '')
            data = models.goggles.objects.filter(
                Q(company_name__icontains=search)
            )
            payload = []
            for i in data:
                payload.append(i.company_name)
            return JsonResponse({'status': 200, 'data': payload})
    else:
        return redirect('login')

def purchaseggajax(request):
    if request.user.is_authenticated:
        if request.method == 'POST':
            ggname = request.POST['gg']
            glassd = ''
            payload = []
            data = models.goggles.objects.filter(company_name__icontains=ggname)
            if data:
                for i in data:
                    glassd = i.company_name
                    data2 = [i.product_code, i.company_name, i.color, i.type, i.shape, i.material]
                    payload.append(data2)
            return JsonResponse({'g': glassd, 'x': payload})
    else:
        return redirect('login')

def purchase_history(request):
    if request.user.is_authenticated:
        data = models.purchase_details.objects.all().order_by('-id')
        return render(request, 'purchase/purchase_history.html', {'data': data})
    else:
        return redirect('login')

def confirm_barcode(request):
    if request.user.is_authenticated:
        data = models.barcode_list.objects.filter(status='no')
        return render(request, 'purchase/confirm_barcode.html', {'data': data})
    else:
        return redirect('login')

def confirm_barcodeid(request, id):
    if request.user.is_authenticated:
        data = models.barcode_list.objects.get(pk=id)
        if request.method == 'POST':
            barcode = request.POST.get('barcode', '')
            if barcode:
                data.barcode = barcode
                data.status = 'yes'
                data.save()
                messages.success(request, 'Barcode Confirmed')
        return render(request, 'purchase/barcode.html', {'data': data})
    else:
        return redirect('login')

def inventory_details(request):
    if request.user.is_authenticated:
        data = models.inventory.objects.all()
        return render(request, 'inventory/inventory.html', {'data': data})
    else:
        return redirect('login')

def prescription_add(request):
    if request.user.is_authenticated:
        customer_data = models.customer_details.objects.all()
        if request.method == 'POST':
            custid = request.POST.get('customer_name', '')
            fname = request.POST['fname']
            mname = request.POST['mname']
            lname = request.POST['lname']
            mobno = request.POST['mobno']
            optometrist = request.POST.get('optometrist_name', '')
            RDSPH = request.POST['RDSPH']
            RDCYL = request.POST['RDCYL']
            RDAXIS = request.POST['RDAXIS']
            RDVISION = request.POST['RDVISION']
            RADD = request.POST.get('RADD', '')
            LDSPH = request.POST['LDSPH']
            LDCYL = request.POST['LDCYL']
            LDAXIS = request.POST['LDAXIS']
            LDVISION = request.POST['LDVISION']
            LADD = request.POST.get('LADD', '')
            RNSPH = request.POST.get('RNSPH', '')
            RNCYL = request.POST.get('RNCYL', '')
            RNAXIS = request.POST.get('RNAXIS', '')
            RNVISION = request.POST.get('RNVISION', '')
            LNSPH = request.POST.get('LNSPH', '')
            LNCYL = request.POST.get('LNCYL', '')
            LNAXIS = request.POST.get('LNAXIS', '')
            LNVISION = request.POST.get('LNVISION', '')
            wear = request.POST.get('wear', '')
            notes = request.POST.get('prescription_notes', '')

            m = models.prescription(
                customer_info=int(custid) if custid else None,
                first_name=fname, middle_name=mname, last_name=lname, mobileno=mobno,
                optometrist_name=optometrist,
                RDSPH=RDSPH, RDCYL=RDCYL, RDAXIS=RDAXIS, RDVISION=RDVISION, RADD=RADD,
                LDSPH=LDSPH, LDCYL=LDCYL, LDAXIS=LDAXIS, LDVISION=LDVISION, LADD=LADD,
                RNSPH=RNSPH, RNCYL=RNCYL, RNAXIS=RNAXIS, RNVISION=RNVISION,
                LNSPH=LNSPH, LNCYL=LNCYL, LNAXIS=LNAXIS, LNVISION=LNVISION,
                wear=wear, prescription_notes=notes,
            )
            m.save()
            messages.success(request, 'Prescription Added Successfully...')
        return render(request, 'prescription/prescription_add.html', {'data': customer_data})
    else:
        return redirect('login')

def prescription_ajax(request):
    if request.user.is_authenticated:
        if request.method == 'POST':
            cid = request.POST['i']
            data = models.customer_details.objects.get(pk=cid)
            customer_data = {
                'id': data.id, 'fn': data.first_name, 'mn': data.middle_name, 'ln': data.last_name,
                'mb': data.mobileno, 'em': data.email_id, 'add': data.address,
                'ct': data.city, 'st': data.state,
            }
            return JsonResponse({'c': customer_data})
    else:
        return redirect('login')

def prescription_data(request):
    if request.user.is_authenticated:
        data = models.prescription.objects.all().order_by('-id')
        return render(request, 'prescription/prescription_list.html', {'data': data})
    else:
        return redirect('login')

def render_to_pdf(template_src, context_dict):
    template = get_template(template_src)
    html = template.render(context_dict)
    result = io.BytesIO()
    if pisa:
        pdf = pisa.pisaDocument(io.BytesIO(html.encode("UTF-8")), result, encoding='UTF-8')
        if not pdf.err:
            return HttpResponse(result.getvalue(), content_type='application/pdf')
    # fallback: return HTML
    return HttpResponse(html)

def download_pdf_view(request, id):
    data = models.prescription.objects.get(pk=id)
    try:
        cust = models.customer_details.objects.get(id=data.customer_info)
    except:
        cust = None
    return render_to_pdf('prescription/prescription_print.html', {'i': data, 'j': cust})

def download_invoice_view(request, id):
    data = models.invoice.objects.get(pk=id)
    try:
        custdata = models.customer_details.objects.get(id=data.custid)
    except:
        custdata = None
    product = models.invoice_products.objects.filter(invoice_no=data.billno)
    p = models.prescription.objects.filter(customer_info=data.custid).last() if data.custid else None
    return render_to_pdf('sales/invoice_print.html', {'d': data, 'j': custdata, 'data': product, 'i': p})

def download_invoice_print(request):
    data = models.invoice.objects.all().last()
    if not data:
        return redirect('invoice-generate')
    try:
        custdata = models.customer_details.objects.get(id=data.custid)
    except:
        custdata = None
    product = models.invoice_products.objects.filter(invoice_no=data.billno)
    p = models.prescription.objects.filter(customer_info=data.custid).last() if data.custid else None
    return render_to_pdf('sales/invoice_print.html', {'d': data, 'j': custdata, 'data': product, 'i': p})

# ======================================================
# ======================== Sales =======================
# ======================================================

def invoice_ajax(request):
    if request.user.is_authenticated:
        if request.method == 'POST':
            cid = request.POST['i']
            try:
                data = models.customer_details.objects.get(pk=cid)
            except:
                return JsonResponse({'error': 'Customer not found'}, status=404)
            p = models.prescription.objects.filter(customer_info=cid).last()
            customer_data = {
                'id': data.id, 'fn': data.first_name, 'mn': data.middle_name, 'ln': data.last_name,
                'mb': data.mobileno, 'em': data.email_id or '', 'add': data.address,
                'ct': data.city, 'st': data.state,
                'age': data.age or '', 'bd': str(data.birthdate) if data.birthdate else '',
            }
            if p:
                prescription_data = {
                    'id': p.id, 'date': str(p.date),
                    'RDSPH': p.RDSPH, 'RDCYL': p.RDCYL, 'RDAXIS': p.RDAXIS, 'RDVISION': p.RDVISION,
                    'RADD': p.RADD or '', 'LDSPH': p.LDSPH, 'LDCYL': p.LDCYL,
                    'LDAXIS': p.LDAXIS, 'LDVISION': p.LDVISION, 'LADD': p.LADD or '',
                    'RNSPH': p.RNSPH or '', 'RNCYL': p.RNCYL or '', 'RNAXIS': p.RNAXIS or '',
                    'RNVISION': p.RNVISION or '', 'LNSPH': p.LNSPH or '', 'LNCYL': p.LNCYL or '',
                    'LNAXIS': p.LNAXIS or '', 'LNVISION': p.LNVISION or '',
                }
                return JsonResponse({'c': customer_data, 'p': prescription_data})
            else:
                return JsonResponse({'c': customer_data})
    else:
        return redirect('login')

def invoice_product_ajax(request):
    if request.user.is_authenticated:
        if request.method == 'POST':
            bcode = request.POST['b']
            try:
                i = models.barcode_list.objects.get(barcode=bcode)
                payload = [i.product_code, i.description, i.product]
                return JsonResponse({'b': bcode, 'x': payload})
            except:
                return JsonResponse({'error': 'Barcode not found'}, status=404)
    else:
        return redirect('login')

def invoice_productg_ajax(request):
    if request.user.is_authenticated:
        if request.method == 'POST':
            gname = request.POST.get('g', '')
            glassd = ''
            payload = []
            data = models.glass.objects.filter(
                Q(glass_details__icontains=gname) | Q(company_name__icontains=gname)
            )
            if data:
                for i in data:
                    glassd = i.glass_details + ' ' + i.company_name
                    data2 = [i.product_code, i.company_name, i.color, i.glass_details, i.coting, i.design]
                    payload.append(data2)
            return JsonResponse({'g': glassd, 'x': payload})
    else:
        return redirect('login')

def invoice_generate(request):
    if request.user.is_authenticated:
        customer_data = models.customer_details.objects.all()
        if request.method == 'POST':
            length = request.POST.get('getid', '0')
            custid = request.POST.get('customer_name', '')
            billno = request.POST['billno']
            bdate = request.POST['date']
            ddate = request.POST['ddate']
            fname = request.POST['fname']
            mname = request.POST['mname']
            lname = request.POST['lname']
            mobno = request.POST['mobno']
            emailid = request.POST.get('emailid', '')
            address = request.POST.get('address', '')
            city = request.POST.get('city', '')
            state = request.POST.get('state', '')
            bidate = request.POST.get('bdate', '')
            age = request.POST.get('age', '')
            tprs = request.POST.get('tprs', 0)
            pp = request.POST.get('getamf', 0)
            discountp = request.POST.get('discount', '')
            damount = request.POST.get('damount', '')
            pamount = request.POST.get('pamount', 0)
            adamount = request.POST.get('adamount', '')
            pdamount = request.POST.get('pdamount', '')
            pmode = request.POST.get('pmode', '')

            RDSPH = request.POST.get('RDSPH', '0')
            RDCYL = request.POST.get('RDCYL', '0')
            RDAXIS = request.POST.get('RDAXIS', '0')
            RDVISION = request.POST.get('RDVISION', '0')
            RADD = request.POST.get('RADD', '')
            LDSPH = request.POST.get('LDSPH', '0')
            LDCYL = request.POST.get('LDCYL', '0')
            LDAXIS = request.POST.get('LDAXIS', '0')
            LDVISION = request.POST.get('LDVISION', '0')
            LADD = request.POST.get('LADD', '')
            RNSPH = request.POST.get('RNSPH', '')
            RNCYL = request.POST.get('RNCYL', '')
            RNAXIS = request.POST.get('RNAXIS', '')
            RNVISION = request.POST.get('RNVISION', '')
            LNSPH = request.POST.get('LNSPH', '')
            LNCYL = request.POST.get('LNCYL', '')
            LNAXIS = request.POST.get('LNAXIS', '')
            LNVISION = request.POST.get('LNVISION', '')

            name = fname + ' ' + mname + ' ' + lname
            gbname = request.user.first_name + " " + request.user.last_name

            if custid:
                try:
                    qs = models.customer_details.objects.get(id=custid)
                    qs.first_name = fname
                    qs.middle_name = mname
                    qs.last_name = lname
                    qs.mobileno = mobno
                    qs.email_id = emailid
                    qs.address = address
                    qs.city = city
                    qs.state = state
                    qs.birthdate = bidate if bidate else None
                    qs.age = age if age else None
                    qs.save()
                except:
                    pass

                data = models.invoice(
                    custid=custid, billno=billno, billdate=bdate, deliverydate=ddate, name=name,
                    mobno=mobno, totalrs=tprs, discountper=discountp, discountamount=damount,
                    paybleamount=pamount, advanceamount=adamount,
                    pendingamount=int(pdamount) if pdamount else 0,
                    paymentmode=pmode, generatedby=gbname, totalpurch=pp
                )
                data.save()

                # Save/update prescription
                qo = models.prescription.objects.filter(customer_info=custid).last()
                qq = models.prescription.objects.filter(customer_info=custid)
                save_new_rx = True
                if qq and qo:
                    if qo.RDSPH == RDSPH and qo.RDCYL == RDCYL and qo.LDSPH == LDSPH and qo.LDCYL == LDCYL:
                        save_new_rx = False
                if save_new_rx:
                    m = models.prescription(
                        customer_info=custid, first_name=fname, middle_name=mname, last_name=lname, mobileno=mobno,
                        RDSPH=RDSPH, RDCYL=RDCYL, RDAXIS=RDAXIS, RDVISION=RDVISION, RADD=RADD,
                        LDSPH=LDSPH, LDCYL=LDCYL, LDAXIS=LDAXIS, LDVISION=LDVISION, LADD=LADD,
                        RNSPH=RNSPH, RNCYL=RNCYL, RNAXIS=RNAXIS, RNVISION=RNVISION,
                        LNSPH=LNSPH, LNCYL=LNCYL, LNAXIS=LNAXIS, LNVISION=LNVISION,
                    )
                    m.save()

                # Notify customer portal user if linked
                _send_invoice_notification(custid, data)

            else:
                # New customer
                qs1 = models.customer_details(
                    first_name=fname, middle_name=mname, last_name=lname,
                    mobileno=mobno, email_id=emailid, address=address,
                    city=city, state=state,
                    birthdate=bidate if bidate else None, age=age if age else None
                )
                qs1.save()
                newid = qs1.id

                data = models.invoice(
                    custid=newid, billno=billno, billdate=bdate, deliverydate=ddate, name=name,
                    mobno=mobno, totalrs=tprs, discountper=discountp, discountamount=damount,
                    paybleamount=pamount, advanceamount=adamount,
                    pendingamount=int(pdamount) if pdamount else 0,
                    paymentmode=pmode, generatedby=gbname, totalpurch=pp
                )
                data.save()

                m = models.prescription(
                    customer_info=newid, first_name=fname, middle_name=mname, last_name=lname, mobileno=mobno,
                    RDSPH=RDSPH, RDCYL=RDCYL, RDAXIS=RDAXIS, RDVISION=RDVISION, RADD=RADD,
                    LDSPH=LDSPH, LDCYL=LDCYL, LDAXIS=LDAXIS, LDVISION=LDVISION, LADD=LADD,
                    RNSPH=RNSPH, RNCYL=RNCYL, RNAXIS=RNAXIS, RNVISION=RNVISION,
                    LNSPH=LNSPH, LNCYL=LNCYL, LNAXIS=LNAXIS, LNVISION=LNVISION,
                )
                m.save()

            # Save invoice products
            for index in range(0, int(length)):
                barcode = request.POST.get('barcode' + str(index), '')
                product = request.POST.get('product' + str(index), '')
                description = request.POST.get('desc' + str(index), '')
                mrp = request.POST.get('mrp' + str(index), '')

                if product:
                    if product in ['Frame', 'Goggles'] and barcode:
                        try:
                            x = models.barcode_list.objects.get(barcode=barcode)
                            pc = x.product_code
                            if models.inventory.objects.filter(product_code=pc).exists():
                                a = models.inventory.objects.get(product_code=pc)
                                a.available_stock = max(0, a.available_stock - 1)
                                a.save()
                            x.delete()
                        except:
                            pass
                    v = models.invoice_products(
                        invoice_no=billno, barcode=barcode, product=product,
                        description=description, mrp=int(mrp) if mrp else 0
                    )
                    v.save()

            return redirect('download_invoice_print')
        return render(request, 'sales/invoice_generate.html', {'data': customer_data})
    else:
        return redirect('login')


def _send_invoice_notification(custid, invoice_obj):
    """Send notification to customer portal user when invoice is generated."""
    try:
        cust = models.customer_details.objects.get(id=custid)
        if cust.user_account:
            models.customer_notification(
                customer_id=cust.id,
                message=(
                    f'Your invoice (Bill No: {invoice_obj.billno}) has been generated. '
                    f'Total: ₹{invoice_obj.paybleamount}. '
                    f'Estimated Delivery: {invoice_obj.deliverydate}. '
                    f'You can view your invoice from the Orders section.'
                ),
                notification_type='invoice'
            ).save()
    except:
        pass


def confirm_invoice(request):
    if request.user.is_authenticated:
        if request.method == 'POST':
            data = models.invoice.objects.last()
            dt = {'id': data.billno}
        return JsonResponse(dt)
    else:
        return redirect('login')

def getbillno(request):
    if request.user.is_authenticated:
        if request.method == 'POST':
            data = models.invoice.objects.last()
            dt = {'id': data.billno if data else 1001}
        return JsonResponse(dt)
    else:
        return redirect('login')

def invoicelist(request):
    if request.user.is_authenticated:
        data = models.invoice.objects.all().order_by('-id')
        return render(request, 'sales/invoice_list.html', {'data': data})
    else:
        return redirect('login')

def pending_amount(request):
    if request.user.is_authenticated:
        data = models.invoice.objects.filter(pendingamount__gt=0).order_by('-id')
        context = {'data': data}
        return render(request, 'sales/pending_amount_list.html', context)
    else:
        return redirect('login')

def pending_order(request):
    if request.user.is_authenticated:
        data = models.invoice.objects.filter(order_status='no').order_by('-id')
        data1 = data.count()
        context = {
            'data': data,
            'count': data1,
        }
        return render(request, 'sales/pending_order.html', context)
    else:
        return redirect('login')

def update_order(request, id):
    if request.user.is_authenticated:
        try:
            data = models.invoice.objects.get(pk=id)
            data.order_status = "yes"
            data.save()
            # Notify customer
            _notify_order_ready(data)
            messages.success(request, "Order marked as Ready/Completed")
        except Exception as e:
            messages.error(request, f"Error: {e}")
        return redirect('pending_order')
    else:
        return redirect('login')

def _notify_order_ready(invoice_obj):
    """Notify customer when their order is ready."""
    try:
        if invoice_obj.custid:
            cust = models.customer_details.objects.get(id=invoice_obj.custid)
            if cust.user_account:
                models.customer_notification(
                    customer_id=cust.id,
                    message=(
                        f'Great news! Your order (Bill No: {invoice_obj.billno}) is ready. '
                        f'Please visit the store to collect your order. '
                        f'Delivery Date: {invoice_obj.deliverydate}.'
                    ),
                    notification_type='order_ready'
                ).save()
    except:
        pass

def update_order1(request, id):
    if request.user.is_authenticated:
        try:
            data = models.invoice.objects.get(pk=id)
            pending = data.pendingamount
            if pending and int(pending) > 0:
                messages.warning(request, f'Customer has pending amount of ₹{pending}. Please update it first.')
                return redirect('complete_order')
            data.deliver_status = "yes"
            data.save()
            _notify_order_delivered(data)
            messages.success(request, "Order Delivered Successfully")
        except Exception as e:
            messages.error(request, f"Error: {e}")
        return redirect('complete_order')
    else:
        return redirect('login')

def _notify_order_delivered(invoice_obj):
    """Notify customer when order is delivered."""
    try:
        if invoice_obj.custid:
            cust = models.customer_details.objects.get(id=invoice_obj.custid)
            if cust.user_account:
                models.customer_notification(
                    customer_id=cust.id,
                    message=(
                        f'Your order (Bill No: {invoice_obj.billno}) has been delivered! '
                        f'Thank you for shopping at Shree Balaji Opticals. '
                        f'Total Paid: ₹{invoice_obj.paybleamount}.'
                    ),
                    notification_type='delivered'
                ).save()
    except:
        pass

def deliver_option(request, id):
    if request.user.is_authenticated:
        data = models.invoice.objects.get(pk=id)
        if request.method == 'POST':
            am = request.POST.get('amount', '')
            if am:
                data.pendingamount = int(am)
            else:
                data.pendingamount = 0
            data.save()
            messages.success(request, 'Amount updated')
        return render(request, 'sales/update_amount.html', {'data': data})
    else:
        return redirect('login')

def deliver_anyway(request, id):
    if request.user.is_authenticated:
        try:
            data = models.invoice.objects.get(pk=id)
            data.deliver_status = "yes"
            data.save()
            _notify_order_delivered(data)
            messages.success(request, "Order Delivered Successfully")
        except Exception as e:
            messages.error(request, f"Error: {e}")
        return redirect('complete_order')
    else:
        return redirect('login')

def complete_order(request):
    if request.user.is_authenticated:
        data = models.invoice.objects.filter(order_status='yes', deliver_status='no').order_by('-id')
        data1 = data.count()
        context = {
            'data': data,
            'count': data1,
        }
        return render(request, 'sales/complete_order.html', context)
    else:
        return redirect('login')

# ======================================================
# ============== Customer Invoice View (Portal) =========
# ======================================================
def customer_invoice_view(request, invoice_id):
    """Customer-facing invoice view."""
    from opticalcrm.customer_views import is_customer, get_customer_obj
    if not is_customer(request.user):
        return redirect('customer_login')
    cust = get_customer_obj(request.user)
    try:
        inv = models.invoice.objects.get(pk=invoice_id, custid=cust.id)
    except:
        messages.error(request, 'Invoice not found.')
        return redirect('customer_orders')
    products = models.invoice_products.objects.filter(invoice_no=inv.billno)
    prescription = models.prescription.objects.filter(customer_info=cust.id).last()
    notif_count = models.customer_notification.objects.filter(customer_id=cust.id, is_read=False).count()
    return render(request, 'customer_portal/invoice_view.html', {
        'invoice': inv,
        'products': products,
        'prescription': prescription,
        'customer': cust,
        'notif_count': notif_count,
    })
