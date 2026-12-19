from django.conf import settings
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.db.models import Count, F, Q


class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email field must be set.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractUser):
    username = None
    email = models.EmailField(unique=True, db_index=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    def __str__(self):
        return self.email


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, db_index=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class EventQuerySet(models.QuerySet):
    def active_with_details(self):
        """Resolves N+1 queries for category, organizer (JOIN), and attendees (prefetch)."""
        return (
            self.filter(is_active=True)
            .select_related('category', 'organizer')
            .prefetch_related('attendees')
        )

    def affordable_or_webdev(self):
        """Events where price < $50.00 OR category slug is 'webdev'."""
        return self.filter(
            Q(price__lt=50.00) | Q(category__slug='webdev')
        ).select_related('category', 'organizer').prefetch_related('attendees')

    def over_capacity(self):
        """Events where registered attendees exceed max_capacity."""
        return (
            self.annotate(registered_count=Count('attendees'))
            .filter(registered_count__gt=F('max_capacity'))
            .select_related('category', 'organizer')
            .prefetch_related('attendees')
        )


class EventManager(models.Manager):
    def get_queryset(self):
        return EventQuerySet(self.model, using=self._db)

    def active_with_details(self):
        return self.get_queryset().active_with_details()

    def affordable_or_webdev(self):
        return self.get_queryset().affordable_or_webdev()

    def over_capacity(self):
        return self.get_queryset().over_capacity()


class Event(models.Model):
    title = models.CharField(max_length=200, db_index=True)
    description = models.TextField(blank=True)
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name='events'
    )
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='organized_events',
    )
    attendees = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='attended_events',
        blank=True,
    )
    price = models.DecimalField(
        max_digits=8, decimal_places=2, default=0.00, db_index=True
    )
    max_capacity = models.PositiveIntegerField(default=100)
    start_date = models.DateTimeField(db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = EventManager()

    def __str__(self):
        return self.title