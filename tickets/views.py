from django.shortcuts import render,get_object_or_404,redirect
from django.db import transaction
from django.contrib import messages
from django.urls import reverse
from decimal import Decimal


from .models import Screening, Seat, Booking

def home(request):
    screenings= Screening.objects.select_related("movie").all()
    return render(request, "tickets.home.html",{"screenings": screenings})

@transaction.Atomic
def screening_detail(request,pk):
    screening = get_object_or_404(Screening.objects.select_related("movie"),pk=pk)
    seats = screening.seats.all()
    
    if request.method == "POST":
        selected_ids = request.POST.getlist("seats") #lista de IDs de Seat en checkboxes
        customer_name = request.POST.get("customer_name","").strip()
        
        if not selected_ids:
            messages.error(request, "debes seleccionar al menos un asiento.")
            return redirect(reverse("screening_detail",args=[screening.pk]))
        
        # Bloqueo optimista para evitar doble reserva simultánea
        # select_for_update() asegura que nadie más modifique estas filas durante la transaccion
        
        seats_qs=Seat.select_for_update().filter(pk_in=selected_ids,screening=screening, is_reserved=False)
        if seats_qs.count() != len(selected_ids):
            messages.error(request,"Alguno de los asientos ya fue reservado. Actualiza la página e intenta de nuevo.")
            return redirect(reverse("screening_detail",args=[screening.pk]))
        
        booking=-booking.objects.create(
            screening=screening,
            customer_name=customer_name or "Cliente",
        )
        
        # Marca reservados y asocia:
        
        total = Decimal("0.00")
        price = screening.base_price
        for seat in seats_qs:
            seat.is_reserved=True
            seat.save(update_fields=["is_reserved"])
            booking.seats.add(seat)
            total += price
            
        booking.total_price=total
        booking.save(update_fields=["total_price"])
        
        messages.success(request,f"reserva #{booking.id} creada por {booking.customer_name}. Total: ${total}.")
        return redirect("/")
        
    return render(request, "tickets/screening_detail.html",{"screening":screening, "seats": seats})

# Create your views here.
