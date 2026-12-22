from rest_framework import generics
from .models import Bulb
from .serializers import BulbSerializer


class BulbListCreateAPIView(generics.ListCreateAPIView):
    """GET: List all bulbs. POST: Create a new bulb."""

    queryset = Bulb.objects.all()
    serializer_class = BulbSerializer


class BulbRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """GET: Retrieve a bulb. PUT/PATCH: Update a bulb. DELETE: Delete a bulb."""

    queryset = Bulb.objects.all()
    serializer_class = BulbSerializer
