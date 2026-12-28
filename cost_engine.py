from dataclasses import dataclass
from datetime import date, timedelta
from sqlalchemy.orm import Session
from app.models import DailyProductionLog, PartyOrder, OrderAllocation


@dataclass
class DailyCostSummary:
    manpower_cost: float
    eb_cost: float
    scrap_credit: float
    total_daily_expenses: float
    net_production_cost: float
    cost_per_mt: float
    conversion_cost_per_mt: float
    yield_percent: float
    eb_units_per_mt: float
    output_per_worker_mt: float
    output_per_mach_hr_mt: float


def calculate_daily_summary(log: DailyProductionLog) -> DailyCostSummary:
    manpower_cost = (log.workers_count or 0) * (log.avg_wage_per_worker or 0.0)
    eb_cost = ((log.eb_units_kwh or 0.0) * (log.eb_rate_per_kwh or 0.0)) + (log.eb_fixed_charge_daily or 0.0)
    scrap_credit = (log.scrap_generated_mt or 0.0) * (log.scrap_rate_per_mt or 0.0)

    conversion_cost = manpower_cost + eb_cost + (log.consumables_cost or 0.0) + (log.other_charges or 0.0)
    total_expenses = (log.raw_material_cost or 0.0) + conversion_cost
    net_production_cost = max(total_expenses - scrap_credit, 0.0)

    out_mt = log.achieved_output_mt or 0.0
    cost_per_mt = (net_production_cost / out_mt) if out_mt > 0 else 0.0
    conversion_cost_per_mt = (conversion_cost / out_mt) if out_mt > 0 else 0.0
    yield_percent = (out_mt / log.raw_material_issued_mt) * 100.0 if (log.raw_material_issued_mt or 0.0) > 0 else 0.0
    eb_units_per_mt = ((log.eb_units_kwh or 0.0) / out_mt) if out_mt > 0 else 0.0
    output_per_worker_mt = (out_mt / log.workers_count) if (log.workers_count or 0) > 0 else 0.0
    output_per_mach_hr_mt = (out_mt / log.machine_hours_total) if (log.machine_hours_total or 0.0) > 0 else 0.0

    return DailyCostSummary(
        manpower_cost=round(manpower_cost, 2),
        eb_cost=round(eb_cost, 2),
        scrap_credit=round(scrap_credit, 2),
        total_daily_expenses=round(total_expenses, 2),
        net_production_cost=round(net_production_cost, 2),
        cost_per_mt=round(cost_per_mt, 2),
        conversion_cost_per_mt=round(conversion_cost_per_mt, 2),
        yield_percent=round(yield_percent, 2),
        eb_units_per_mt=round(eb_units_per_mt, 2),
        output_per_worker_mt=round(output_per_worker_mt, 3),
        output_per_mach_hr_mt=round(output_per_mach_hr_mt, 3),
    )


def calculate_order_pnl(order: PartyOrder, alloc: OrderAllocation, actual_cost_per_mt: float) -> dict:
    order_value = (order.order_qty_mt or 0.0) * (order.selling_price_per_mt or 0.0)
    estimated_cost = (order.order_qty_mt or 0.0) * (order.estimated_cost_per_mt or 0.0)
    expected_pnl = order_value - estimated_cost

    actual_sales_value = (alloc.dispatched_qty_mt or 0.0) * (order.selling_price_per_mt or 0.0)
    actual_allocated_cost = (alloc.allocated_qty_mt or 0.0) * (actual_cost_per_mt or 0.0)
    actual_pnl = actual_sales_value - actual_allocated_cost
    margin_pct = (actual_pnl / actual_sales_value) * 100.0 if actual_sales_value > 0 else 0.0

    return {
        "Date": str(alloc.daily_log.log_date) if alloc.daily_log else "",
        "Party Name": order.party_name,
        "Grade & Size": order.grade_size,
        "Allocated (MT)": alloc.allocated_qty_mt,
        "Dispatched (MT)": alloc.dispatched_qty_mt,
        "Order Value (₹)": round(order_value, 2),
        "Expected P&L (₹)": round(expected_pnl, 2),
        "Actual Sales (₹)": round(actual_sales_value, 2),
        "Actual Cost (₹)": round(actual_allocated_cost, 2),
        "Actual P&L (₹)": round(actual_pnl, 2),
        "Margin %": round(margin_pct, 2),
    }


