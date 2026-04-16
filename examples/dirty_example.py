# dirty_example.py
#
# This file simulates a real-world e-commerce order processing system.
# It handles the full checkout flow: fetching user and order data from the database,
# applying discount codes, charging the customer via a payment API,
# generating an invoice, sending a confirmation email, and logging the transaction.
#
# Problems in this code:
# - Single giant function "do_everything" handles all responsibilities at once (violates SRP)
# - Discount logic is hardcoded with if/elif blocks (violates OCP)
# - Directly depends on concrete implementations: database, email, payment (violates DIP)
# - No docstrings, no type hints, cryptic variable names (u, o, r, disc)


# Simulated database
USERS = {1: {"id": 1, "name": "Alice", "email": "alice@example.com"}}
ORDERS = {101: {"id": 101, "user_id": 1, "total": 100.0, "status": "pending"}}
INVOICES = []


def do_everything(uid, oid, em, disc):
    u = USERS.get(uid)
    o = ORDERS.get(oid)

    if o["status"] == "pending":
        total = o["total"]
        if disc == "SAVE10":
            total = total - (total * 0.10)
        elif disc == "SAVE20":
            total = total - (total * 0.20)

        ORDERS[oid]["status"] = "paid"
        ORDERS[oid]["total"] = total

        # Simulate payment API call
        payment_ok = total > 0
        if payment_ok:
            INVOICES.append({"order_id": oid, "total": total, "status": "paid"})

            # Simulate sending email
            print("Sending email to " + em)
            print("Subject: Order Confirmed")
            print("Your order " + str(oid) + " of $" + str(total) + " has been confirmed.")

            # Simulate logging
            with open("log.txt", "a") as f:
                f.write("Order " + str(oid) + " paid by user " + str(uid) + " amount " + str(total) + "\n")

            print("done")
        else:
            print("payment failed")
    else:
        print("order not pending")


do_everything(1, 101, "alice@example.com", "SAVE10")
