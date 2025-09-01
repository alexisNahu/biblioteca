from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib import messages
from apps.inventario.models import Libro
from apps.inventario.forms import LibroForm


@login_required
def create_libro_view(request):
    if request.method == "POST":
        form = LibroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Libro creado exitosamente')
            return redirect('list_libros')
        else:
            messages.error(request, 'Error al crear el libro')
            return redirect('create_libro')
    else:
        form = LibroForm()

    return render(request, 'forms/libros.html', {'form': form, 'modo': 'create'})


@login_required
def edit_libro_view(request, id_libro):
    libro = get_object_or_404(Libro, id=id_libro)
    if request.method == "POST":
        form = LibroForm(request.POST, instance=libro)
        if form.is_valid():
            form.save()
            messages.success(request, 'Libro actualizado exitosamente')
            return redirect('list_libros')
        else:
            messages.error(request, 'Error al actualizar el libro')
            return redirect('edit_libro', id_libro=id_libro)
    else:
        form = LibroForm(instance=libro)

    return render(request, 'forms/libros.html', {'form': form, 'modo': 'edit'})


@login_required
def delete_libro_view(request, id_libro):
    libro = get_object_or_404(Libro, id=id_libro)
    libro.delete()
    messages.success(request, 'Libro eliminado exitosamente')
    return redirect('list_libros')


@login_required
def list_libro_view(request):
    libros_list = Libro.objects.all()

    # --- FILTRO DE BÚSQUEDA ---
    search_query = request.GET.get('q', '')
    if search_query:
        libros_list = libros_list.filter(
            Q(titulo__icontains=search_query) |
            Q(autor__icontains=search_query) |
            Q(editorial__icontains=search_query) |
            Q(isbn__icontains=search_query)
        )

    # --- FILTRO POR DISPONIBILIDAD ---
    disponibilidad = request.GET.get('disponibilidad', '')
    if disponibilidad == '1':  # Solo disponibles
        libros_list = libros_list.filter(disponibilidad=True)
    elif disponibilidad == '0':  # Solo no disponibles
        libros_list = libros_list.filter(disponibilidad=False)

    # --- PAGINACIÓN ---
    paginator = Paginator(libros_list.order_by('titulo'), 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'lists/libros.html',
        {
            'page_obj': page_obj,
            'search_query': search_query,
            'disponibilidad': disponibilidad,
        }
    )

@login_required
def list_libro_details(request, id_libro):
    libro = get_object_or_404(Libro, id=id_libro)

    return render(request, 'details/libros_detalles.html', {
        'libro': libro,
    })