'''Script to populate the database with some initial data.
   In reality you would probably create a separate editor or a tool for importing data from elsewhere,
   but for CM1102 we'll just use this script to populate the database.'''

from app4 import app, db, Item
items = [
    { "id": "0", "name": "Learn Welsh Phrasebook", "price": "4.99", "description": "Helpful phrases to understand the basics of Welsh", "carbonFootprint": "1", "image": "Learn_Welsh_Phrasebook.jpg"},
    { "id": "1", "name": "Dark Green Cloak", "price": "14.99", "description": "Slightly heavy, good for disguising", "carbonFootprint": "15", "image": "Dark_Green_Cloak.jpg"},
    { "id": "2", "name": "Shield Necklace", "price": "25.99", "description": "Gold necklace, protection from murder potentially?", "carbonFootprint": "4", "image": "Shield_Necklace.jpg"},
    { "id": "3", "name": "Golden Chalice", "price": "49.99", "description": "Plenty of room for a big drink, just keep an eye on it during the night", "carbonFootprint": "65", "image": "Golden_Chalice.jpg"}
]

# Bear in mind this script does NOT run the app
# instead we use app.app_context() which Flask provides to allow us to use the app's configuration and extensions
with app.app_context():
    db.create_all() # creates the empty tables
    
    for item in items:
        newItem = Item(id=item["id"], name=item["name"], price=item["price"], description=item["description"], carbonfootprint=item["carbonFootprint"], image=item["image"])
        db.session.add(newItem)
    
    db.session.commit()


