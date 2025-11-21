def filter_by_price(filter_type : str, products = None):
    if filter_type == 'expensive':
        return products.order_by('-price')
    elif filter_type == 'cheap':
        return products.order_by('price')
    else:
        return products.all()
