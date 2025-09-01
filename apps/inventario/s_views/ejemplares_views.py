from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib import messages
from apps.inventario.models import Ejemplar
from apps.inventario.forms import EjemplarForm

@login_required
def create_ejemplar_view(request):
    if request.method == "POST":
        form = EjemplarForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Ejemplar creado exitosamente')
            return redirect('list_ejemplares')
        else:
            messages.error(request, 'Error al crear el ejemplar')
            return redirect('create_ejemplar')
    else:
        form = EjemplarForm()

    return render(request, 'forms/ejemplar.html', {'form': form, 'modo': 'create'})


@login_required
def edit_ejemplar_view(request, id_ejemplar):
    ejemplar = get_object_or_404(Ejemplar, id=id_ejemplar)
    if request.method == "POST":
        form = EjemplarForm(request.POST, instance=ejemplar)
        if form.is_valid():
            form.save()
            messages.success(request, 'Ejemplar actualizado exitosamente')
            return redirect('list_ejemplares')
        else:
            messages.error(request, 'Error al actualizar el ejemplar')
            return redirect('edit_ejemplar', id_ejemplar=id_ejemplar)
    else:
        form = EjemplarForm(instance=ejemplar)

    return render(request, 'forms/ejemplar.html', {'form': form, 'modo': 'edit'})


@login_required
def delete_ejemplar_view(request, id_ejemplar):
    ejemplar = get_object_or_404(Ejemplar, id=id_ejemplar)
    ejemplar.delete()
    messages.success(request, 'Ejemplar eliminado exitosamente')
    return redirect('list_ejemplares')


@login_required
def list_ejemplar_view(request):
    ejemplares_list = Ejemplar.objects.select_related('libro').all()

    # --- FILTRO DE BÚSQUEDA ---
    search_query = request.GET.get('q', '')
    if search_query:
        ejemplares_list = ejemplares_list.filter(
            Q(num_inventario__icontains=search_query) |
            Q(nombre__icontains=search_query) |
            Q(libro__titulo__icontains=search_query) |
            Q(libro__autor__icontains=search_query)
        )

    # --- FILTRO POR ESTADO DE CONSERVACIÓN ---
    estado = request.GET.get('estado', '')
    if estado:
        ejemplares_list = ejemplares_list.filter(estado_conservacion=estado)

    # --- FILTRO POR DISPONIBILIDAD (PRESTADO / NO PRESTADO) ---
    prestado = request.GET.get('prestado', '')
    if prestado == '1':
        ejemplares_list = ejemplares_list.filter(prestado=True)
    elif prestado == '0':
        ejemplares_list = ejemplares_list.filter(prestado=False)

    # --- PAGINACIÓN ---
    paginator = Paginator(ejemplares_list.order_by('num_inventario'), 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'lists/ejemplar.html',
        {
            'page_obj': page_obj,
            'search_query': search_query,
            'estado': estado,
            'prestado': prestado,
        }
    )
