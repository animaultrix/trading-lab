from rest_framework import serializers


class FakeBacktestRequestSerializer(serializers.Serializer):
    mode = serializers.ChoiceField(choices=['historical'])
    exchange = serializers.CharField(max_length=100)
    symbol = serializers.CharField(max_length=50)
    timeframe = serializers.CharField(max_length=20)
    capital = serializers.FloatField(min_value=0.01)
    risk = serializers.FloatField(min_value=0, max_value=100)
    commission = serializers.FloatField(min_value=0, max_value=100)
    strategyCode = serializers.CharField(
        max_length=100_000,
        trim_whitespace=False,
    )
