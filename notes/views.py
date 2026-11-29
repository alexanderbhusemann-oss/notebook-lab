import json
import logging
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import connection
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.views.decorators.debug import sensitive_post_parameters
from .models import Note
logger = logging.getLogger('notes.security')

@sensitive_post_parameters('password')
def register(request):
    error = ''
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        if not username or len(username) > 150 or User.objects.filter(username=username).exists():
            error = 'Choose a different username (1–150 characters).'
        else:
            # FLAW 4: create_user hashes passwords but does not validate strength
            # VULNERABLE 4 START
            pass
            # VULNERABLE 4 END
            # FIX 4 START
            # try:
            #     validate_password(password, user=User(username=username))
            # except ValidationError as exc:
            #     return render(request, 'notes/register.html', {'error': ' '.join(exc.messages)}, status=400)
            # FIX 4 END
            user = User.objects.create_user(username=username, password=password)
            login(request, user)
            return redirect('/')
    return render(request, 'notes/register.html', {'error': error})

@sensitive_post_parameters('password')
def signin(request):
    error = ''
    if request.method == 'POST':
        username = request.POST.get('username', '')
        user = authenticate(request, username=username, password=request.POST.get('password', ''))
        if user is not None:
            login(request, user)
            return redirect('/')
        # FLAW 5: failed authentication produces no security audit record
        # VULNERABLE 5 START
        pass
        # VULNERABLE 5 END
        # FIX 5 START
        # logger.warning(json.dumps({'event': 'login_failed', 'username': username[:150], 'source_ip': request.META.get('REMOTE_ADDR', '')}))
        # FIX 5 END
        error = 'Invalid username or password.'
    return render(request, 'notes/login.html', {'error': error})

@login_required
@require_POST
def signout(request):
    logout(request)
    return redirect('/login/')

@login_required
def home(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        body = request.POST.get('body', '')
        if title and len(title) <= 120:
            Note.objects.create(owner=request.user, title=title, body=body)
        return redirect('/')
    return render(request, 'notes/home.html', {'notes': Note.objects.filter(owner=request.user)})

@login_required
def detail(request, pk):
    # FLAW 1: login is checked; note ownership is not
    # VULNERABLE 1 START
    note = get_object_or_404(Note, pk=pk)
    # VULNERABLE 1 END
    # FIX 1 START
    # note = get_object_or_404(Note, pk=pk, owner=request.user)
    # FIX 1 END
    return render(request, 'notes/detail.html', {'note': note})

@login_required
def search(request):
    term = request.GET.get('q', '')
    # FLAW 2: untrusted text becomes SQL syntax
    # VULNERABLE 2 START
    with connection.cursor() as cursor:
        cursor.execute("SELECT id, title, body FROM notes_note WHERE owner_id = %s AND title LIKE '%%" + term + "%%'", [request.user.pk])
        rows = cursor.fetchall()
    # VULNERABLE 2 END
    # FIX 2 START
    # rows = list(Note.objects.filter(owner=request.user, title__icontains=term).values_list('id', 'title', 'body'))
    # FIX 2 END
    return render(request, 'notes/search.html', {'rows': rows, 'term': term})
