from rest_framework import serializers
from store.models import Product, ShoppingCartItem

class ProductSerializer(serializers.ModelSerializer):

    # another way to add new fields to the serialized data instead of overriding the to_representation method:
    # product_name = serializers.CharField(source='name') # renaming the name field to product_name in the serialized data using source attribute : see also https://chatgpt.com/share/68dcfa30-a758-8002-8d0e-764a21648d30
    is_on_sale = serializers.BooleanField(read_only=True) # read_only means that this field will not be used when creating or updating a product
    current_price = serializers.FloatField(read_only=True)
    # description = serializers.CharField(required=False, allow_blank=True, max_length=1000) # making description field optional and allowing blank values
    description = serializers.CharField(required=True, allow_blank=False , min_length=2 , max_length=1000)
    cart_items = serializers.SerializerMethodField() # adding a new field to show how many cart items are associated with this product using SerializerMethodField see also : https://www.django-rest-framework.org/api-guide/fields/#serializermethodfield
    # price = serializers.FloatField(min_value=1.00, max_value=100000.00)
    price = serializers.DecimalField(
        min_value=1, max_value=100000, 
        max_digits=None, decimal_places=2
        ) # using DecimalField for more precise representation of price values
    
    # adding photo to the serializer
    photo = serializers.ImageField(required=False, allow_null=True)
    warranty = serializers.FileField(write_only=True, required=False) # adding a file field to upload warranty document for the product, write_only means that this field will not be included in the serialized data when retrieving a product in other words it will be used only when creating or updating a product but it won't be saved in the database as it is not a field in the model. But this could be combined with the update or create methods to save the file somewhere else or to show in the response after uploading it. see the update method below for an example of how to use it.

    class Meta: # this the Django REST framework convention class to look for the model and the fields to serialize see: https://www.django-rest-framework.org/api-guide/serializers/#modelserializer
        model = Product
        # fields = ('id', 'name', 'description', 'price', 'sale_start', 'sale_end')
        # exclude = ['photo']
        fields = '__all__' # to include all the fields of the model

    # # overriding the to_representation method for changing the default serilization like adding new fields or slight change in serilization process see also : https://www.django-rest-framework.org/api-guide/serializers/#advanced-serializer-usage
    # def to_representation(self, instance):
    #     data = super().to_representation(instance) # calling the parent class method to get the default serialized data
    #     # adding new fields to the serialized data:
    #     data['is_on-sale'] = instance.is_on_sale()
    #     data['current_price'] = instance.current_price()
    #     return data
    
    def get_cart_items(self, obj):
        items = ShoppingCartItem.objects.filter(product=obj)
        return CartItemSerializer(items, many=True).data # with many it means items is a list not just an item and the data returns the result as dict usually or see :https://chatgpt.com/share/68dd02fd-ae8c-8002-8cbf-397b58d01a20
    
# overriding the update method to handle the warranty file upload and append its content to the description field of the product instance
# the validated_data parameter contains the data that has been validated by the serializer including the warranty file if it was uploaded
    def update(self, instance, validated_data): 
        if validated_data.get('warranty', None): # checking if the warranty file was uploaded if it was not uploaded it will be None
            instance.description += "\n\nWarranty document Infromation:\n"
            instance.description += b'; '.join(validated_data['warranty'].readlines()).decode() # reading the uploaded file and appending its content to the description field of the product instance (reading bytes and joining with bytes and then decoding to string)
        return super().update(instance, validated_data)
    
    def create(self, validated_data):
        validated_data.pop('warranty', None)  # removing the warranty field from the validated_data dictionary as it is not a field in the Product model None is added to avoid KeyError if warranty is not provided
        return Product.objects.create(**validated_data)

class CartItemSerializer(serializers.ModelSerializer):

    quantity = serializers.IntegerField(min_value=1, max_value=100) # adding validation to the quantity field

    class Meta:
        model = ShoppingCartItem
        fields = "__all__"

# creating a serializer with composite fields not directly related to a model: https://www.django-rest-framework.org/api-guide/fields/#composite-fields
class ProductStatSerializer(serializers.Serializer): # using Serializer class instead of ModelSerializer when we don't have a model to serialize see also : https://www.django-rest-framework.org/api-guide/serializers/#serializer
    stats = serializers.DictField(child=serializers.ListField(child=serializers.IntegerField())) # this will serialize a dictionary with string keys and list of integers as values
# Note: The keys in DictField are always assumed to be string values.
# the result will look like this : {"stats": {"2023-10-01": [5, 10, 15], "2023-10-02": [3, 6, 9]}} if we set the keys to be date strings and the values to be list of integers
# see api_views.py to see how to use this serializer
