class User:
    """Represents a user in the system."""
    def __init__(self, id: int, name: str, email: str):
        """
        Initializes a User object.

        Args:
        id (int): The user's ID.
        name (str): The user's name.
        email (str): The user's email.
        """
        self.id = id
        self.name = name
        self.email = email


class Order:
    """Represents an order in the system."""
    def __init__(self, id: int, user_id: int, total: float, status: str):
        """
        Initializes an Order object.

        Args:
        id (int): The order's ID.
        user_id (int): The ID of the user who made the order.
        total (float): The total cost of the order.
        status (str): The status of the order.
        """
        self.id = id
        self.user_id = user_id
        self.total = total
        self.status = status


class Discount:
    """Represents a discount in the system."""
    def __init__(self, code: str, percentage: float):
        """
        Initializes a Discount object.

        Args:
        code (str): The discount code.
        percentage (float): The discount percentage.
        """
        self.code = code
        self.percentage = percentage


class Database:
    """Simulates a database for users and orders."""
    def __init__(self):
        self.users = {1: User(1, "Alice", "alice@example.com")}
        self.orders = {101: Order(101, 1, 100.0, "pending")}
        self.invoices = []

    def get_user(self, user_id: int) -> User:
        """
        Retrieves a user from the database.

        Args:
        user_id (int): The ID of the user to retrieve.

        Returns:
        User: The user object if found, otherwise None.
        """
        return self.users.get(user_id)

    def get_order(self, order_id: int) -> Order:
        """
        Retrieves an order from the database.

        Args:
        order_id (int): The ID of the order to retrieve.

        Returns:
        Order: The order object if found, otherwise None.
        """
        return self.orders.get(order_id)

    def update_order(self, order: Order):
        """
        Updates an order in the database.

        Args:
        order (Order): The order to update.
        """
        self.orders[order.id] = order

    def add_invoice(self, invoice: dict):
        """
        Adds an invoice to the database.

        Args:
        invoice (dict): The invoice to add.
        """
        self.invoices.append(invoice)


class PaymentGateway:
    """Simulates a payment gateway."""
    def charge(self, amount: float) -> bool:
        """
        Simulates a payment.

        Args:
        amount (float): The amount to charge.

        Returns:
        bool: True if the payment was successful, otherwise False.
        """
        return amount > 0


class EmailService:
    """Simulates an email service."""
    def send_email(self, to: str, subject: str, body: str):
        """
        Simulates sending an email.

        Args:
        to (str): The recipient's email address.
        subject (str): The email subject.
        body (str): The email body.
        """
        print(f"Sending email to {to}")
        print(f"Subject: {subject}")
        print(f"Body: {body}")


class Logger:
    """Simulates a logger."""
    def log(self, message: str):
        """
        Simulates logging a message.

        Args:
        message (str): The message to log.
        """
        with open("log.txt", "a") as f:
            f.write(message + "\n")


class OrderProcessor:
    """Processes orders."""
    def __init__(self, database: Database, payment_gateway: PaymentGateway, email_service: EmailService, logger: Logger):
        """
        Initializes an OrderProcessor object.

        Args:
        database (Database): The database to use.
        payment_gateway (PaymentGateway): The payment gateway to use.
        email_service (EmailService): The email service to use.
        logger (Logger): The logger to use.
        """
        self.database = database
        self.payment_gateway = payment_gateway
        self.email_service = email_service
        self.logger = logger

    def apply_discount(self, order: Order, discount_code: str) -> float:
        """
        Applies a discount to an order.

        Args:
        order (Order): The order to apply the discount to.
        discount_code (str): The discount code to apply.

        Returns:
        float: The discounted total.
        """
        discounts = {
            "SAVE10": 0.10,
            "SAVE20": 0.20
        }
        if discount_code in discounts:
            return order.total - (order.total * discounts[discount_code])
        return order.total

    def process_order(self, user_id: int, order_id: int, discount_code: str):
        """
        Processes an order.

        Args:
        user_id (int): The ID of the user who made the order.
        order_id (int): The ID of the order to process.
        discount_code (str): The discount code to apply.
        """
        user = self.database.get_user(user_id)
        if user is None:
            print("User not found")
            return

        order = self.database.get_order(order_id)
        if order is None:
            print("Order not found")
            return

        if order.status != "pending":
            print("Order not pending")
            return

        discounted_total = self.apply_discount(order, discount_code)
        if self.payment_gateway.charge(discounted_total):
            order.status = "paid"
            order.total = discounted_total
            self.database.update_order(order)
            self.database.add_invoice({"order_id": order_id, "total": discounted_total, "status": "paid"})

            self.email_service.send_email(user.email, "Order Confirmed", f"Your order {order_id} of ${discounted_total} has been confirmed.")

            self.logger.log(f"Order {order_id} paid by user {user_id} amount {discounted_total}")
            print("done")
        else:
            print("payment failed")


if __name__ == "__main__":
    database = Database()
    payment_gateway = PaymentGateway()
    email_service = EmailService()
    logger = Logger()
    order_processor = OrderProcessor(database, payment_gateway, email_service, logger)
    order_processor.process_order(1, 101, "SAVE10")