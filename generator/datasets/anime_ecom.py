import random
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, List

from .base import BaseDatasetGenerator

class AnimeEcomDataset(BaseDatasetGenerator):
    """
    Dataset generator for an Anime E-commerce store.
    Generates realistic figures, manga, merchandise, customers, and order history.
    """

    def get_tables_schema(self) -> Dict[str, str]:
        return {
            "products": "(id UUID, title String, category String, price Float32) ENGINE = MergeTree ORDER BY id",
            "customers": "(id UUID, username String, country String) ENGINE = MergeTree ORDER BY id",
            "orders": "(id UUID, customer_id UUID, total_amount Float32, created_at DateTime) ENGINE = MergeTree ORDER BY (created_at, customer_id)",
            "order_items": "(id UUID, order_id UUID, product_id UUID, quantity UInt8, price_at_purchase Float32) ENGINE = MergeTree ORDER BY (order_id, product_id)",
        }

    def generate_insert_data(self, force: bool = False) -> None:
        if not force and self.check_data_exists():
            print("Anime Ecom data already exists. Skipping.")
            return

        print("Generating Anime Ecom data...")
        products = self._generate_products()
        self.client.insert(f"{self.db}.products", products, column_names=["id", "title", "category", "price"])

        customers = self._generate_customers()
        self.client.insert(f"{self.db}.customers", customers, column_names=["id", "username", "country"])

        self._generate_and_insert_orders(products, customers)
        print("Anime Ecom data generation complete.")

    def _generate_products(self) -> List[List[Any]]:
        # A mix of figures, manga, and merch
        figures = [
            "Evangelion Unit-01 RG Figure", "Gojo Satoru 1/7 Scale", "Rem Nendoroid", 
            "Guts Berserker Armor Figma", "Naruto Uzumaki SH Figuarts", "Eren Yeager Titan Form",
            "Zero Two Bunny Ver.", "Asuka Langley 1/8 Scale", "Makima Nendoroid"
        ]
        manga = [
            "One Piece Vol. 100", "Berserk Deluxe Vol. 1", "Jujutsu Kaisen Vol. 0",
            "Chainsaw Man Vol. 1", "Tokyo Ghoul Box Set", "Spy x Family Vol. 1",
            "Demon Slayer Vol. 23", "Vagabond Vizbig 1", "Hunter x Hunter Vol. 36"
        ]
        merch = [
            "Akatsuki Cloak", "Attack on Titan Scout Cape", "Death Note Notebook Replica",
            "Demon Slayer Hanafuda Earrings", "Konoha Headband", "Gengar Plush",
            "Dragon Ball Z Shenron Lamp"
        ]

        products = []
        for name in figures:
            products.append([uuid.uuid4(), name, "Figure", round(random.uniform(50.0, 250.0), 2)])
        for name in manga:
            products.append([uuid.uuid4(), name, "Manga", round(random.uniform(9.99, 49.99), 2)])
        for name in merch:
            products.append([uuid.uuid4(), name, "Apparel/Merch", round(random.uniform(15.0, 80.0), 2)])

        return products

    def _generate_customers(self) -> List[List[Any]]:
        countries = ["USA", "Japan", "Germany", "UK", "Canada", "France", "Brazil"]
        weights = [40, 20, 10, 10, 10, 5, 5]
        
        customers = []
        for _ in range(2000): # 2000 initial users
            customers.append([
                uuid.uuid4(),
                self.fake.user_name(),
                random.choices(countries, weights=weights, k=1)[0]
            ])
        return customers

    def _generate_and_insert_orders(self, products: List[List[Any]], customers: List[List[Any]]) -> None:
        start_date = datetime.now() - timedelta(days=90) # 3 months of e-com history
        
        orders_batch = []
        order_items_batch = []
        
        product_tuples = [(p[0], p[3]) for p in products] # (id, price)
        customer_ids = [c[0] for c in customers]
        
        for day in range(90):
            current_date = start_date + timedelta(days=day)
            
            # Daily traffic growth/randomness (10 to 50 orders a day)
            num_orders = random.randint(10, 50)
            
            for _ in range(num_orders):
                order_id = uuid.uuid4()
                target_customer_id = random.choice(customer_ids)
                
                # Create items
                num_items = random.choices([1, 2, 3, 4, 5], weights=[60, 25, 10, 4, 1], k=1)[0]
                chosen_products = random.choices(product_tuples, k=num_items)
                
                order_total = 0.0
                
                for p_id, p_price in chosen_products:
                    quantity = random.choices([1, 2, 3], weights=[85, 10, 5], k=1)[0]
                    line_price = p_price * quantity
                    order_total += line_price
                    
                    order_items_batch.append([
                        uuid.uuid4(),
                        order_id,
                        p_id,
                        quantity,
                        p_price
                    ])
                
                order_time = current_date.replace(
                    hour=random.randint(0, 23),
                    minute=random.randint(0, 59),
                    second=random.randint(0, 59)
                )

                orders_batch.append([
                    order_id,
                    target_customer_id,
                    round(order_total, 2),
                    order_time
                ])

                # Batch insertion handling
                if len(orders_batch) >= 5000:
                    self._flush_orders(orders_batch, order_items_batch)
                    orders_batch.clear()
                    order_items_batch.clear()
                    
        # Final flush
        if orders_batch:
            self._flush_orders(orders_batch, order_items_batch)

    def _flush_orders(self, orders: List[List[Any]], items: List[List[Any]]) -> None:
        if orders:
            self.client.insert(f"{self.db}.orders", orders, column_names=["id", "customer_id", "total_amount", "created_at"])
        if items:
            self.client.insert(f"{self.db}.order_items", items, column_names=["id", "order_id", "product_id", "quantity", "price_at_purchase"])
