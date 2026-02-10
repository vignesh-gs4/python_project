from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from .models import SearchHistory
from .utils import serpapi_prices
from .forms import SignUpForm

def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('index')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})

from django.core.paginator import Paginator

from django.contrib import messages

def index(request):
    result = None
    if request.method == "POST" or request.GET.get('product'):
        # Handle both POST (new search) and GET (pagination)
        product = request.POST.get("product") or request.GET.get('product')
        
        if product:
            # ✅ Restrict Search to Logged-in Users
            if not request.user.is_authenticated:
                messages.error(request, "Please Login or Signup to search for products!")
                return render(request, 'core/index.html', {'result': None})

            # Save search history only on new search (POST)
            if request.method == "POST":
                SearchHistory.objects.create(user=request.user, query=product)
            
            # Fetch prices
            prices_list = serpapi_prices(product)

            lowest_price = None
            if prices_list and prices_list[0]["price_value"]:
                lowest_price = prices_list[0]["price_value"]

            # Pagination
            paginator = Paginator(prices_list, 10) 
            page_number = request.GET.get('page')
            page_obj = paginator.get_page(page_number)

            result = {
                "product": product,
                "prices": page_obj, 
                "lowest_price": lowest_price,
                "paginator": paginator
            }

    return render(request, 'core/index.html', {'result': result})

@login_required
def history_view(request):
    history = SearchHistory.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'core/history.html', {'history': history})

