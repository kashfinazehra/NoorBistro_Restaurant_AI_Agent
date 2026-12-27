# Manual test cases
Use a future date when testing reservations. Run `streamlit run app.py`.

1. Knowledge base: ask for menu and prices; compare with `knowledge_base/restaurant_kb.json`.
2. Opening hours: ask when the restaurant closes; expected 23:00.
3. Valid order: select Chicken Biryani x2, provide valid email and Gulberg address; expect total PKR 1,100 and an Order ID.
4. Invalid email: enter `abc`; order must be rejected.
5. Unknown product: call `create_order` with an item not in the menu; must raise ValueError.
6. Out-of-area delivery: use an address outside the configured areas; must be rejected.
7. Valid reservation: book a future date, 19:00, party size 2; expect a table assignment.
8. Double booking: repeat the same booking time; expect another table or a no-availability message, never the same table overlapping.
9. Wrong complaint ID: submit `NB-INVALID`; must be rejected.
10. Valid complaint: use an Order ID created in test 3; expect a Complaint ID.
