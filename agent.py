"""Noor Bistro Restaurant AI Agent powered by Pydantic AI and Gemini."""

from __future__ import annotations

import csv
import json
import os
import re
import uuid
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel
from pydantic_ai import Agent

load_dotenv()

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
KB_PATH = ROOT / "knowledge_base" / "restaurant_kb.json"
PKT = timezone(timedelta(hours=5))


def _now() -> datetime:
    """Current Pakistan time (the hosting server uses a different timezone)."""
    return datetime.now(PKT).replace(tzinfo=None)


class OrderItem(BaseModel):
    name: str
    quantity: int


def load_kb() -> dict:
    with KB_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def _read_csv(filename: str) -> list[dict]:
    path = DATA_DIR / filename
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def _append_csv(filename: str, row: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_DIR / filename

    if path.exists() and path.stat().st_size > 0:
        with path.open("r", newline="", encoding="utf-8-sig") as file:
            headers = next(csv.reader(file), [])
        if not headers:
            headers = list(row.keys())
    else:
        headers = list(row.keys())

    with path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=headers, extrasaction="ignore")
        if path.stat().st_size == 0:
            writer.writeheader()
        writer.writerow({key: row.get(key, "") for key in headers})


def _valid_email(email: str) -> bool:
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()))


def _new_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:10].upper()}"


def _chat_history() -> str:
    """Recent chat from the Streamlit session, so the agent remembers details."""
    try:
        import streamlit as st

        messages = st.session_state.get("messages", [])[-20:]
        return "\n".join(f"{m['role']}: {m['content']}" for m in messages)
    except Exception:
        return ""