def seed_demo_data(db: Session):
    if db.query(DailyProductionLog).count() > 0:
        return

    orders = [
        PartyOrder(party_name="Apex Auto Components", grade_size="EN8D 25mm", order_qty_mt=25.0, selling_price_per_mt=74500, estimated_cost_per_mt=68000),
        PartyOrder(party_name="Sri Murugan Engg", grade_size="EN1A 16mm", order_qty_mt=18.0, selling_price_per_mt=72000, estimated_cost_per_mt=66500),
        PartyOrder(party_name="Kovai Precision Gears", grade_size="20MnCr5 32mm", order_qty_mt=15.0, selling_price_per_mt=81000, estimated_cost_per_mt=73500),
    ]
    db.add_all(orders)
    db.commit()

    today = date.today()
    samples = [
        (6, 12.5, 11.8, 0.55, 38000, 14, 520, "Drawing-1, Peeling-1, Straightener-1", 19.5, 490, 8.5, 1200, 725000, 18500, 6500, "Prioritize EN8D 25mm for Apex."),
        (5, 14.0, 13.3, 0.50, 38500, 15, 520, "Drawing-1, Drawing-2, Grinder-1", 22.0, 560, 8.5, 1200, 812000, 21000, 7200, "Run 20MnCr5 peeling shift."),
        (4, 11.0, 10.1, 0.72, 37500, 13, 520, "Peeling-1, Straightener-1", 16.0, 440, 8.5, 1200, 638000, 16200, 5800, "Check die wear on Drawing-1."),
        (3, 15.2, 14.5, 0.52, 38500, 16, 530, "Drawing-1, Drawing-2, Peeling-1, Grinder-1", 24.5, 610, 8.5, 1200, 881600, 23400, 8000, "Dispatch 6 MT to Sri Murugan."),
        (2, 13.5, 12.8, 0.54, 38000, 14, 530, "Drawing-1, Straightener-1, Grinder-1", 20.5, 520, 8.5, 1200, 783000, 19800, 6200, "Normal EN1A 16mm run."),
        (1, 14.8, 14.1, 0.48, 39000, 15, 530, "Drawing-1, Drawing-2, Peeling-1", 23.0, 585, 8.5, 1200, 858400, 22100, 7500, "Complete Kovai Gears balance."),
        (0, 16.0, 15.3, 0.52, 39000, 16, 540, "Drawing-1, Drawing-2, Peeling-1, Grinder-1", 25.0, 630, 8.5, 1200, 928000, 24500, 8200, "Schedule preventive lube on Peeling-1."),
    ]

    for days_ago, raw_mt, out_mt, scrap_mt, scrap_rate, workers, wage, machines, hrs, eb_u, eb_r, eb_f, raw_c, cons_c, oth_c, plan in samples:
        log = DailyProductionLog(
            log_date=today - timedelta(days=days_ago),
            raw_material_issued_mt=raw_mt,
            achieved_output_mt=out_mt,
            scrap_generated_mt=scrap_mt,
            scrap_rate_per_mt=scrap_rate,
            workers_count=workers,
            avg_wage_per_worker=wage,
            machines_used=machines,
            machine_hours_total=hrs,
            eb_units_kwh=eb_u,
            eb_rate_per_kwh=eb_r,
            eb_fixed_charge_daily=eb_f,
            raw_material_cost=raw_c,
            consumables_cost=cons_c,
            other_charges=oth_c,
            tomorrow_plan=plan,
        )
        db.add(log)
        db.flush()

        alloc_q = round(out_mt / 2, 2)
        db.add(OrderAllocation(daily_log_id=log.id, order_id=orders[0].id, allocated_qty_mt=alloc_q, dispatched_qty_mt=alloc_q))
        db.add(OrderAllocation(daily_log_id=log.id, order_id=orders[days_ago % 2 + 1].id, allocated_qty_mt=round(out_mt - alloc_q, 2), dispatched_qty_mt=round(out_mt - alloc_q, 2)))

    db.commit()
