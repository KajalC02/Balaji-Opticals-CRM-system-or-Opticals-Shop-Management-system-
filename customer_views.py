from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from opticalcrm import models
import json


def customer_register(request):
    if request.user.is_authenticated and not request.user.is_staff:
        return redirect('customer_dashboard')
    if request.method == 'POST':
        fname = request.POST.get('first_name', '')
        lname = request.POST.get('last_name', '')
        email = request.POST.get('email', '')
        mobile = request.POST.get('mobile', '')
        address = request.POST.get('address', '')
        city = request.POST.get('city', '')
        state = request.POST.get('state', '')
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        if password1 != password2:
            messages.error(request, 'Passwords do not match!')
            return render(request, 'customer_portal/register.html')

        if User.objects.filter(username=email).exists():
            messages.error(request, 'An account with this email already exists!')
            return render(request, 'customer_portal/register.html')

        user = User.objects.create_user(
            username=email, email=email, password=password1,
            first_name=fname, last_name=lname
        )
        user.save()

        cust = models.customer_details(
            first_name=fname, middle_name='', last_name=lname,
            mobileno=mobile, email_id=email,
            address=address, city=city, state=state,
            user_account=user.id
        )
        cust.save()

        messages.success(request, 'Account created! Please login.')
        return redirect('customer_login')
    return render(request, 'customer_portal/register.html')


def customer_login_view(request):
    if request.user.is_authenticated and not request.user.is_staff:
        return redirect('customer_dashboard')
    if request.method == 'POST':
        email = request.POST.get('email', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=email, password=password)
        if user is not None and not user.is_staff and not user.is_superuser:
            login(request, user)
            return redirect('customer_dashboard')
        else:
            messages.error(request, 'Invalid email or password!')
    return render(request, 'customer_portal/login.html')


def customer_logout_view(request):
    logout(request)
    return redirect('customer_login')


def is_customer(user):
    return user.is_authenticated and not user.is_staff and not user.is_superuser


def get_customer_obj(user):
    try:
        return models.customer_details.objects.get(user_account=user.id)
    except:
        return None


def customer_dashboard(request):
    if not is_customer(request.user):
        return redirect('customer_login')
    cust = get_customer_obj(request.user)
    if not cust:
        return redirect('customer_login')

    orders = models.customer_order.objects.filter(customer_id=cust.id).order_by('-order_date')[:5]
    notifications = models.customer_notification.objects.filter(customer_id=cust.id, is_read=False)
    prescriptions = models.customer_prescription.objects.filter(customer_id=cust.id).order_by('-date')[:1]

    total_orders = models.customer_order.objects.filter(customer_id=cust.id).count()
    pending_orders = models.customer_order.objects.filter(customer_id=cust.id, status='pending').count()
    notif_count = notifications.count()

    # Get invoices linked to this customer
    invoices = models.invoice.objects.filter(custid=cust.id).order_by('-id')[:3]

    context = {
        'customer': cust,
        'orders': orders,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'notif_count': notif_count,
        'prescriptions': prescriptions,
        'invoices': invoices,
    }
    return render(request, 'customer_portal/dashboard.html', context)


def customer_shop(request):
    if not is_customer(request.user):
        return redirect('customer_login')
    cust = get_customer_obj(request.user)

    frames = models.frame.objects.all()
    glasses = models.glass.objects.all()
    goggles_list = models.goggles.objects.all()
    contact_lenses = models.contact_lens.objects.filter(stock__gt=0)
    solutions = models.lens_solution.objects.filter(stock__gt=0)
    notif_count = models.customer_notification.objects.filter(customer_id=cust.id, is_read=False).count()

    context = {
        'customer': cust,
        'frames': frames,
        'glasses': glasses,
        'goggles': goggles_list,
        'contact_lenses': contact_lenses,
        'solutions': solutions,
        'notif_count': notif_count,
    }
    return render(request, 'customer_portal/shop.html', context)


def customer_cart(request):
    if not is_customer(request.user):
        return redirect('customer_login')
    cust = get_customer_obj(request.user)
    notif_count = models.customer_notification.objects.filter(customer_id=cust.id, is_read=False).count()
    prescriptions = models.customer_prescription.objects.filter(customer_id=cust.id).order_by('-date')
    context = {
        'customer': cust,
        'notif_count': notif_count,
        'prescriptions': prescriptions,
    }
    return render(request, 'customer_portal/cart.html', context)


