import json
import mysql.connector
from datetime import datetime

# JSON file path
based_path = r'C:\Users\yash.limbasiya\Downloads\data-2026216105652.json'

data_d = dict()

# JSON file load and read 
def read_json_file(based_path):
    with open(based_path, 'r') as file:
        data = json.load(file)
    return data

# connection establish MySQL database 
config = mysql.connector.connect(
    host="localhost",
    user="root",
    password="actowiz"
)
cursor = config.cursor()

# Database create creation queary and use
cursor.execute("CREATE DATABASE IF NOT EXISTS Zomato_data")
cursor.execute("USE Zomato_data")

# menu items table create queary
cursor.execute("""
CREATE TABLE IF NOT EXISTS Zometo (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100),
    item_id VARCHAR(100),
    item_name VARCHAR(100),
    item_slugs TEXT,
    item_description TEXT,
    is_veg BOOLEAN
)
""")

# restaurant details table create queary
cursor.execute("""
CREATE TABLE IF NOT EXISTS Restaurant (
    restaurant_id BIGINT PRIMARY KEY,
    restaurant_name VARCHAR(255),
    restaurant_url TEXT,
    restaurant_contact VARCHAR(20),
    fssai_licence_number VARCHAR(100)
)
""")

# main data extraction function
def extract_data(data):

    path_to_page_data_SEC_RES_Con = data['page_data']['sections']['SECTION_RES_CONTACT']

    data_d['restaurant_id'] = data['page_info']['resId']
    data_d['restaurant_name'] = data['page_data']['sections']['SECTION_BASIC_INFO']['name']
    data_d['restaurant_url'] = data['page_info']['canonicalUrl']
    data_d['restaurant_contact'] = path_to_page_data_SEC_RES_Con['phoneDetails']['phoneStr']
    data_d['fssai_licence_number']= data['page_data']['order']['menuList']['fssaiInfo']['text']

    data_d["menu_categories"] = []

    menus = data["page_data"]["order"]["menuList"]["menus"]

    last_valid_category = None 
    last_valid_description = None

    for menu in menus:
        categories = menu["menu"]["categories"]

        for category in categories:
            category_name = category["category"]["name"]

            # forward fill category
            if not category_name:
                category_name = last_valid_category
            else:
                last_valid_category = category_name

            category_data = {
                "category_name": category_name,
                "items": []
            }

            items = category["category"]["items"]

            for item_obj in items:
                item = item_obj["item"]

                # forward fill description
                item_description = item.get("desc")
                if not item_description:
                    item_description = last_valid_description
                else:
                    last_valid_description = item_description

                item_data = {
                    "item_id":item["id"],
                    "item_name":item["name"],
                    "item_slugs":item.get("tag_slugs", []),  # list for JSON
                    "item_description":item_description,
                    "is_veg":bool(item.get("dietary_slugs"))
                }

                category_data["items"].append(item_data)

            data_d["menu_categories"].append(category_data)

    return data_d

# json dump function 
current_time = datetime.today()

def convert_json_dump(result):
    with open(f"ZOMATO_{current_time.date()}.json", "w") as file:
        json.dump(result, file, indent=4)

# function calling 
data  = read_json_file(based_path)
struck = extract_data(data)
convert_json_dump(struck)

# restaurant data insert details 
cursor.execute("""
INSERT IGNORE INTO Restaurant 
    (restaurant_id, restaurant_name, restaurant_url, restaurant_contact, fssai_licence_number)
VALUES (%s, %s, %s, %s, %s)
""", (
    struck['restaurant_id'],
    struck['restaurant_name'],
    struck['restaurant_url'],
    struck['restaurant_contact'],
    struck['fssai_licence_number']
))

# menu items data insert details
insert_query = """
INSERT INTO Zometo 
    (category_name, item_id, item_name, item_slugs, item_description, is_veg) 
VALUES (%s, %s, %s, %s, %s, %s)
"""
# values = (category_name, item_id, item_name, item_slugs, item_description, is_veg)
last_valid_category = None

for category in struck['menu_categories']:
    category_name = category.get('category_name')

    if not category_name:
        category_name = last_valid_category
    else:
        last_valid_category = category_name

    for item in category['items']:
        values = (
            category_name,
            item.get('item_id'), 
            item.get('item_name'),
            json.dumps(item.get('item_slugs', [])),  # list -> string
            item.get('item_description'),
            item.get('is_veg')
        )
        cursor.execute(insert_query, values)

# close connection
config.commit()
cursor.close()   
config.close()   
print("Data inserted successfully")