from django.core.management.base import BaseCommand

from store.models import Product

FEATURED = [
    ("Elegance shirt", 599, "men", "Men/shirt1.jpg"),
    ("Green Printed Shirt", 499, "men", "Men/shirt2.jpg.jpg"),
    ("White Printed Shirt", 699, "men", "Men/shirt3.jpg.jpg"),
    ("Design Shirt", 799, "men", "Men/shirt4.jpg.jpg"),
    ("Swip Shirt", 999, "men", "Men/shirt5.jpg.jpg"),
    ("Pants", 599, "women", "Women/shirt6.jpg.jpg"),
]
MEN = [
    ("White t-shirt", "w6"), ("Blue t-shirt", "w5"), ("Black T-shirt", "w7"), ("Full T-shirt", "w9"),
    ("White T-Shirt", "p3"), ("Green Line T-Shirt", "p4"), ("Allen Fit T-Shirt", "w"), ("Polo T-shirt", "w2"),
    ("Blue T-Shirt", "w3"), ("Green T-Shirt", "p5"), ("Printed T-Shirt", "p6"), ("Red T-Shirt", "p7"),
]
WOMEN = [
    ("Elegant Dress", 799, "k.jpg.jpg"), ("Blue Saree", 399, "s3.jpg"), ("Pink Saree", 599, "s2.jpg"),
    ("Purple Saree", 499, "s4.jpg"), ("White Kurta", 499, "k1.jpg"), ("Red Kurta", 599, "k2.jpg"),
    ("Green Kurta", 499, "k4.jpg"), ("Kurta, Pant & Dupatta", 699, "k5.jpg"),
    ("Line Skirt", 299, "shirt7.jpg.jpg"), ("Top & Pant", 299, "t1.jpg"),
    ("Half Kurta", 299, "t3.jpg"), ("Polyester Top", 399, "t2.jpg"),
]


class Command(BaseCommand):
    help = "Load the products from the original ClothHub pages (safe to run again)."

    def handle(self, *args, **options):
        rows = [(n, p, c, i, True) for n, p, c, i in FEATURED]
        rows += [(n, 499, "men", f"Men/{i}.jpg", False) for n, i in MEN]
        rows += [(n, p, "women", f"Women/{i}", False) for n, p, i in WOMEN]
        for name, price, category, image, featured in rows:
            Product.objects.get_or_create(
                image=f"images/{image}", featured=featured,
                defaults={"name": name, "price": price, "category": category},
            )
        self.stdout.write(self.style.SUCCESS(f"{len(rows)} products ready."))
