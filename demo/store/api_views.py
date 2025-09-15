from rest_framework.generics import ListAPIView
from store.models import Product
from store.serializers import ProductSerializer
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter

class ProductListAPI(ListAPIView):
    queryset = Product.objects.all().using('readreplica')
    serializer_class = ProductSerializer
    # whith filters in djagno we can filter the results based on the fields of the model and see the results in the browsable API and in the url like this for example : http://127.0.0.1:8000/api/v1/products/?id=1
    filter_backends = (DjangoFilterBackend, SearchFilter)
    filterset_fields = ('id',) # <- use filterset_fields instead of filter_fields from djagno 3.9 and above
    search_fields = ('name', 'description') # <- this will add a search box in the browsable API and we can search for products by name or description (it actually kind of binds the search query to the name and description fields of the model)

    # we can also override the get_queryset method to filter the results based on some custom logic like this for example to filter the products that are on sale only
    def get_queryset(self):
        on_sale = self.request.query_params.get('on_sale')
        
        if on_sale is  None:
            return super().get_queryset()
        queryset = Product.objects.all().using('readreplica')
        if on_sale.lower() == 'true':
            from django.utils import timezone
            now = timezone.now()
            queryset = queryset.filter(sale_start__lte=now, sale_end__gte=now) # we should change a products sale_end to a future date to see the results
        return queryset

