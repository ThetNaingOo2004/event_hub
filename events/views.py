from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Category, Event
from .serializers import CategorySerializer, EventSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer
    filterset_fields = ['category__slug', 'is_active', 'organizer']
    search_fields = ['title', 'description', 'category__name']
    ordering_fields = ['price', 'start_date', 'created_at']

    def get_queryset(self):
        return (
            Event.objects.select_related('category', 'organizer')
            .prefetch_related('attendees')
        )

    @action(detail=False, methods=['get'], url_path='active')
    def active_events(self, request):
        queryset = Event.objects.active_with_details()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='affordable-or-webdev')
    def affordable_or_webdev(self, request):
        queryset = Event.objects.affordable_or_webdev()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='over-capacity')
    def over_capacity(self, request):
        queryset = Event.objects.over_capacity()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)