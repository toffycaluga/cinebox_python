from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator
from decimal import Decimal


class Movie(models.Model):
    title = models.CharField(max_length=120)
    duration_min = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    rating = models.CharField(max_length=10, blank = True)
    description = models.TextField(blank = True)

    def __str__(self):
        return self.title
    

class Screening(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="screenings")
    starts_at = models.DateTimeField(default= timezone.now)
    room = models.CharField(max_length=30, default="Sala 1")
    base_price = models.DecimalField(max_digits=8, decimal_places=2,default=Decimal("5000.00") )
    
    class Meta:
        ordering=["starts_at"]
        
    def __str__(self):
        return f"{self.movie.title} - {self.starts_at:%Y-%M-%D %H:%M} ({self.room})"
    
class Seat(models.Model):
    screening = models.ForeignKey(Screening, on_delete=models.CASCADE, related_name="seats")
    row = models.CharField(max_length=2)
    number = models.PositiveSmallIntegerField()
    is_reserved = models.BooleanField(default=False)
    
    class Meta:
        unique_together= ("screening", "row", "number")
        ordering = ["row", "number"]
        
    def __str__(self):
        return f"{self.row}{self.number} - {self.screening}"
    
class Booking(models.Model):
    Screening = models.ForeignKey(Screening, on_delete=models.CASCADE, related_name="bookings")
    customer_name = models.CharField(max_length=120, blank=True)
    created_at = models.DateField(auto_now_add = True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    seats = models.ManyToManyField(Seat, related_name="bookings", blank = True)
    
    def __str__(self):
        return f"Booking #{self.id} - {self.screening}"
