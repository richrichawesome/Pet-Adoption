# In petadoption/views.py
from django.shortcuts import redirect
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect

@require_POST
@csrf_protect
# In petadoption/views.py
def logout_view(request):
    request.session.flush()
    return redirect('/')  # This will take you to the homepage (login)