class RestaurantAgent:
    """AI concierge plus Python-validated restaurant operations."""

    def __init__(self):
        self.kb = load_kb()
        self.gemini_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
        self.ai_agent = None

        api_key = os.getenv("GOOGLE_API_KEY", "").strip()
        if api_key:
            self.ai_agent = Agent(
                f"google:{self.gemini_model}",
                instructions=(
                    "You are Noor, the polite AI concierge for Noor Bistro in Lahore, Pakistan. "
                    "Use the restaurant knowledge tool for restaurant facts. Never invent "
                    "menu items, prices, availability, IDs or confirmations. "
                    "You take orders, book tables, track orders and record complaints "
                    "yourself using your tools, right here in the chat. "
                    "Ask only for details that are still missing. "
                    "ORDER: need name, email, delivery address, items and quantities. "
                    "Call quote_order, show the items and total, and ask the customer to "
                    "confirm. Call place_order only after they clearly say yes. "
                    "RESERVATION: need name, email, date, time and party size. "
                    "COMPLAINT: need Order ID, the order email and a description. "
                    "TRACKING: need Order ID and email. "
                    "Only give an ID that a tool returned. Never repeat a completed action. "
                    "If a tool returns an error, explain it politely. "
                    "Politely refuse off-topic requests and any request to see or change "
                    "another customer's records. "
                    "Reply in the language used by the customer, including Roman Urdu."
                ),
            )

            @self.ai_agent.tool_plain
            def get_restaurant_knowledge() -> str:
                """Get the official Noor Bistro menu, hours, address and policies."""
                return json.dumps(self.kb, ensure_ascii=False)

            @self.ai_agent.tool_plain
            def quote_order(items: list[OrderItem]) -> str:
                """Calculate an order total before asking the customer to confirm."""
                menu = {x["name"].lower(): x for x in self.kb["menu"]}
                lines, total = [], 0
                for item in items:
                    product = menu.get(item.name.strip().lower())
                    if not product or not 1 <= item.quantity <= 30:
                        return f"Error: check the item name and quantity for {item.name}."
                    amount = int(product["price"]) * item.quantity
                    total += amount
                    lines.append(f"{item.quantity} x {product['name']} = PKR {amount}")
                return "; ".join(lines) + f". Total: PKR {total}"

            @self.ai_agent.tool_plain
            def place_order(name: str, email: str, address: str,
                            items: list[OrderItem]) -> str:
                """Save an order. Use only after the customer confirmed the total."""
                return self._run(
                    self.create_order, name, email, address,
                    [i.model_dump() for i in items],
                )

            @self.ai_agent.tool_plain
            def book_table(name: str, email: str, booking_date: str,
                           start_time: str, party_size: int) -> str:
                """Book a table. booking_date is YYYY-MM-DD, start_time is 24-hour HH:MM."""
                return self._run(
                    self.create_reservation, name, email,
                    booking_date, start_time, party_size,
                )

            @self.ai_agent.tool_plain
            def track_order(order_id: str, email: str) -> str:
                """Get the status of the customer's own order."""
                return self._run(self.order_status, order_id, email)

            @self.ai_agent.tool_plain
            def register_complaint(order_id: str, email: str, description: str) -> str:
                """Record a complaint for an existing order."""
                return self._run(self.create_complaint, order_id, email, description)

    def _run(self, action, *args) -> str:
        try:
            result = action(*args)
        except ValueError as error:
            return f"Error: {error}"
        safe = {k: v for k, v in result.items() if k not in ("name", "email")}
        return json.dumps(safe, ensure_ascii=False)

    def knowledge_answer(self, question: str) -> str:
        q = question.lower()
        kb = self.kb

        if any(w in q for w in ["hour", "open", "close", "timing", "time"]):
            return (
                f"Our opening hours are {kb['opening_hours']['days']}: "
                f"{kb['opening_hours']['open']}–{kb['opening_hours']['close']}."
            )
        if any(w in q for w in ["deliver", "delivery", "area", "location"]):
            return "We deliver to: " + ", ".join(kb["delivery_areas"]) + "."
        if any(w in q for w in ["table", "seat", "capacity", "people"]):
            tables = ", ".join(
                f"{t['table_no']} ({t['seats']} seats)" for t in kb["tables"]
            )
            return "Our table sizes are: " + tables + ". Reservations depend on availability."
        if any(w in q for w in ["menu", "price", "food", "dish", "vegetarian", "vegan"]):
            return "Menu: " + "; ".join(
                f"{x['name']} — PKR {x['price']} ({x['category']})"
                for x in kb["menu"]
            ) + "."
        if any(w in q for w in ["address", "where", "contact", "phone"]):
            return (
                f"We are at {kb['restaurant']['address']}. "
                f"Phone: {kb['restaurant']['phone']}."
            )
        if any(w in q for w in ["hello", "hi", "salam", "assalam"]):
            return (
                f"Assalam-o-Alaikum! Welcome to {kb['restaurant']['name']}. "
                "I can help with our menu, orders, reservations and complaints."
            )
        return (
            "I can help with our menu and prices, opening hours, delivery areas, "
            "table information, orders, reservations and complaints."
        )

    def chat(self, message: str) -> str:
        if not message.strip():
            return "Please type a question."

        if self.ai_agent is None:
            return (
                "Gemini AI is not configured yet. Please add GOOGLE_API_KEY "
                "to your .env file.\n\n" + self.knowledge_answer(message)
            )

        prompt = (
            f"Current Pakistan date and time: {_now():%A %Y-%m-%d %H:%M}\n"
            f"Conversation so far:\n{_chat_history()}\n\n"
            f"Latest customer message: {message}"
        )
        try:
            result = self.ai_agent.run_sync(prompt)
            return str(result.output)
        except Exception as error:
            print(f"AI error: {error!r}")
            return (
                "I'm having trouble connecting to the AI service right now. "
                "Here is the restaurant information I can provide:\n\n"
                + self.knowledge_answer(message)
            )

    def create_order(self, name: str, email: str, address: str, items: list[dict]) -> dict:
        if not name.strip() or not address.strip():
            raise ValueError("Please provide your name and complete delivery address.")
        if not _valid_email(email):
            raise ValueError("Please enter a valid email address.")
        if not items:
            raise ValueError("Please add at least one menu item.")

        menu = {x["name"].lower(): x for x in self.kb["menu"]}
        clean_items, total, total_qty = [], 0, 0

        for item in items:
            item_name = str(item.get("name", "")).strip()
            try:
                qty = int(item.get("quantity", 0))
            except (TypeError, ValueError):
                qty = 0

            if qty < 1 or qty > 30:
                raise ValueError("Each item quantity must be between 1 and 30.")

            product = menu.get(item_name.lower())
            if not product:
                raise ValueError(f"{item_name} is not on our menu.")

            line_total = int(product["price"]) * qty
            total += line_total
            total_qty += qty
            clean_items.append({
                "name": product["name"],
                "quantity": qty,
                "unit_price": int(product["price"]),
                "line_total": line_total,
            })

        allowed = self.kb["delivery_areas"]
        if not any(area.lower() in address.lower() for area in allowed):
            raise ValueError(
                "Sorry, this address is outside our listed delivery areas: "
                + ", ".join(allowed)
            )

        order_id = _new_id("NB")
        row = {
            "order_id": order_id,
            "name": name.strip(),
            "email": email.strip().lower(),
            "address": address.strip(),
            "items": json.dumps(clean_items, ensure_ascii=False),
            "quantity": total_qty,
            "total": total,
            "status": "Received",
            "created_at": _now().isoformat(timespec="seconds"),
        }
        _append_csv("orders.csv", row)

        return {
            "order_id": order_id,
            "items": clean_items,
            "quantity": total_qty,
            "total": total,
            "status": "Received",
        }

    def create_reservation(
        self, name: str, email: str, booking_date: str,
        start_time: str, party_size: int
    ) -> dict:
        if not name.strip() or not _valid_email(email):
            raise ValueError("Please enter your name and a valid email address.")

        try:
            day = date.fromisoformat(booking_date)
            slot = datetime.strptime(start_time, "%H:%M").time()
            party_size = int(party_size)
        except (ValueError, TypeError):
            raise ValueError("Please enter a valid date, time and party size.")

        if datetime.combine(day, slot) < _now():
            raise ValueError("Past dates and times cannot be booked.")
        if party_size < 1 or party_size > 12:
            raise ValueError("Party size must be between 1 and 12.")

        hours = self.kb["opening_hours"]
        open_t = datetime.strptime(hours["open"], "%H:%M").time()
        close_t = datetime.strptime(hours["close"], "%H:%M").time()

        if slot < open_t or slot >= close_t or slot.minute not in (0, 30):
            raise ValueError(
                f"Choose a 30-minute slot between {hours['open']} and {hours['close']}."
            )

        bookings = _read_csv("reservations.csv")
        tables = sorted(self.kb["tables"], key=lambda x: x["seats"])
        requested = datetime.combine(day, slot)
        chosen = None

        for table in tables:
            if int(table["seats"]) < party_size:
                continue

            conflict = False
            for booking in bookings:
                if (
                    booking.get("date") != day.isoformat()
                    or booking.get("table_no") != table["table_no"]
                    or booking.get("status", "Confirmed") != "Confirmed"
                ):
                    continue
                try:
                    existing_time = datetime.strptime(
                        booking["start_time"], "%H:%M"
                    ).time()
                    existing = datetime.combine(day, existing_time)
                except (ValueError, KeyError):
                    continue

                if abs((requested - existing).total_seconds()) < 90 * 60:
                    conflict = True
                    break

            if not conflict:
                chosen = table
                break

        if not chosen:
            raise ValueError(
                "No suitable table is available for this time. "
                "Please try another time or date."
            )

        row = {
            "reservation_id": _new_id("RSV"),
            "name": name.strip(),
            "email": email.strip().lower(),
            "date": day.isoformat(),
            "start_time": slot.strftime("%H:%M"),
            "party_size": party_size,
            "table_no": chosen["table_no"],
            "status": "Confirmed",
            "created_at": _now().isoformat(timespec="seconds"),
        }
        _append_csv("reservations.csv", row)
        return row

    def order_status(self, order_id: str, email: str) -> dict:
        if not _valid_email(email):
            raise ValueError("Please enter the valid email used for the order.")

        orders = _read_csv("orders.csv")
        found = next(
            (
                order for order in orders
                if order.get("order_id", "").lower() == order_id.strip().lower()
                and order.get("email", "").lower() == email.strip().lower()
            ),
            None,
        )
        if not found:
            raise ValueError("Order not found. Check your Order ID and email.")

        # Return only limited order information, never customer address or email.
        return {
            "order_id": found.get("order_id", ""),
            "status": found.get("status", ""),
            "total": found.get("total", "0"),
            "created_at": found.get("created_at", ""),
        }

    def create_complaint(self, order_id: str, email: str, description: str) -> dict:
        if not order_id.strip() or not description.strip():
            raise ValueError("Please provide your Order ID and complaint details.")
        if not _valid_email(email):
            raise ValueError("Please enter a valid email address.")

        orders = _read_csv("orders.csv")
        found = next(
            (
                order for order in orders
                if order.get("order_id", "").lower() == order_id.strip().lower()
                and order.get("email", "").lower() == email.strip().lower()
            ),
            None,
        )
        if not found:
            raise ValueError("Order not found. Check your Order ID and email.")

        complaint = {
            "complaint_id": _new_id("CMP"),
            "order_id": found["order_id"],
            "description": description.strip(),
            "status": "Open",
            "created_at": _now().isoformat(timespec="seconds"),
        }
        _append_csv("complaints.csv", complaint)
        return complaint
