from decimal import Decimal

from django.db.models import Count, DecimalField, Sum, Value
from django.db.models.functions import Coalesce
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Event, Order, Ticket, TicketTier
from .permissions import IsEventOrganizer
from .serializers import (
    CreateNewOrderSerializer,
    EventListReadOnlySerializer,
    OrderDetailSerializer,
    OrderSerializer,
    OrganizerEventSerializer,
)


class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.select_related("venue", "organizer").prefetch_related(
        "ticket_tiers"
    )
    permission_classes = (IsAuthenticated,)

    def get_permissions(self):
        if self.action == "organizer":
            return [IsAuthenticated(), IsEventOrganizer()]
        return [IsAuthenticated()]

    def get_serializer_class(self):
        if self.action == "organizer":
            return OrganizerEventSerializer
        return EventListReadOnlySerializer

    @action(detail=False, methods=["get"], url_path="organizer")
    def organizer(self, request):
        # Every Ticket row is created by an order, so each one counts as sold.
        events = (
            Event.objects.filter(organizer=request.user)
            .select_related("venue")
            .annotate(
                tickets_sold=Count("ticket_tiers__tickets"),
                revenue=Coalesce(
                    Sum("ticket_tiers__tickets__tier__price"),
                    Value(Decimal("0")),
                    output_field=DecimalField(max_digits=10, decimal_places=2),
                ),
            )
            .order_by("date_time")
        )
        serializer = self.get_serializer(events, many=True)
        return Response(serializer.data)


class OrderViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAuthenticated,)

    def get_serializer_class(self):
        if self.action == "retrieve":
            return OrderDetailSerializer
        return OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(customer=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = CreateNewOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        tickets = []
        for item in serializer.validated_data["items"]:
            tier = TicketTier.objects.get(id=item["ticket_tier_id"])
            for _ in range(item["quantity"]):
                tickets.append(Ticket.objects.create(tier=tier))

        order = Order.objects.create(customer=request.user)
        order.tickets.set(tickets)

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
