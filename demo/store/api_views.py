from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView, CreateAPIView, DestroyAPIView, RetrieveAPIView, UpdateAPIView, RetrieveUpdateDestroyAPIView, GenericAPIView
from rest_framework.response import Response
from store.models import Product
from store.serializers import ProductSerializer, ProductStatSerializer
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter

# we have 3 types of pagination in DRF : PageNumberPagination, LimitOffsetPagination, CursorPagination
from rest_framework.pagination import LimitOffsetPagination, PageNumberPagination, CursorPagination
# it works like this : http://localhost:8000/api/v1/products/?limit=2&offset=2 limit means how many results to return and offset means how many results to skip
class PaginationProductsLimitOffset(LimitOffsetPagination):
    default_limit = 10
    max_limit = 100
    # limit_query_param = 'limit' # allow the client to set the limit using this query parameter
    # offset_query_param = 'offset' # allow the client to set the offset using this query parameter

# it works like this : http://localhost:8000/api/v1/products/?page=1&page_size=2 page is the page number and page_size is how many results to return per page
class PaginationProductsPageNumber(PageNumberPagination):
    page_size = 10 # default page size
    page_size_query_param = 'page_size' # allow the client to set the page size using this query parameter
    max_page_size = 100     # maximum page size that the client can set
    # page_query_param = 'page' # allow the client to set the page number using this query parameter

# 3 steps to use cursor pagination :
# 1. add ordering field to the model (by default it is created field in the model)
# 2. use migrate and makemigrations commands to create the ordering field in the database and set default for created
# 3. add the class below and set the pagination_class in the view to use it
#  read how to use it and more options here : https://www.django-rest-framework.org/api-guide/pagination/#cursorpagination
# also see the pdf for pagination saved from the linkedin learning course
class ProductsPaginationCursor(CursorPagination): # read more about it here : https://www.django-rest-framework.org/api-guide/pagination/#cursorpagination .Also see this for more explaination: https://medium.com/@KaziMushfiq1234/cursorpagination-in-django-rest-framework-80663ed60648 and also see this to know how to use it with frontend framwork like angular: https://chatgpt.com/share/68d3dc29-fc90-8002-807c-9742ac722f23
    page_size = 10
    # ordering = 'id' # we can order the results by any field of the model, in this case we are ordering by id
    # cursor_query_param = 'cursor' # allow the client to set the cursor using this query parameter

# listing products using ListAPIView (get request)
class ProductListAPI(ListAPIView):
    queryset = Product.objects.all()#.using('readreplica') # we are using a read replica database to offload read operations from the primary database
    serializer_class = ProductSerializer
    # whith filters in djagno we can filter the results based on the fields of the model and see the results in the browsable API and in the url like this for example : http://127.0.0.1:8000/api/v1/products/?id=1
    filter_backends = (DjangoFilterBackend, SearchFilter)
    filterset_fields = ('id',) # <- use filterset_fields instead of filter_fields from djagno 3.9 and above
    search_fields = ('name', 'description') # <- this will add a search box in the browsable API and we can search for products by name or description (it actually kind of binds the search query to the name and description fields of the model)
    # pagination_class = PaginationProductsLimitOffset
    pagination_class = PaginationProductsPageNumber

    # we can also override the get_queryset method to filter the results based on some custom logic like this for example to filter the products that are on sale only
    def get_queryset(self):
        on_sale = self.request.query_params.get('on_sale')
        
        if on_sale is  None:
            return super().get_queryset()
        queryset = Product.objects.all()#.using('readreplica') # we are using a read replica database to offload read operations from the primary database
        if on_sale.lower() == 'true':
            from django.utils import timezone
            now = timezone.now()
            queryset = queryset.filter(sale_start__lte=now, sale_end__gte=now) # we should change a products sale_end to a future date to see the results
        return queryset