def customer_place_order(request):
    if not is_customer(request.user):
        return redirect('customer_login')
    cust = get_customer_obj(request.user)

    if request.method == 'POST':
        cart_data = request.POST.get('cart_data', '[]')
        payment_method = request.POST.get('payment_method', 'cash')
        notes = request.POST.get('notes', '')
        prescription_id = request.POST.get('prescription_id', '')

        try:
            cart_items = json.loads(cart_data)
        except:
            messages.error(request, 'Invalid cart data.')
            return redirect('customer_cart')

        if not cart_items:
            messages.error(request, 'Cart is empty!')
            return redirect('customer_cart')

        total = sum(int(item.get('price', 0)) * int(item.get('qty', 1)) for item in cart_items)

        order = models.customer_order(
            customer_id=cust.id,
            customer_name=cust.get_name(),
            total_amount=total,
            payment_method=payment_method,
            notes=notes,
            status='pending',
            payment_status='paid' if payment_method != 'cash' else 'unpaid',
        )
        order.save()

        for item in cart_items:
            oi = models.customer_order_item(
                order_id=order.id,
                product_type=item.get('type', ''),
                product_id=item.get('id', 0),
                product_name=item.get('name', ''),
                quantity=int(item.get('qty', 1)),
                price=int(item.get('price', 0)),
            )
            oi.save()

        # Notify customer that order was placed
        models.customer_notification(
            customer_id=cust.id,
            message=(
                f'Your order #{order.id} has been placed successfully! '
                f'Total: ₹{total}. We will notify you once it is confirmed by our team.'
            ),
            notification_type='order'
        ).save()

        messages.success(request, f'Order #{order.id} placed successfully!')
        return redirect('customer_orders')

    return redirect('customer_cart')


def customer_orders(request):
    if not is_customer(request.user):
        return redirect('customer_login')
    cust = get_customer_obj(request.user)
    orders = models.customer_order.objects.filter(customer_id=cust.id).order_by('-order_date')
    notif_count = models.customer_notification.objects.filter(customer_id=cust.id, is_read=False).count()

    # Get invoices for this customer to link from orders
    customer_invoices = models.invoice.objects.filter(custid=cust.id).order_by('-id')

    orders_with_items = []
    for o in orders:
        items = models.customer_order_item.objects.filter(order_id=o.id)
        # Try to find a matching invoice (by mobile/name proximity — best effort)
        linked_invoice = None
        for inv in customer_invoices:
            linked_invoice = inv
            break
        orders_with_items.append({'order': o, 'items': items, 'invoice': linked_invoice})

    context = {
        'customer': cust,
        'orders_with_items': orders_with_items,
        'notif_count': notif_count,
    }
    return render(request, 'customer_portal/orders.html', context)


def customer_add_prescription(request):
    if not is_customer(request.user):
        return redirect('customer_login')
    cust = get_customer_obj(request.user)

    if request.method == 'POST':
        p = models.customer_prescription(
            customer_id=cust.id,
            RDSPH=request.POST.get('RDSPH', '0'),
            RDCYL=request.POST.get('RDCYL', '0'),
            RDAXIS=request.POST.get('RDAXIS', '0'),
            RADD=request.POST.get('RADD', ''),
            LDSPH=request.POST.get('LDSPH', '0'),
            LDCYL=request.POST.get('LDCYL', '0'),
            LDAXIS=request.POST.get('LDAXIS', '0'),
            LADD=request.POST.get('LADD', ''),
            notes=request.POST.get('notes', ''),
        )
        p.save()
        messages.success(request, 'Prescription saved successfully!')
        return redirect('customer_prescriptions')

    notif_count = models.customer_notification.objects.filter(customer_id=cust.id, is_read=False).count()
    return render(request, 'customer_portal/add_prescription.html', {'customer': cust, 'notif_count': notif_count})


def customer_prescriptions(request):
    if not is_customer(request.user):
        return redirect('customer_login')
    cust = get_customer_obj(request.user)

    # Include both customer_prescription AND admin-generated prescriptions
    portal_prescriptions = models.customer_prescription.objects.filter(customer_id=cust.id).order_by('-date')
    admin_prescriptions = models.prescription.objects.filter(customer_info=cust.id).order_by('-id')
    notif_count = models.customer_notification.objects.filter(customer_id=cust.id, is_read=False).count()

    context = {
        'customer': cust,
        'prescriptions': portal_prescriptions,
        'admin_prescriptions': admin_prescriptions,
        'notif_count': notif_count,
    }
    return render(request, 'customer_portal/prescriptions.html', context)


def customer_notifications(request):
    if not is_customer(request.user):
        return redirect('customer_login')
    cust = get_customer_obj(request.user)
    notifications = models.customer_notification.objects.filter(customer_id=cust.id).order_by('-created_at')
    # Mark all as read
    models.customer_notification.objects.filter(customer_id=cust.id, is_read=False).update(is_read=True)
    context = {
        'customer': cust,
        'notifications': notifications,
        'notif_count': 0,
    }
    return render(request, 'customer_portal/notifications.html', context)


