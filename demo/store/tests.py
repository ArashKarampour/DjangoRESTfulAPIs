# for tests just change the database to sqlite3 in settings.py for tests to run without needing a postgres database with erros for id sequence problems
# check this one could be a possible fix for postgres tests problems for id sequence error : https://forum.codewithmosh.com/t/django-saving-objects/12511/10 :
# check this in postgresql: select setval(‘store_product_id_seq’, (select max(id) from store_product), true);
from rest_framework.test import APITestCase

from store.models import Product

class ProductCreateTestCase(APITestCase):
    def test_create_product(self):
        initial_product_count = Product.objects.count()
        product_attrs = {
            'name': 'New Product',
            'description': 'Awesome product',
            'price': '123.45',
        }
        response = self.client.post('/api/v1/products/new', product_attrs)
        if response.status_code != 201:
            print(response.data)
        self.assertEqual(
            Product.objects.count(),
            initial_product_count + 1,
        )
        for attr, expected_value in product_attrs.items():
            self.assertEqual(response.data[attr], expected_value)
        self.assertEqual(response.data['is_on_sale'], False)
        self.assertEqual(
            response.data['current_price'],
            float(product_attrs['price']),
        )


class ProductDestroyTestCase(APITestCase):
    def test_delete_product(self):
        initial_product_count = Product.objects.count()
        product_id = Product.objects.first().id
        response = self.client.delete(f'/api/v1/products/{product_id}/delete')
        if response.status_code != 204:
            print(response.data)
        
        self.assertEqual(
            Product.objects.count(),
            initial_product_count - 1,
        )
        self.assertFalse(
            Product.objects.filter(id=product_id).exists()
        )
        # or like this too assure the deleted product is deleted
        self.assertRaises(Product.DoesNotExist, Product.objects.get, id=product_id)


# see: https://chatgpt.com/share/68f0cb6d-0c68-8002-8857-30ae5b8b8360
# | Context         | Representation |
# | --------------- | -------------- |
# | Python object   | `None`         |
# | Database column | `NULL`         |
# | JSON / API      | `null`         |

class ProductListTestCase(APITestCase):
    def test_list_products(self):
        prodcut_counts = Product.objects.count()
        response = self.client.get('/api/v1/products/')
        self.assertIsNone(response.data['next'])
        self.assertIsNone(response.data['previous'])
        self.assertEqual(response.data['count'], prodcut_counts)
        self.assertEqual(len(response.data['results']), prodcut_counts)

class ProductUpdateTestCase(APITestCase):
    def test_update_product(self):
        product = Product.objects.first()
        response = self.client.patch(
            f'/api/v1/products/{product.id}/update',
            {
                'name' : 'updated Product Name',
                'description' : 'updated description',
                'price' : '543.21',
            }, 
            format='json')
        # print(response.data)
        self.assertEqual(response.data['name'], 'updated Product Name')

# With DRF serializers:
# PUT → uses serializer.update(instance, validated_data) expecting all fields.
# PATCH → uses serializer.update(instance, validated_data) but partial=True, allowing missing fields to stay unchanged.

