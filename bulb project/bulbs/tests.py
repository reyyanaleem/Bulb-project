from django.test import TestCase
from django.urls import reverse
from .models import Bulb


class AddBulbViewTests(TestCase):
    def test_add_bulb_get_renders_form(self):
        response = self.client.get(reverse('bulbs:add_bulb'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Add New Bulb')

    def test_add_bulb_post_valid_creates_record_and_redirects(self):
        data = {
            'model': 'EcoGlow LED 12W',
            'watt': 12,
            'shape': 'Round',
            'price': '4.99',
            'color': 'Warm White',
            'warranty_start': '2026-01-01',
            'warranty_end': '2028-01-01',
        }
        response = self.client.post(reverse('bulbs:add_bulb'), data)
        self.assertRedirects(response, reverse('bulbs:all_bulbs'))
        self.assertEqual(Bulb.objects.count(), 1)
        bulb = Bulb.objects.first()
        self.assertEqual(bulb.model, 'EcoGlow LED 12W')

    def test_add_bulb_post_invalid_warranty_dates_shows_error(self):
        data = {
            'model': 'Bad Warranty Bulb',
            'watt': 10,
            'shape': 'Spiral',
            'price': '3.50',
            'color': 'White',
            'warranty_start': '2026-06-01',
            'warranty_end': '2026-01-01',
        }
        response = self.client.post(reverse('bulbs:add_bulb'), data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Bulb.objects.count(), 0)


class BulbAPITests(TestCase):
    def setUp(self):
        from rest_framework.test import APIClient
        self.client = APIClient()
        self.bulb = Bulb.objects.create(
            model='EcoGlow LED 12W',
            watt=12,
            shape='Round',
            price='4.99',
            color='Warm White',
            warranty_start='2026-01-01',
            warranty_end='2028-01-01',
        )

    def test_api_list_bulbs(self):
        response = self.client.get('/api/bulbs/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

    def test_api_create_bulb(self):
        payload = {
            'model': 'SpiralSaver 20W',
            'watt': 20,
            'shape': 'Spiral',
            'price': '7.25',
            'color': 'Cool White',
            'warranty_start': '2026-01-01',
            'warranty_end': '2028-01-01',
        }
        response = self.client.post('/api/bulbs/', payload, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Bulb.objects.count(), 2)

    def test_api_create_bulb_invalid_warranty(self):
        payload = {
            'model': 'Invalid Bulb',
            'watt': 10,
            'shape': 'Round',
            'price': '3.00',
            'color': 'White',
            'warranty_start': '2026-06-01',
            'warranty_end': '2026-01-01',
        }
        response = self.client.post('/api/bulbs/', payload, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('warranty_end', response.json())

    def test_api_retrieve_update_delete_bulb(self):
        # Retrieve
        res_get = self.client.get(f'/api/bulbs/{self.bulb.pk}/')
        self.assertEqual(res_get.status_code, 200)
        self.assertEqual(res_get.json()['model'], 'EcoGlow LED 12W')

        # Update
        payload = {
            'model': 'EcoGlow LED 15W',
            'watt': 15,
            'shape': 'Globe',
            'price': '5.99',
            'color': 'White',
            'warranty_start': '2026-01-01',
            'warranty_end': '2029-01-01',
        }
        res_put = self.client.put(f'/api/bulbs/{self.bulb.pk}/', payload, format='json')
        self.assertEqual(res_put.status_code, 200)
        self.assertEqual(res_put.json()['model'], 'EcoGlow LED 15W')

        # Delete
        res_del = self.client.delete(f'/api/bulbs/{self.bulb.pk}/')
        self.assertEqual(res_del.status_code, 204)
        self.assertEqual(Bulb.objects.count(), 0)
        self.assertContains(response, 'Warranty end date cannot be earlier than warranty start date.')


class BulbListViewTests(TestCase):
    def setUp(self):
        Bulb.objects.create(
            model='EcoGlow LED 12W',
            watt=12,
            shape='Round',
            price='4.99',
            color='Warm White',
            warranty_start='2026-01-01',
            warranty_end='2028-01-01',
        )
        Bulb.objects.create(
            model='BrightTube 18W',
            watt=18,
            shape='Tube',
            price='8.50',
            color='Cool White',
            warranty_start='2026-01-01',
            warranty_end='2028-01-01',
        )

    def test_bulb_list_displays_all_bulbs(self):
        response = self.client.get(reverse('bulbs:all_bulbs'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'EcoGlow LED 12W')
        self.assertContains(response, 'BrightTube 18W')


class BulbDetailEditDeleteTests(TestCase):
    def setUp(self):
        self.bulb = Bulb.objects.create(
            model='EcoGlow LED 12W',
            watt=12,
            shape='Round',
            price='4.99',
            color='Warm White',
            warranty_start='2026-01-01',
            warranty_end='2028-01-01',
        )

    def test_bulb_detail_displays_bulb_info(self):
        response = self.client.get(reverse('bulbs:bulb_detail', args=[self.bulb.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'EcoGlow LED 12W')
        self.assertContains(response, '12 W')

    def test_edit_bulb_updates_record_and_redirects(self):
        data = {
            'model': 'EcoGlow LED 15W',
            'watt': 15,
            'shape': 'Globe',
            'price': '6.50',
            'color': 'White',
            'warranty_start': '2026-01-01',
            'warranty_end': '2029-01-01',
        }
        response = self.client.post(reverse('bulbs:edit_bulb', args=[self.bulb.pk]), data)
        self.assertRedirects(response, reverse('bulbs:bulb_detail', args=[self.bulb.pk]))
        self.bulb.refresh_from_db()
        self.assertEqual(self.bulb.model, 'EcoGlow LED 15W')
        self.assertEqual(self.bulb.watt, 15)

    def test_delete_bulb_get_does_not_delete(self):
        response = self.client.get(reverse('bulbs:delete_bulb', args=[self.bulb.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Bulb.objects.count(), 1)

    def test_delete_bulb_post_deletes_and_redirects(self):
        response = self.client.post(reverse('bulbs:delete_bulb', args=[self.bulb.pk]))
        self.assertRedirects(response, reverse('bulbs:all_bulbs'))
        self.assertEqual(Bulb.objects.count(), 0)


class BulbAPITests(TestCase):
    def setUp(self):
        from rest_framework.test import APIClient
        self.client = APIClient()
        self.bulb = Bulb.objects.create(
            model='EcoGlow LED 12W',
            watt=12,
            shape='Round',
            price='4.99',
            color='Warm White',
            warranty_start='2026-01-01',
            warranty_end='2028-01-01',
        )

    def test_api_list_bulbs(self):
        response = self.client.get('/api/bulbs/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

    def test_api_create_bulb(self):
        payload = {
            'model': 'SpiralSaver 20W',
            'watt': 20,
            'shape': 'Spiral',
            'price': '7.25',
            'color': 'Cool White',
            'warranty_start': '2026-01-01',
            'warranty_end': '2028-01-01',
        }
        response = self.client.post('/api/bulbs/', payload, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Bulb.objects.count(), 2)

    def test_api_create_bulb_invalid_warranty(self):
        payload = {
            'model': 'Invalid Bulb',
            'watt': 10,
            'shape': 'Round',
            'price': '3.00',
            'color': 'White',
            'warranty_start': '2026-06-01',
            'warranty_end': '2026-01-01',
        }
        response = self.client.post('/api/bulbs/', payload, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('warranty_end', response.json())

    def test_api_retrieve_update_delete_bulb(self):
        # Retrieve
        res_get = self.client.get(f'/api/bulbs/{self.bulb.pk}/')
        self.assertEqual(res_get.status_code, 200)
        self.assertEqual(res_get.json()['model'], 'EcoGlow LED 12W')

        # Update
        payload = {
            'model': 'EcoGlow LED 15W',
            'watt': 15,
            'shape': 'Globe',
            'price': '5.99',
            'color': 'White',
            'warranty_start': '2026-01-01',
            'warranty_end': '2029-01-01',
        }
        res_put = self.client.put(f'/api/bulbs/{self.bulb.pk}/', payload, format='json')
        self.assertEqual(res_put.status_code, 200)
        self.assertEqual(res_put.json()['model'], 'EcoGlow LED 15W')

        # Delete
        res_del = self.client.delete(f'/api/bulbs/{self.bulb.pk}/')
        self.assertEqual(res_del.status_code, 204)
        self.assertEqual(Bulb.objects.count(), 0)
        self.assertContains(response, '2 Products')

    def test_bulb_list_search_by_model_and_color(self):
        response = self.client.get(reverse('bulbs:all_bulbs'), {'q': 'EcoGlow'})
        self.assertContains(response, 'EcoGlow LED 12W')
        self.assertNotContains(response, 'BrightTube 18W')

        response = self.client.get(reverse('bulbs:all_bulbs'), {'q': 'Cool White'})
        self.assertNotContains(response, 'EcoGlow LED 12W')
        self.assertContains(response, 'BrightTube 18W')


class BulbDetailEditDeleteTests(TestCase):
    def setUp(self):
        self.bulb = Bulb.objects.create(
            model='EcoGlow LED 12W',
            watt=12,
            shape='Round',
            price='4.99',
            color='Warm White',
            warranty_start='2026-01-01',
            warranty_end='2028-01-01',
        )

    def test_bulb_detail_displays_bulb_info(self):
        response = self.client.get(reverse('bulbs:bulb_detail', args=[self.bulb.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'EcoGlow LED 12W')
        self.assertContains(response, '12 W')

    def test_edit_bulb_updates_record_and_redirects(self):
        data = {
            'model': 'EcoGlow LED 15W',
            'watt': 15,
            'shape': 'Globe',
            'price': '6.50',
            'color': 'White',
            'warranty_start': '2026-01-01',
            'warranty_end': '2029-01-01',
        }
        response = self.client.post(reverse('bulbs:edit_bulb', args=[self.bulb.pk]), data)
        self.assertRedirects(response, reverse('bulbs:bulb_detail', args=[self.bulb.pk]))
        self.bulb.refresh_from_db()
        self.assertEqual(self.bulb.model, 'EcoGlow LED 15W')
        self.assertEqual(self.bulb.watt, 15)

    def test_delete_bulb_get_does_not_delete(self):
        response = self.client.get(reverse('bulbs:delete_bulb', args=[self.bulb.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Bulb.objects.count(), 1)

    def test_delete_bulb_post_deletes_and_redirects(self):
        response = self.client.post(reverse('bulbs:delete_bulb', args=[self.bulb.pk]))
        self.assertRedirects(response, reverse('bulbs:all_bulbs'))
        self.assertEqual(Bulb.objects.count(), 0)


class BulbAPITests(TestCase):
    def setUp(self):
        from rest_framework.test import APIClient
        self.client = APIClient()
        self.bulb = Bulb.objects.create(
            model='EcoGlow LED 12W',
            watt=12,
            shape='Round',
            price='4.99',
            color='Warm White',
            warranty_start='2026-01-01',
            warranty_end='2028-01-01',
        )

    def test_api_list_bulbs(self):
        response = self.client.get('/api/bulbs/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

    def test_api_create_bulb(self):
        payload = {
            'model': 'SpiralSaver 20W',
            'watt': 20,
            'shape': 'Spiral',
            'price': '7.25',
            'color': 'Cool White',
            'warranty_start': '2026-01-01',
            'warranty_end': '2028-01-01',
        }
        response = self.client.post('/api/bulbs/', payload, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Bulb.objects.count(), 2)

    def test_api_create_bulb_invalid_warranty(self):
        payload = {
            'model': 'Invalid Bulb',
            'watt': 10,
            'shape': 'Round',
            'price': '3.00',
            'color': 'White',
            'warranty_start': '2026-06-01',
            'warranty_end': '2026-01-01',
        }
        response = self.client.post('/api/bulbs/', payload, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('warranty_end', response.json())

    def test_api_retrieve_update_delete_bulb(self):
        # Retrieve
        res_get = self.client.get(f'/api/bulbs/{self.bulb.pk}/')
        self.assertEqual(res_get.status_code, 200)
        self.assertEqual(res_get.json()['model'], 'EcoGlow LED 12W')

        # Update
        payload = {
            'model': 'EcoGlow LED 15W',
            'watt': 15,
            'shape': 'Globe',
            'price': '5.99',
            'color': 'White',
            'warranty_start': '2026-01-01',
            'warranty_end': '2029-01-01',
        }
        res_put = self.client.put(f'/api/bulbs/{self.bulb.pk}/', payload, format='json')
        self.assertEqual(res_put.status_code, 200)
        self.assertEqual(res_put.json()['model'], 'EcoGlow LED 15W')

        # Delete
        res_del = self.client.delete(f'/api/bulbs/{self.bulb.pk}/')
        self.assertEqual(res_del.status_code, 204)
        self.assertEqual(Bulb.objects.count(), 0)

    def test_bulb_list_filter_by_shape_and_watt(self):
        response = self.client.get(reverse('bulbs:all_bulbs'), {'shape': 'Tube', 'watt': '18'})
        self.assertNotContains(response, 'EcoGlow LED 12W')
        self.assertContains(response, 'BrightTube 18W')


class BulbDetailEditDeleteTests(TestCase):
    def setUp(self):
        self.bulb = Bulb.objects.create(
            model='EcoGlow LED 12W',
            watt=12,
            shape='Round',
            price='4.99',
            color='Warm White',
            warranty_start='2026-01-01',
            warranty_end='2028-01-01',
        )

    def test_bulb_detail_displays_bulb_info(self):
        response = self.client.get(reverse('bulbs:bulb_detail', args=[self.bulb.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'EcoGlow LED 12W')
        self.assertContains(response, '12 W')

    def test_edit_bulb_updates_record_and_redirects(self):
        data = {
            'model': 'EcoGlow LED 15W',
            'watt': 15,
            'shape': 'Globe',
            'price': '6.50',
            'color': 'White',
            'warranty_start': '2026-01-01',
            'warranty_end': '2029-01-01',
        }
        response = self.client.post(reverse('bulbs:edit_bulb', args=[self.bulb.pk]), data)
        self.assertRedirects(response, reverse('bulbs:bulb_detail', args=[self.bulb.pk]))
        self.bulb.refresh_from_db()
        self.assertEqual(self.bulb.model, 'EcoGlow LED 15W')
        self.assertEqual(self.bulb.watt, 15)

    def test_delete_bulb_get_does_not_delete(self):
        response = self.client.get(reverse('bulbs:delete_bulb', args=[self.bulb.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Bulb.objects.count(), 1)

    def test_delete_bulb_post_deletes_and_redirects(self):
        response = self.client.post(reverse('bulbs:delete_bulb', args=[self.bulb.pk]))
        self.assertRedirects(response, reverse('bulbs:all_bulbs'))
        self.assertEqual(Bulb.objects.count(), 0)


class BulbAPITests(TestCase):
    def setUp(self):
        from rest_framework.test import APIClient
        self.client = APIClient()
        self.bulb = Bulb.objects.create(
            model='EcoGlow LED 12W',
            watt=12,
            shape='Round',
            price='4.99',
            color='Warm White',
            warranty_start='2026-01-01',
            warranty_end='2028-01-01',
        )

    def test_api_list_bulbs(self):
        response = self.client.get('/api/bulbs/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

    def test_api_create_bulb(self):
        payload = {
            'model': 'SpiralSaver 20W',
            'watt': 20,
            'shape': 'Spiral',
            'price': '7.25',
            'color': 'Cool White',
            'warranty_start': '2026-01-01',
            'warranty_end': '2028-01-01',
        }
        response = self.client.post('/api/bulbs/', payload, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Bulb.objects.count(), 2)

    def test_api_create_bulb_invalid_warranty(self):
        payload = {
            'model': 'Invalid Bulb',
            'watt': 10,
            'shape': 'Round',
            'price': '3.00',
            'color': 'White',
            'warranty_start': '2026-06-01',
            'warranty_end': '2026-01-01',
        }
        response = self.client.post('/api/bulbs/', payload, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('warranty_end', response.json())

    def test_api_retrieve_update_delete_bulb(self):
        # Retrieve
        res_get = self.client.get(f'/api/bulbs/{self.bulb.pk}/')
        self.assertEqual(res_get.status_code, 200)
        self.assertEqual(res_get.json()['model'], 'EcoGlow LED 12W')

        # Update
        payload = {
            'model': 'EcoGlow LED 15W',
            'watt': 15,
            'shape': 'Globe',
            'price': '5.99',
            'color': 'White',
            'warranty_start': '2026-01-01',
            'warranty_end': '2029-01-01',
        }
        res_put = self.client.put(f'/api/bulbs/{self.bulb.pk}/', payload, format='json')
        self.assertEqual(res_put.status_code, 200)
        self.assertEqual(res_put.json()['model'], 'EcoGlow LED 15W')

        # Delete
        res_del = self.client.delete(f'/api/bulbs/{self.bulb.pk}/')
        self.assertEqual(res_del.status_code, 204)
        self.assertEqual(Bulb.objects.count(), 0)
