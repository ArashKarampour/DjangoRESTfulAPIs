from rest_framework import serializers
from store.models import Product

class ProductSerializer(serializers.ModelSerializer):
    class Meta: # this the Django REST framework convention class to look for the model and the fields to serialize see: https://www.django-rest-framework.org/api-guide/serializers/#modelserializer
        model = Product
        # fields = ('id', 'name', 'description', 'price', 'sale_start', 'sale_end')
        exclude = ['photo']
        # fields = '__all__' # to include all the fields of the model

    # overriding the to_representation method for changing the default serilization like adding new fields or slight change in serilization process see also : https://www.django-rest-framework.org/api-guide/serializers/#advanced-serializer-usage
    def to_representation(self, instance):
        data = super().to_representation(instance) # calling the parent class method to get the default serialized data
        # adding new fields to the serialized data:
        data['is_on-sale'] = instance.is_on_sale()
        data['current_price'] = instance.current_price()
        return data