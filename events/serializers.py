from rest_framework import serializers
from .models import Category, CustomUser, Event


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'email', 'first_name', 'last_name']


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']


class EventSerializer(serializers.ModelSerializer):
    category_detail = CategorySerializer(source='category', read_only=True)
    organizer_detail = UserSerializer(source='organizer', read_only=True)
    attendee_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            'id',
            'title',
            'description',
            'category',
            'category_detail',
            'organizer',
            'organizer_detail',
            'attendees',
            'attendee_count',
            'price',
            'max_capacity',
            'start_date',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def get_attendee_count(self, obj):
        return obj.attendees.count()

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Price cannot be negative.")
        return value

    def validate_max_capacity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Max capacity must be greater than zero.")
        return value