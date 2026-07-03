# ============================================================
#  Door2Door Laundry — routes/admin.py
#  GET   /api/admin/orders                — all orders
#  PATCH /api/admin/orders/<id>/status    — update status
# ============================================================

from flask import Blueprint, request
from utils.db import query_all, query_one, execute
from utils.helpers import admin_required, success, error

admin_bp = Blueprint("admin", __name__)

VALID_STATUSES = {
    "pending", "confirmed", "picked_up",
    "in_process", "out_for_delivery", "delivered", "cancelled",
}


@admin_bp.route("/orders", methods=["GET"])
@admin_required
def get_all_orders():
    rows = query_all(
        """SELECT o.id, o.status, o.pickup_date, o.delivery_address,
                  o.total_amount, o.created_at,
                  u.full_name AS customer_name, u.phone AS customer_phone,
                  s.name AS service_name
           FROM orders o
           JOIN users    u ON u.id = o.user_id
           JOIN services s ON s.id = o.service_id
           ORDER BY o.created_at DESC"""
    )
    for row in rows:
        if row.get("total_amount"): row["total_amount"] = float(row["total_amount"])
        if row.get("created_at"):   row["created_at"]   = row["created_at"].isoformat()
    return success(data=rows)


@admin_bp.route("/orders/<int:order_id>/status", methods=["PATCH"])
@admin_required
def update_status(order_id):
    data       = request.get_json(silent=True) or {}
    new_status = (data.get("status") or "").strip()

    if new_status not in VALID_STATUSES:
        return error(f"Invalid status. Choose from: {', '.join(sorted(VALID_STATUSES))}")

    row = query_one("SELECT id FROM orders WHERE id = %s", (order_id,))
    if not row:
        return error("Order not found.", 404)

    execute("UPDATE orders SET status = %s WHERE id = %s", (new_status, order_id))
    return success(message=f"Order status updated to '{new_status}'.")