from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q, Avg
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Category, Product, Comment
from .forms import ProductModelForm, OrderModelForm, CommentModelForm, ContactModelForm
from .utils import filter_by_price


def index(request, category_id=None):
    search_query = request.GET.get('q','')
    filter_type = request.GET.get('filter_type','')

    categories = Category.objects.all()

    if category_id:
        products = Product.objects.filter(category=category_id)
    else:
        products = Product.objects.all()

    if search_query:
        products = products.filter(Q(name__icontains=search_query) | Q(description__icontains=search_query))

    
    products = products.annotate(avg_rating=Avg('comments__rating'))
    products = filter_by_price(filter_type, products)

    context = {'categories': categories, 'products': products}
    return render(request, 'app/home.html', context)


def detail(request, product_id):
    product = get_object_or_404(Product.objects.annotate(avg_rating=Avg('comments__rating')), id=product_id)
    comments = product.comments.filter(is_handle=False)
    context = {'product': product, 'comments': comments}
    return render(request, 'app/detail.html', context)


@login_required(login_url='/admin/')
def create_product(request):
    if request.method == 'POST':
        form = ProductModelForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Product successfully created ")
            return redirect('app:create')
    else:
        form = ProductModelForm()
    return render(request,'app/create.html',{'form':form})


def delete_product(request, pk):
    product = get_object_or_404(Product, id=pk)
    product.delete()
    return redirect('app:index')


def update_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductModelForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('app:detail', product_id=pk)
    else:
        form = ProductModelForm(instance=product)
    return render(request,'app/update.html',{'form':form,'product':product})


def create_order(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = OrderModelForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.product = product
            if order.quantity > product.stock:
                messages.error(request,'Not enough quantity')
            else:
                product.stock -= order.quantity
                product.save()
                order.save()
                messages.success(request,'Order successfully sent ')
                return redirect('app:detail', product_id=pk)
    else:
        form = OrderModelForm()
    return render(request,'app/detail.html',{'form':form,'product':product})


def create_comment(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    if request.method == 'POST':
        form = CommentModelForm(request.POST, request.FILES)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.product = product
            comment.save()
            messages.success(request, "Your comment has been sent ")
    return redirect('app:detail', product_id=product_id)


def contact(request):
    if request.method == 'POST':
        form = ContactModelForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Your message has been sent ")
            return redirect('app:contact')
    else:
        form = ContactModelForm()
    return render(request,'app/contact.html',{'form':form})
