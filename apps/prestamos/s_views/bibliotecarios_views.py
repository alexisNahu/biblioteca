from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from apps.prestamos.models import Bibliotecario
from apps.prestamos.forms import BibliotecarioForm
from django.contrib import messages

@login_required
def create_bibliotecario_view(request):
    if request.method == "POST":
        form = BibliotecarioForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.pop('username')
            password = form.cleaned_data.pop('password')

            # Crear usuario Django
            user = User.objects.create_user(username=username, password=password)

            # Crear bibliotecario
            bibliotecario = form.save(commit=False)
            bibliotecario.usuario = user
            bibliotecario.save()

            messages.success(request, 'Bibliotecario creado exitosamente')
            return redirect('list_bibliotecario')
    else:
        form = BibliotecarioForm()

    return render(request, 'forms/bibliotecario.html', {'form': form, 'modo': 'create'})


@login_required
def edit_bibliotecario_view(request, id_bibliotecario):
    bibliotecario = get_object_or_404(Bibliotecario, id=id_bibliotecario)
    if request.method == "POST":
        form = BibliotecarioForm(request.POST, instance=bibliotecario)
        if form.is_valid():
            form.save()
            messages.success(request, 'Bibliotecario actualizado exitosamente')
            return redirect('list_bibliotecario')
        else:
            messages.error(request, 'Error al actualizar el bibliotecario')
            return redirect('edit_bibliotecario', id_bibliotecario=id_bibliotecario)
    else:
        form = BibliotecarioForm(instance=bibliotecario)

    return render(request, 'forms/bibliotecario.html', {'form': form, 'modo': 'edit'})


@login_required
def delete_bibliotecario_view(request, id_bibliotecario):
    bibliotecario = get_object_or_404(Bibliotecario, id=id_bibliotecario)
    bibliotecario.delete()
    messages.success(request, 'Bibliotecario eliminado exitosamente')
    return redirect('list_bibliotecario')


@login_required
def list_bibliotecario_view(request):
    bibliotecarios_list = Bibliotecario.objects.all()

    # --- FILTRO DE BÚSQUEDA ---
    search_query = request.GET.get('q', '')
    if search_query:
        bibliotecarios_list = bibliotecarios_list.filter(
            Q(nombre_apellido__icontains=search_query) |
            Q(cedula__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(telefono__icontains=search_query) |
            Q(horario__icontains=search_query) |
            Q(email__icontains=search_query)
        )

    # --- FILTRO POR HORARIO (ejemplo de filtro adicional) ---
    horario = request.GET.get('horario', '')
    if horario:
        bibliotecarios_list = bibliotecarios_list.filter(horario__icontains=horario)

    # --- PAGINACIÓN ---
    paginator = Paginator(bibliotecarios_list.order_by('nombre_apellido'), 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'lists/bibliotecario.html',
        {
            'page_obj': page_obj,
            'search_query': search_query,
            'horario': horario,
        }
    )
