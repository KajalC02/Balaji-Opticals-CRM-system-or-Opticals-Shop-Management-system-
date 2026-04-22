from opticalcrm import models


def sidebar_context(request):
    """Make sidebar badge variables available to all admin templates."""
    if not request.user.is_authenticated or not (request.user.is_staff or request.user.is_superuser):
        return {}
    try:
        pb = models.barcode_list.objects.filter(status='no').count()
        online_orders_count = models.customer_order.objects.filter(status='pending').count()
        return {
            'pb': pb,
            'online_orders_count': online_orders_count,
        }
    except:
        return {}
