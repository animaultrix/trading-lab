from rest_framework import status
from rest_framework.test import APITestCase


class FakeBacktestTests(APITestCase):
    url = '/api/backtest/fake/'
    payload = {
        'mode': 'historical',
        'exchange': 'Binance',
        'symbol': 'BTC/USDT',
        'timeframe': '1h',
        'capital': 1000,
        'risk': 1,
        'commission': 0.1,
        'strategyCode': 'if sma20 > sma50: buy(0.10)',
    }

    def test_returns_fake_backtest_results(self):
        response = self.client.post(self.url, self.payload, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'completed')
        self.assertEqual(response.data['tradesCount'], 24)
        self.assertEqual(response.data['trades'][0]['symbol'], 'BTC/USDT')
        self.assertIn(
            'No se ha ejecutado código real',
            response.data['logs'],
        )

    def test_rejects_incomplete_payload(self):
        response = self.client.post(
            self.url,
            {'mode': 'historical'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_rejects_get_requests(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def test_allows_local_frontend_origin(self):
        response = self.client.options(
            self.url,
            HTTP_ORIGIN='http://localhost:3000',
            HTTP_ACCESS_CONTROL_REQUEST_METHOD='POST',
        )

        self.assertEqual(
            response.headers['Access-Control-Allow-Origin'],
            'http://localhost:3000',
        )
