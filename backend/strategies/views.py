from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import FakeBacktestRequestSerializer


class FakeBacktestView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = FakeBacktestRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        symbol = serializer.validated_data['symbol']

        return Response(
            {
                'status': 'completed',
                'profitPercent': 8.4,
                'maxDrawdown': -3.2,
                'tradesCount': 24,
                'winRate': 58,
                'trades': [
                    {
                        'date': '2026-06-01 10:00',
                        'action': 'BUY',
                        'symbol': symbol,
                        'price': 65000,
                        'result': '+1.2%',
                    },
                    {
                        'date': '2026-06-02 15:00',
                        'action': 'SELL',
                        'symbol': symbol,
                        'price': 66400,
                        'result': '+2.1%',
                    },
                ],
                'logs': [
                    'Backtest fake iniciado',
                    'Estrategia recibida como texto',
                    'No se ha ejecutado código real',
                    'Resultado simulado generado correctamente',
                ],
            }
        )
