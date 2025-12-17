import sqlite3
from datetime import date

#Creating database tables
def create_tables(db_inventory):
    con = sqlite3.connect(db_inventory)
    cur = con.cursor()

    cur.execute("""CREATE TABLE IF NOT EXISTS Product(
                   product_id INTEGER PRIMARY KEY,
                   product_name TEXT,
                   product_price REAL,
                   product_quantity INTEGER
    )""")

    cur.execute("""CREATE TABLE IF NOT EXISTS Sales(
                   sale_id INTEGER PRIMARY KEY,
                   sale_date TEXT,
                   product_name TEXT,
                   sale_total REAL
    )""")

    con.commit()
    con.close()

#Class to manage products and sales
class Store:

    #Connects objects to the database when created
    def __init__(self, db_inventory):
        self.con = sqlite3.connect(db_inventory)
        self.cur = self.con.cursor()

    # Add a new product to the Product table
    def addProduct(self, name, price, quantity):
        self.cur.execute("""INSERT INTO Product (product_name, product_price, product_quantity)
                            VALUES (?, ?, ?)""", (name, price, quantity)) 
        self.con.commit()
    
    # Remove a product from the Product table using its ID
    def removeProduct(self, product_id):
        self.cur.execute("""DELETE FROM Product WHERE product_id=?""", (product_id,))
        self.con.commit()
    
    # Update an existing product’s details
    def updateProduct(self, product_id, name, price, quantity):
        self.cur.execute("""UPDATE Product SET product_name=?, product_price=?, product_quantity=? 
                            WHERE product_id=?""", (name, price, quantity, product_id))
        self.con.commit()

    # Display all products stored in the database
    def displayProducts(self):
        self.cur.execute("""SELECT * FROM Product""")       
        table_rows = self.cur.fetchall()
        for row in table_rows:
            print(row)
    
    # Sell a product by reducing stock and recording the sale
    def sellProduct(self, product_id, sale_date, sale_quantity):
        self.cur.execute("""SELECT product_quantity FROM Product WHERE product_id=?""", (product_id,))
        current_quantity = self.cur.fetchone()[0]

        if current_quantity >= sale_quantity and sale_quantity > 0:
            self.cur.execute("""UPDATE Product SET product_quantity=? WHERE product_id=?""",
                                (current_quantity-sale_quantity, product_id))
            self.cur.execute("""INSERT INTO Sales (sale_date, product_name, sale_total) VALUES (?, ?, ?))""",
                            (sale_date, self.get_product_name(product_id), sale_quantity * self.get_product_price(product_id)))
            self.con.commit()
            print("Sale added to sales table")
        else:
            print("Insufficient quantity in stock.")
    
    # Retrieve a product's name using its ID
    def get_product_name(self, product_id):
        self.cur.execute("""SELECT product_name FROM Product WHERE product_id=?""", (product_id,))
        return self.cur.fetchone()[0]
    
    # Retrieve a product's price using its ID
    def get_product_price(self, product_id):
        self.cur.execute("""SELECT product_price FROM Product WHERE product_id=?""", (product_id,))
        return self.cur.fetchone()[0]

    # Close the database connection
    def close_connection(self):
        self.con.close()

def main():
    create_tables("inventory.db")
    store = Store("inventory.db")

    while True:
        print("Menu:") 
        print("1. Add Product:")
        print("2. Remove Product:")
        print("3. Update Product:")
        print("4. Display Products:")
        print("5. Sell Product")
        print("6. Exit")

        choice = input("Choose an option from the menu: ")

        if choice == "1":
            name = input("Enter product name: ")
            price = float(input("Enter product price: "))
            quantity = int(input("Enter product quantity: "))
            store.addProduct(name, price, quantity)
        
        elif choice == "2":
            product_id = int(input("Enter product ID to remove: "))
            store.removeProduct(product_id)

        elif choice == "3":
            product_id = int(input("Enter product ID to update: "))
            name = input("Enter product name: ")
            price = float(input("Enter product price: "))
            quantity = int(input("Enter product quantity: "))
            store.updateProduct(product_id, name, price, quantity)

        elif choice == "4":
            print("")
            print("Products in database:")
            store.displayProducts()

        elif choice == "5":
            product_id = int(input("Enter product ID to sell: "))
            sale_quantity = int(input("Enter the sale quantity: "))
            sale_date = date.today().strftime("%d/%m/%Y")
        
        elif choice == "6":
            store.close_connection()
            print("Closing application")
            break

        else:
            print("Invalid option, please try again.")

if __name__ == "__main__":
    main()