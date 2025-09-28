from django.contrib import admin
from .models import Movie, Screening, Seat, Booking


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("title","duration_min","rating")
    search_fields = ("title",)
    
@admin.register(Screening)
class ScreeningAdmin(admin.ModelAdmin):
    list_display = ("movie", "starts_at", "room", "base_price")
    list_filter = ("room", "starts_at", "movie")
    
    
@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ("screening", "row", "number", "is_reserved")
    list_filter = ("screening", "row", "is_reserved")
    search_fields = ("row",)
    
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "screening", "customer_name", "total_price", "created_at")
    list_filter = ("screening",)
    filter_horizontal = ("seats",)