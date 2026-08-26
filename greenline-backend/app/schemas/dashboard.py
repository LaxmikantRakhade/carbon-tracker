from pydantic import BaseModel


class DashboardSummary(BaseModel):
    total_users: int
    total_drivers: int
    total_customers: int
    total_vehicles: int
    total_orders: int
    pending_orders: int
    delivered_orders: int
    total_distance_km: float
    total_emission_kg: float
    total_saved_emission_kg: float