# adding a new product using CreateAPIView (post request)
class ProductCreateAPI(CreateAPIView):
    serializer_class = ProductSerializer

    # overriding the create method to add custom validation like this for example to validate that the price is greater than 0.0  
    def create(self, request, *args, **kwargs):
        try:
            price = request.data.get('price')
            if price is not None and float(price) <= 0.0:
                raise ValidationError({'price': 'Price must be greater than $0.0.'})
        except ValueError: # to catch the error if the price is not a valid number so the request doesn't fail with 500 internal server error if request.data.get('price') is not a number (is not there)
            raise ValidationError({'price': 'Price must be a valid number.'})
    
        return super().create(request, *args, **kwargs)
    
# deleting a product using DestroyAPIView (delete request)
class ProductDeleteAPI(DestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    lookup_field = 'id'

    # overriding the delete method to clear the cache after deleting a product if the cache is used to store the product list
    def delete(self, request, *args, **kwargs):
        product_id = request.data.get('id')
        response = super().delete(request, *args, **kwargs)
        if response.status_code == 204: # if the product was deleted successfully delete the cache for that product
            from django.core.cache import cache
            cache.delete(f'product_data_{product_id}')
        return response # if the the product was delete the content will be empty with 204 status code
    
# getting a single product using RetrieveAPIView (get request)
class ProductDetailAPI(RetrieveAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    lookup_field = 'id'


    # overriding the get method to use cache to store the product data if the cache is used to store the product list
    def get(self, request, *args, **kwargs):
        product_id = request.data.get('id')
        from django.core.cache import cache
        # product_data = cache.get(f'product_data_{product_id}')
        # if product_data is not None:
        #     return Response(product_data)
        response = super().get(request, *args, **kwargs)
        if response.status_code == 200:
            cache.set(f'product_data_{product_id}', response.data, timeout=60*15) # cache the product data for 15 minutes
        return response

class ProductUpdateAPI(UpdateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    lookup_field = 'id'

    def update(self, request, *args, **kwargs):
        try:
            price = request.data.get('price')
            if price is not None and float(price) <= 0.0:
                raise ValidationError({'price': 'Price must be greater than $0.0.'})
        except ValueError: # to catch the error if the price is not a valid number so the request doesn't fail with 500 internal server error if request.data.get('price') is not a number (is not there)
            raise ValidationError({'price': 'Price must be a valid number.'})
    
        return super().update(request, *args, **kwargs)
    

class ProductRetrieveUpdateDestroyAPI(RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    lookup_field = 'id'

    def delete(self, request, *args, **kwargs): # this is the same code as in the ProductDeleteAPI class above
        product_id = request.data.get('id')
        response = super().delete(request, *args, **kwargs)
        if response.status_code == 204: 
            from django.core.cache import cache
            cache.delete(f'product_data_{product_id}')
        return response
    
    def update(self, request, *args, **kwargs):
        response = super().update(request, *args, **kwargs)
        if response.status_code == 200:
            product = response.data
            from django.core.cache import cache
            cache.set(f'product_data_{product['id']}', {
                'id': product['id'],
                'name': product['name'],
                'description': product['description'],
                'price': product['price'],
            }, timeout=60*15) # update the cache for that product for 15 minutes

        return response
    
# see this how the api views are created by extending the GenericAPIView and mixins : https://chatgpt.com/share/68ecbdd5-db50-8002-8c6c-62ff2ac1ec19 , https://www.django-rest-framework.org/api-guide/generic-views/#concrete-view-classes
# you also check and see each of the CreateAPIView, ListAPIView, RetrieveAPIView, UpdateAPIView, DestroyAPIView, RetrieveUpdateDestroyAPIView classes to see how they are implemented by extending the GenericAPIView and mixins
class ProductStatsAPI(GenericAPIView):
    serializer_class = ProductStatSerializer
    lookup_field = 'id'
    queryset = Product.objects.all()

    def get(self, request, format=None, id=None): # it allways returns the same thing for all products
        product = self.get_object()
        serializer = ProductStatSerializer({
            'stats': {
                '2023-10-01': [5, 10, 15],
                '2023-10-02': [3, 6, 9]
            }
        })
        return Response(serializer.data)

