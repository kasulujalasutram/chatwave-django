from django.shortcuts import render

# Create your views here.
def chat_view(request):
    """Serves the single-page chat interface."""
    return render(request, 'chat/index.html')