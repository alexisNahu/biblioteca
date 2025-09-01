from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from apps.prestamos.models import Prestador
from apps.prestamos.forms import PrestadorForm
from django.shortcuts import render, redirect
from django.contrib import messages

@login_required
def create_prestador_view(request):
    if request.method == "POST":
        form = PrestadorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Prestador creado exitosamente')
            return redirect('list_prestador')
        else:
            messages.error(request, 'Error al crear el prestador')
            return redirect('create_prestador')
    else:
        form = PrestadorForm()

    return render(request, 'forms/prestador.html', {'form': form, 'modo': 'create'})


@login_required
def edit_prestador_view(request, id_prestador):
    prestador = get_object_or_404(Prestador, id=id_prestador)
    if request.method == "POST":
        form = PrestadorForm(request.POST, instance=prestador)
        if form.is_valid():
            form.save()
            messages.success(request, 'Prestador actualizado exitosamente')
            return redirect('list_prestador')
        else:
            messages.error(request, 'Error al actualizar el prestador')
            return redirect('edit_prestador', id_prestador=id_prestador)
    else:
        form = PrestadorForm(instance=prestador)

    return render(request, 'forms/prestador.html', {'form': form, 'modo': 'edit'})


@login_required
def delete_prestador_view(request, id_prestador):
    prestador = get_object_or_404(Prestador, id=id_prestador)
    prestador.delete()
    messages.success(request, 'Prestador eliminado exitosamente')
    return redirect('list_prestador')


@login_required
def list_prestador_view(request):
    prestadores_list = Prestador.objects.all()

    # --- FILTRO DE BÚSQUEDA ---
    search_query = request.GET.get('q', '')
    if search_query:
        prestadores_list = prestadores_list.filter(
            Q(nombre_apellido__icontains=search_query) |
            Q(cedula__icontains=search_query) |
            Q(telefono__icontains=search_query) |
            Q(carrera__nombre__icontains=search_query)
        )

    # --- FILTRO POR TIPO ---
    tipo = request.GET.get('tipo', '')
    if tipo:
        prestadores_list = prestadores_list.filter(tipo=tipo)

    # --- PAGINACIÓN ---
    paginator = Paginator(prestadores_list.order_by('nombre_apellido'), 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'lists/prestador.html',
        {
            'page_obj': page_obj,
            'search_query': search_query,
            'tipo': tipo,
        }
    )
