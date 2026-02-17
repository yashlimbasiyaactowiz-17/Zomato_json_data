import json 
from datetime import datetime
based_path = r'C:\Users\yash.limbasiya\Downloads\data-2026216105652.json'
data_d = dict()


def read_json_file(based_path):
    with open(based_path, 'r') as file:
        data = json.load(file)
    return data

def extract_data(data):
    path_to_page_data_SEC_RES_Con=data['page_data']['sections']['SECTION_RES_CONTACT']
    # path_data to SECTION_RES_CONTACT = 
    data_d['restaurant_id']= data['page_info']['resId']
    data_d['restaurant_name']= data['page_data']['sections']['SECTION_BASIC_INFO']['name']  
    data_d['restaurant_url']=data['page_info']['canonicalUrl']
    data_d['restaurant_contact']=path_to_page_data_SEC_RES_Con['phoneDetails']['phoneStr']
    data_d['fssai_licence_number']=data['page_data']['order']['menuList']['fssaiInfo']['text']

    data_d['address_info'] = {
            'full_address': path_to_page_data_SEC_RES_Con['address'],
            'region' : path_to_page_data_SEC_RES_Con['country_name'],
            'city': path_to_page_data_SEC_RES_Con['city_name'],
            'pincode': path_to_page_data_SEC_RES_Con['zipcode'],
            'state':'Gujarat',## manually write find this
        }
    
    path_to_page_data_cuisines = data['page_data']['sections']['SECTION_RES_HEADER_DETAILS']['CUISINES']
    
    data_d['cuisines'] = []
    for i in range(len(path_to_page_data_cuisines)):
        data_d['cuisines'].append({
            "name": path_to_page_data_cuisines[i]['name'],
            'url' : path_to_page_data_cuisines[i]['url']
        })

    # Extracting opening and closing timings for each day of the week
    timing_str = data['page_data']['sections']['SECTION_BASIC_INFO']['timing']['customised_timings']['opening_hours'][0]['timing']
    open_time,_,close_time = timing_str.split()

    data_d['timings'] = {
        day: {'open': open_time, 'close': close_time}
        for day in ['monday','tuesday','wednesday','thursday','friday','saturday','sunday']
    }

    data_d["menu_categories"] = [] # Initialize menu_categories as an empty list to store category data

    menus = data["page_data"]["order"]["menuList"]["menus"]

    for menu in menus:
        categories = menu["menu"]["categories"]

        for category in categories:
            category_data = {
                "category_name": category["category"]["name"],
                "items": []
            }

            items = category["category"]["items"]

            for item_obj in items:
                item = item_obj["item"]

                item_data = {
                    "item_id": item["id"],
                    "item_name": item["name"],
                    "item_slugs": item["tag_slugs"],
                    "item_description": item["desc"],
                    "is_veg": bool(item["dietary_slugs"])
                }

                category_data["items"].append(item_data)

            # Append category AFTER items loop (important)
            data_d["menu_categories"].append(category_data)
    print(data_d)
    return data_d

curent_time = datetime.today()

def convert_json_dump(result):# created a function to convert the extracted data into json format and save it to a file
    with open(f"ZOMATO_{curent_time.date()}.json", "w") as file:
        json.dump(result, file, indent=4)

data = read_json_file(based_path)
struck = extract_data(data)
convert_json_dump(struck)   