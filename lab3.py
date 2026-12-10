
# Laboratory Work 3 - Mini Shop

products = {
    1: {"name": "Phone", "price": 12000.50, "stock": 5},
    2: {"name": "Laptop", "price": 25000.00, "stock": 3},
    3: {"name": "Headphones", "price": 1500.75, "stock": 10},
    4: {"name": "Mouse", "price": 500.00, "stock": 15},
    5: {"name": "Keyboard", "price": 1200.00, "stock": 8}
}

cart = {}

admin_login = "admin"
admin_password = "1234"

# Lambda function for price formatting
format_price = lambda price: f"{price:.2f} грн"

# Lambda function for sorting products by price
sort_products = lambda items: sorted(
    items.items(), key=lambda item: item[1]["price"]
)


def show_catalog():
    print("\n--- PRODUCT CATALOG ---")

    for product_id, product in sort_products(products):
        print(
            f"{product_id}. {product['name']} | "
            f"Price: {format_price(product['price'])} | "
            f"Stock: {product['stock']}"
        )


def show_cart():
    print("\n--- YOUR CART ---")

    if not cart:
        print("Cart is empty!")
        return

    total = 0

    for product_id, quantity in cart.items():
        product = products[product_id]
        cost = product["price"] * quantity
        total += cost

        print(
            f"{product['name']} x {quantity} = "
            f"{format_price(cost)}"
        )

    print("Total:", format_price(total))


def add_to_cart():
    show_catalog()

    try:
        product_id = int(input("\nEnter product ID: "))
        quantity = int(input("Enter quantity: "))

        if product_id not in products:
            print("Product not found!")
        elif quantity <= 0:
            print("Quantity must be positive!")
        elif quantity > products[product_id]["stock"]:
            print("Not enough products in stock!")
        else:
            cart[product_id] = cart.get(product_id, 0) + quantity
            print("Product added to cart!")

    except ValueError:
        print("Please enter a number!")


def remove_from_cart():
    show_cart()

    if not cart:
        return

    try:
        product_id = int(input("\nEnter product ID to remove: "))

        if product_id in cart:
            del cart[product_id]
            print("Product removed from cart!")
        else:
            print("Product is not in the cart!")

    except ValueError:
        print("Please enter a number!")


def buy_products():
    if not cart:
        print("\nCart is empty!")
        return

    total = sum(
        products[product_id]["price"] * quantity
        for product_id, quantity in cart.items()
    )

    print("\nTotal to pay:", format_price(total))

    confirm = input("Confirm purchase? (yes/no): ").lower()

    if confirm == "yes":
        for product_id, quantity in cart.items():
            products[product_id]["stock"] -= quantity

        cart.clear()

        print("Purchase successful!")
        print("Thank you for shopping!")

    else:
        print("Purchase cancelled!")


def admin_panel():
    login = input("Admin login: ")
    password = input("Admin password: ")

    if login == admin_login and password == admin_password:
        print("\n--- ADMIN PANEL ---")

        for product_id, product in products.items():
            print(
                f"{product_id}. {product['name']} | "
                f"Stock: {product['stock']}"
            )
    else:
        print("Access denied!")


def main():
    while True:
        print("\n===== MINI SHOP =====")
        print("1. Show catalog")
        print("2. Add product to cart")
        print("3. Show cart")
        print("4. Remove product from cart")
        print("5. Buy products")
        print("6. Admin panel")
        print("0. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            show_catalog()
        elif choice == "2":
            add_to_cart()
        elif choice == "3":
            show_cart()
        elif choice == "4":
            remove_from_cart()
        elif choice == "5":
            buy_products()
        elif choice == "6":
            admin_panel()
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice!")


main()
