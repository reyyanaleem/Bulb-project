from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from .forms import BulbForm
from .models import Bulb


def home(request):
    """Render the Energy Saver Bulb Company inventory dashboard."""
    total_bulbs = Bulb.objects.count()
    aggregates = Bulb.objects.aggregate(
        total_wattage=Sum('watt'),
        avg_price=Avg('price'),
    )
    total_wattage = aggregates['total_wattage'] or 0
    avg_price = aggregates['avg_price'] or 0
    available_shapes = Bulb.objects.values('shape').distinct().count()
    recent_bulbs = Bulb.objects.order_by('-id')[:5]

    context = {
        'total_bulbs': total_bulbs,
        'total_wattage': total_wattage,
        'avg_price': avg_price,
        'available_shapes': available_shapes,
        'recent_bulbs': recent_bulbs,
    }
    return render(request, 'bulbs/home.html', context)


def bulb_list(request):
    """Display all bulbs with search, shape/wattage filtering, and pagination."""
    bulbs = Bulb.objects.all()

    search_query = request.GET.get('q', '').strip()
    selected_shape = request.GET.get('shape', '').strip()
    selected_watt = request.GET.get('watt', '').strip()

    if search_query:
        bulbs = bulbs.filter(
            Q(model__icontains=search_query) | Q(color__icontains=search_query)
        )

    if selected_shape:
        bulbs = bulbs.filter(shape=selected_shape)

    if selected_watt:
        if selected_watt.isdigit():
            bulbs = bulbs.filter(watt=int(selected_watt))

    total_count = bulbs.count()
    paginator = Paginator(bulbs, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    wattages = (
        Bulb.objects.values_list('watt', flat=True)
        .distinct()
        .order_by('watt')
    )

    context = {
        'page_obj': page_obj,
        'total_count': total_count,
        'shapes': Bulb.SHAPE_CHOICES,
        'wattages': wattages,
        'search_query': search_query,
        'selected_shape': selected_shape,
        'selected_watt': selected_watt,
    }
    return render(request, 'bulbs/all_bulbs.html', context)


def add_bulb(request):
    """Handle displaying and submitting the Add New Bulb form."""
    if request.method == 'POST':
        form = BulbForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'New bulb added to inventory successfully.')
            return redirect('bulbs:all_bulbs')
        messages.error(request, 'Please correct the errors below and try again.')
    else:
        form = BulbForm()

    return render(request, 'bulbs/add_bulb.html', {'form': form})


def bulb_detail(request, pk):
    """Display detailed information for a single bulb."""
    bulb = get_object_or_404(Bulb, pk=pk)
    return render(request, 'bulbs/bulb_detail.html', {'bulb': bulb})


def edit_bulb(request, pk):
    """Handle editing an existing bulb record."""
    bulb = get_object_or_404(Bulb, pk=pk)
    if request.method == 'POST':
        form = BulbForm(request.POST, request.FILES, instance=bulb)
        if form.is_valid():
            form.save()
            messages.success(request, 'Bulb updated successfully.')
            return redirect('bulbs:bulb_detail', pk=bulb.pk)
        messages.error(request, 'Please correct the errors below and try again.')
    else:
        form = BulbForm(instance=bulb)

    return render(request, 'bulbs/edit_bulb.html', {'form': form, 'bulb': bulb})


def delete_bulb(request, pk):
    """Confirm and delete a bulb record via POST."""
    bulb = get_object_or_404(Bulb, pk=pk)
    if request.method == 'POST':
        bulb_model = bulb.model
        bulb.delete()
        messages.success(request, f'Bulb "{bulb_model}" deleted successfully.')
        return redirect('bulbs:all_bulbs')

    return render(request, 'bulbs/delete_bulb.html', {'bulb': bulb})
