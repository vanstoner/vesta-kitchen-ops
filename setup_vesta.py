import os

# Define the file contents
files = {
    "requirements.txt": "streamlit\npandas",
    
    "inventory.json": """{
    "Milk": {"qty": 2, "unit": "pints"},
    "Eggs": {"qty": 6, "unit": "count"},
    "Brown Rice": {"qty": 1.5, "unit": "kg"},
    "Spinach": {"qty": 0, "unit": "g"}
}""",

    "recipes.json": """[
    {
        "name": "Deconstructed Beef Tacos",
        "cost": 22.00,
        "low_fodmap": true,
        "tags": ["Kids-Favorite", "High-Protein"],
        "ingredients": ["1kg Beef Mince", "Corn Tortillas", "Iceberg Lettuce", "Cheddar", "Limes"],
        "instructions": {
            "Main": "Brown the beef with salt and pepper only.",
            "Mom": "Use corn tortillas. Keep toppings (onion/garlic) separate.",
            "19yo": "Add black beans for extra protein/slow carbs.",
            "Dad": "Serve as a taco salad (no tortilla) to save calories."
        }
    },
    {
        "name": "Lemon & Herb Chicken",
        "cost": 18.50,
        "low_fodmap": true,
        "tags": ["Slow-Carb", "Sunday-Roast"],
        "ingredients": ["2x Whole Chickens", "Carrots", "New Potatoes", "Fresh Rosemary", "Lemons"],
        "instructions": {
            "Main": "Roast chickens with lemon and rosemary.",
            "Mom": "Ensure no garlic is used in the rub.",
            "19yo": "Serve with double portion of new potatoes.",
            "Dad": "Eat skinless breast meat with extra carrots."
        }
    }
]""",

    "app.py": """
import streamlit as st
import json

st.set_page_config(page_title="Vesta Kitchen Ops", page_icon="🥗")

def load_data(file):
    with open(file, 'r') as f: return json.load(f)

recipes = load_data('recipes.json')

st.title("🔥 Vesta Kitchen Ops")
st.sidebar.header("Settings")
budget = st.sidebar.number_input("Weekly Budget (£)", value=150)

selected_meals = []
total_cost = 0

st.subheader("Weekly Menu Selection")
cols = st.columns(2)
for i, r in enumerate(recipes):
    with cols[i%2]:
        with st.container(border=True):
            if st.checkbox(f"{r['name']} (£{r['cost']})"):
                selected_meals.append(r)
                total_cost += r['cost']

st.divider()
st.metric("Total Cost", f"£{total_cost:.2f}", delta=f"£{budget-total_cost:.2f} left")

if selected_meals:
    st.subheader("👨‍🍳 Cooking Instructions (Persona-Based)")
    for r in selected_meals:
        with st.expander(f"How to cook: {r['name']}"):
            for persona, instr in r['instructions'].items():
                st.write(f"**{persona}:** {instr}")

    if st.button("Generate Waitrose List"):
        ingredients = []
        for r in selected_meals: ingredients.extend(r['ingredients'])
        st.code("\\n".join(list(set(ingredients))))
""",

    "audit.py": """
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
""",

    ".gitignore": "venv/\n__pycache__/\n.DS_Store\n.streamlit/",
    
    "README.md": "# Vesta Kitchen Ops\\nBuilt for the complex household. Manage budgets, diets, and personas in one place."
}

# Write the files
for filename, content in files.items():
    with open(filename, "w") as f:
        f.write(content.strip())
    print(f"Created: {filename}")

print("\\n🚀 Vesta is ready! Run 'streamlit run app.py' to start.")
