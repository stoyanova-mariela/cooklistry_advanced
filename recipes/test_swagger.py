from django.test import SimpleTestCase
from django.urls import reverse


class SwaggerTests(SimpleTestCase):
    def test_swagger_ui_is_accessible(self):
        response = self.client.get(reverse('swagger-ui'))
        self.assertEqual(response.status_code, 200)

    def test_openapi_schema_is_accessible(self):
        response = self.client.get(reverse('schema'))
        self.assertEqual(response.status_code, 200)

    def test_schema_contains_recipe_endpoints(self):
        response = self.client.get(reverse('schema'))
        paths = response.data['paths']

        self.assertIn('/api/recipes/', paths)
        self.assertIn('/api/recipes/{id}/', paths)

    def test_recipe_detail_documents_404_response(self):
        response = self.client.get(reverse('schema'))
        responses = response.data['paths']['/api/recipes/{id}/']['get']['responses']

        self.assertIn('200', responses)
        self.assertIn('404', responses)