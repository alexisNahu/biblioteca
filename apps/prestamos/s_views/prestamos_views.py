from datetime import timedelta, date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect

from apps.inventario.models import Ejemplar
from apps.prestamos.forms import PrestamoForm, FinalizarPrestamoForm, FiltroFechaForm
from apps.prestamos.models import Prestamo, Bibliotecario
from django.core.paginator import Paginator
from django.db.models import Q


@login_required
def create_prestamo_view(request):
    """View to create a new loan (prestamo)."""
    if request.method == 'POST':
        form = PrestamoForm(request.POST)
        if form.is_valid():
            # Obtener los datos del formulario
            prestador = form.cleaned_data['prestador']
            obs = form.cleaned_data['obs']
            fecha_devolucion = form.cleaned_data['fecha_devolucion']
            # Obtener los ejemplares seleccionados
            ejemplares_seleccionados = form.cleaned_data['multiple_ejemplares']

            # Crear un préstamo por cada ejemplar
            for ejemplar in ejemplares_seleccionados:
                nuevo_prestamo = Prestamo(
                    ejemplar=ejemplar,
                    prestador=prestador,
                    obs=obs,
                    fecha_devolucion=fecha_devolucion
                )
                nuevo_prestamo.save()

                # Marcar el ejemplar como prestado
                ejemplar.prestado = True
                ejemplar.save()

            messages.success(request, f'Se crearon {len(ejemplares_seleccionados)} préstamos exitosamente.')
            return redirect('list_prestamos')
        else:
            messages.error(request, 'Por favor, corrija los errores en el formulario.')
    else:
        form = PrestamoForm()

    return render(request, 'forms/prestamo.html', {'form': form, 'modo': 'create'})

@login_required
def edit_prestamo_view(request, id_prestamo):
    """View to edit an existing loan (prestamo)."""
    prestamo = get_object_or_404(Prestamo, id=id_prestamo)
    if request.method == 'POST':
        form = PrestamoForm(request.POST, instance=prestamo)
        if form.is_valid():
            form.save()

            messages.success(request, "Préstamo actualizado correctamente.")
            return redirect('list_prestamos')
        else:
            messages.error(request, "Error al actualizar el préstamo. Revisa los datos ingresados.")
    else:
        form = PrestamoForm(instance=prestamo)

    return render(request, 'forms/prestamo.html', {'form': form, 'modo': 'edit'})


@login_required
def delete_prestamo_view(request, id_prestamo):
    """View to delete a loan (prestamo)."""
    prestamo = get_object_or_404(Prestamo, id=id_prestamo)
    prestamo.delete()  # Or set prestamo.status = 'deleted' for soft delete
    messages.success(request, 'Préstamo eliminado exitosamente')
    return redirect('list_prestamos')


@login_required
def finalizar_prestamo_view(request, id_prestamo):
    """View to finalize a loan: mark as returned or overdue."""
    prestamo = get_object_or_404(Prestamo, pk=id_prestamo)

    if request.method == 'POST':
        form = FinalizarPrestamoForm(request.POST)
        if form.is_valid():
            razon = form.cleaned_data['razon_finalizacion']
            observacion = form.cleaned_data['observacion']

            # If reason is "devuelto", mark as returned
            if razon.razon.lower() == 'devuelto':
                prestamo.marcar_como_devuelto(observaciones=observacion, razon_finalizacion=razon)
                prestamo.ejemplar.prestado = False
                prestamo.ejemplar.save()
            else:
                prestamo.marcar_como_moroso(razon_finalizacion=razon, observaciones=observacion)

            messages.success(request, f'Préstamo finalizado como {prestamo.estado}.')
            return redirect('list_prestamos')
    else:
        form = FinalizarPrestamoForm()

    return render(request, 'forms/finalizar_prestamo.html', {'form': form, 'prestamo': prestamo})


@login_required
def filtro_avanzado_view(request):
    form = FiltroFechaForm(request.GET or None)
    prestamos_list = Prestamo.objects.all()

    # --- Filtros rápidos que ya usa el listado normal ---
    search_query = request.GET.get('q', '')
    if search_query:
        prestamos_list = prestamos_list.filter(
            Q(prestador__nombre_apellido__icontains=search_query) |
            Q(bibliotecario__nombre_apellido__icontains=search_query) |
            Q(ejemplar__nombre__icontains=search_query) |
            Q(obs__icontains=search_query) |
            Q(prestador__cedula__icontains=search_query)
        )

    estado = request.GET.get('estado', '')
    if estado:
        prestamos_list = prestamos_list.filter(estado=estado)

    # --- Filtro avanzado por fecha ---
    if form.is_valid():
        filtro = form.cleaned_data.get("filtro")
        hoy = date.today()

        if filtro == "hoy":
            prestamos_list = prestamos_list.filter(fecha_prestamo=hoy)

        elif filtro == "ayer":
            prestamos_list = prestamos_list.filter(fecha_prestamo=hoy - timedelta(days=1))

        elif filtro == "semana":
            inicio_semana = hoy - timedelta(days=hoy.weekday())  # lunes
            prestamos_list = prestamos_list.filter(fecha_prestamo__gte=inicio_semana, fecha_prestamo__lte=hoy)

        elif filtro == "mes":
            inicio_mes = hoy.replace(day=1)
            prestamos_list = prestamos_list.filter(fecha_prestamo__gte=inicio_mes, fecha_prestamo__lte=hoy)

        elif filtro == "otro":
            fecha_inicio = form.cleaned_data.get("fecha_inicio")
            fecha_fin = form.cleaned_data.get("fecha_fin")
            if fecha_inicio and fecha_fin:
                prestamos_list = prestamos_list.filter(fecha_prestamo__range=(fecha_inicio, fecha_fin))

    # --- Paginación como en el listado normal ---
    paginator = Paginator(prestamos_list.order_by('-fecha_prestamo'), 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "lists/prestamos.html",
        {
            "form": form,
            "page_obj": page_obj,
            "search_query": search_query,
            "estado": estado,
        }
    )

@login_required
def list_prestamo_view(request):
    """View to list all loans (prestamos)."""
    prestamos_list = Prestamo.objects.all()

    # --- Search Filter ---
    search_query = request.GET.get('q', '')
    if search_query:
        prestamos_list = prestamos_list.filter(
            Q(prestador__nombre_apellido__icontains=search_query) |
            Q(bibliotecario__nombre_apellido__icontains=search_query) |
            Q(ejemplar__nombre__icontains=search_query) |  # Previously, libro__titulo
            Q(obs__icontains=search_query) |
            Q(prestador__cedula__icontains=search_query)
        )

    # --- Filter by Status ---
    estado = request.GET.get('estado', '')
    if estado:
        prestamos_list = prestamos_list.filter(estado=estado)

    # --- Pagination ---
    paginator = Paginator(prestamos_list.order_by('-fecha_prestamo'), 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'lists/prestamos.html',
        {
            'page_obj': page_obj,
            'search_query': search_query,
            'estado': estado,
        }
    )


@login_required
def list_prestamo_details(request, id_prestamo):
    """View to see the details of a specific loan."""
    prestamo = get_object_or_404(Prestamo, id=id_prestamo)
    libro = prestamo.ejemplar.libro

    return render(request, 'details/prestamos_detalles.html', {
        'prestamo': prestamo,
        'libro': libro,
    })
