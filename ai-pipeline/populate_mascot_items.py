"""
populate_mascot_items.py

Populates the Mascot_Item table with head and torso items for Kool the Koala.
These items can be purchased with coins earned from completing exercises.
"""
import os, sys, django
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from controller.models import Mascot_Item

ITEMS = [
    # HEAD ITEMS
    {"item_type": "head", "name": "Crown", "price": 50, "icon_image": "https://cdn-icons-png.flaticon.com/512/616/616408.png", "mascot_image": {"emoji": "👑", "color": "#FFD700"}},
    {"item_type": "head", "name": "Party Hat", "price": 40, "icon_image": "https://cdn-icons-png.flaticon.com/512/2336/2336319.png", "mascot_image": {"emoji": "🎉", "color": "#FF69B4"}},
    {"item_type": "head", "name": "Flower Crown", "price": 35, "icon_image": "https://cdn-icons-png.flaticon.com/512/3156/3156927.png", "mascot_image": {"emoji": "🌸", "color": "#FFB6C1"}},
    {"item_type": "head", "name": "Superhero Mask", "price": 60, "icon_image": "https://cdn-icons-png.flaticon.com/512/3572/3572436.png", "mascot_image": {"emoji": "🦸", "color": "#4169E1"}},
    {"item_type": "head", "name": "Wizard Hat", "price": 75, "icon_image": "https://cdn-icons-png.flaticon.com/512/2503/2503509.png", "mascot_image": {"emoji": "🧙", "color": "#8A2BE2"}},
    {"item_type": "head", "name": "Rainbow Beanie", "price": 45, "icon_image": "https://cdn-icons-png.flaticon.com/512/3083/3083446.png", "mascot_image": {"emoji": "🧢", "color": "#FF6B6B"}},
    {"item_type": "head", "name": "Gold Star", "price": 100, "icon_image": "https://cdn-icons-png.flaticon.com/512/616/616489.png", "mascot_image": {"emoji": "⭐", "color": "#FFD700"}},
    {"item_type": "head", "name": "Snake Hat", "price": 80, "icon_image": "https://cdn-icons-png.flaticon.com/512/1969/1969939.png", "mascot_image": {"emoji": "🐍", "color": "#32CD32"}},
    
    # TORSO ITEMS
    {"item_type": "torso", "name": "Red Cape", "price": 50, "icon_image": "https://cdn-icons-png.flaticon.com/512/3135/3135715.png", "mascot_image": {"emoji": "🦸", "color": "#DC143C"}},
    {"item_type": "torso", "name": "Superhero Suit", "price": 100, "icon_image": "https://cdn-icons-png.flaticon.com/512/2936/2936566.png", "mascot_image": {"emoji": "🦹", "color": "#4169E1"}},
    {"item_type": "torso", "name": "Rainbow Shirt", "price": 60, "icon_image": "https://cdn-icons-png.flaticon.com/512/2336/2336356.png", "mascot_image": {"emoji": "🌈", "color": "#FF6B6B"}},
    {"item_type": "torso", "name": "Snake Pattern Vest", "price": 75, "icon_image": "https://cdn-icons-png.flaticon.com/512/1969/1969939.png", "mascot_image": {"emoji": "🐍", "color": "#32CD32"}},
    {"item_type": "torso", "name": "Star T-Shirt", "price": 40, "icon_image": "https://cdn-icons-png.flaticon.com/512/616/616489.png", "mascot_image": {"emoji": "⭐", "color": "#FFD700"}},
    {"item_type": "torso", "name": "Gold Medal", "price": 120, "icon_image": "https://cdn-icons-png.flaticon.com/512/3176/3176366.png", "mascot_image": {"emoji": "🏅", "color": "#FFD700"}},
    {"item_type": "torso", "name": "Wizard Robe", "price": 90, "icon_image": "https://cdn-icons-png.flaticon.com/512/2503/2503509.png", "mascot_image": {"emoji": "🧙", "color": "#8A2BE2"}},
    {"item_type": "torso", "name": "Beach Shirt", "price": 35, "icon_image": "https://cdn-icons-png.flaticon.com/512/3083/3083446.png", "mascot_image": {"emoji": "🏖️", "color": "#00CED1"}},
]

def populate(clear=False):
    if clear:
        Mascot_Item.objects.all().delete()
    
    for item in ITEMS:
        Mascot_Item.objects.get_or_create(
            name=item["name"],
            defaults={
                "item_type": item["item_type"],
                "price": item["price"],
                "icon_image": item["icon_image"],
                "mascot_image": item["mascot_image"],
            }
        )
        print(f"  {'Created' if clear else 'Exists'}: {item['name']} ({item['item_type']}) - {item['price']} coins")
    
    print(f"\nTotal items: {Mascot_Item.objects.count()}")

if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--clear', action='store_true', help='Clear existing items first')
    args = p.parse_args()
    print("Populating mascot items...")
    populate(clear=args.clear)
