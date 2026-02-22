import json

def run_audit():
    try:
        with open('inventory.json', 'r') as f:
            inventory = json.load(f)
        
        print("--- 📋 TUESDAY NIGHT AUDIT ---")
        for item, data in inventory.items():
            val = input(f"{item} (Currently {data['qty']}): ")
            if val.strip(): inventory[item]['qty'] = float(val)
            
        with open('inventory.json', 'w') as f:
            json.dump(inventory, f, indent=4)
        print("✅ Inventory Updated!")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    run_audit()