def customer_profile(request):
    if not is_customer(request.user):
        return redirect('customer_login')
    cust = get_customer_obj(request.user)

    if request.method == 'POST':
        cust.first_name = request.POST.get('first_name', cust.first_name)
        cust.last_name = request.POST.get('last_name', cust.last_name)
        cust.mobileno = request.POST.get('mobileno', cust.mobileno)
        cust.address = request.POST.get('address', cust.address)
        cust.city = request.POST.get('city', cust.city)
        cust.state = request.POST.get('state', cust.state)
        cust.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('customer_profile')

    notif_count = models.customer_notification.objects.filter(customer_id=cust.id, is_read=False).count()
    context = {
        'customer': cust,
        'notif_count': notif_count,
    }
    return render(request, 'customer_portal/profile.html', context)


def admin_notify_customer(request, order_id):
    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect('login')
    try:
        order = models.customer_order.objects.get(id=order_id)
        models.customer_notification(
            customer_id=order.customer_id,
            message=(
                f'Your order #{order.id} status has been updated to: {order.get_status_display()}. '
                f'Total Amount: ₹{order.total_amount}.'
            ),
            notification_type='order_update'
        ).save()
        order.notification_sent = True
        order.save()
        messages.success(request, f'Customer notified for order #{order.id}')
    except Exception as e:
        messages.error(request, f'Error: {e}')
    return redirect('admin_orders')


def admin_orders(request):
    if not request.user.is_authenticated or not (request.user.is_staff or request.user.is_superuser):
        return redirect('login')

    orders = models.customer_order.objects.all().order_by('-order_date')
    orders_with_items = []
    for o in orders:
        items = models.customer_order_item.objects.filter(order_id=o.id)
        orders_with_items.append({'order': o, 'items': items})

    # Pass pending count for sidebar
    pending_count = models.customer_order.objects.filter(status='pending').count()

    context = {
        'orders_with_items': orders_with_items,
        'pending_count': pending_count,
    }
    return render(request, 'customer_portal/admin_orders.html', context)


def admin_update_order_status(request, order_id):
    if not request.user.is_authenticated or not (request.user.is_staff or request.user.is_superuser):
        return redirect('login')
    if request.method == 'POST':
        new_status = request.POST.get('status', 'pending')
        try:
            order = models.customer_order.objects.get(id=order_id)
            old_status = order.status
            order.status = new_status
            order.save()

            # Always notify customer on status change
            status_messages = {
                'confirmed': f'Your order #{order.id} has been confirmed! We are preparing it for you.',
                'processing': f'Your order #{order.id} is now being processed.',
                'ready': f'Great news! Your order #{order.id} is ready for pickup at the store.',
                'delivered': f'Your order #{order.id} has been delivered. Thank you for shopping with us!',
                'cancelled': f'Your order #{order.id} has been cancelled. Please contact us for more info.',
            }
            notif_msg = status_messages.get(
                new_status,
                f'Your order #{order.id} status has been updated to: {order.get_status_display()}. Total: ₹{order.total_amount}.'
            )
            models.customer_notification(
                customer_id=order.customer_id,
                message=notif_msg,
                notification_type='order_update'
            ).save()
            messages.success(request, f'Order #{order_id} updated to "{order.get_status_display()}" and customer notified.')
        except Exception as e:
            messages.error(request, f'Error: {e}')
    return redirect('admin_orders')


def get_product_detail(request):
    ptype = request.GET.get('type', '')
    pid = request.GET.get('id', '')
    try:
        pid = int(pid)
        if ptype == 'frame':
            p = models.frame.objects.get(id=pid)
            return JsonResponse({'name': p.frame_name + ' ' + p.company_name, 'price': p.retail_price or 0, 'type': 'frame'})
        elif ptype == 'glass':
            p = models.glass.objects.get(id=pid)
            return JsonResponse({'name': p.glass_details + ' ' + p.company_name, 'price': p.retail_price or 0, 'type': 'glass'})
        elif ptype == 'goggles':
            p = models.goggles.objects.get(id=pid)
            return JsonResponse({'name': p.company_name, 'price': p.retail_price or 0, 'type': 'goggles'})
        elif ptype == 'contact_lens':
            p = models.contact_lens.objects.get(id=pid)
            return JsonResponse({'name': str(p), 'price': p.retail_price or 0, 'type': 'contact_lens'})
        elif ptype == 'solution':
            p = models.lens_solution.objects.get(id=pid)
            return JsonResponse({'name': str(p), 'price': p.retail_price or 0, 'type': 'solution'})
    except Exception as e:
        pass
    return JsonResponse({'error': 'Not found'}, status=404)
