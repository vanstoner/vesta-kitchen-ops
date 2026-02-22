import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime
from PIL import Image
from vesta_engine import VestaEngine

# --- APP CONFIGURATION ---
st.set_page_config(layout="wide", page_title="Vesta Kitchen Ops", page_icon="🥗")

# Initialize AI Engine (Ensure your API key is in vesta_engine.py)
engine = VestaEngine()

# --- DATA HELPERS ---
def load_json(file):
    if not os.path.exists(file):
        # Return empty list for recipes, empty dict for others
        return [] if "recipes" in file else {}
    with open(file, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return [] if "recipes" in file else {}

def save_json(file, data):
    with open(file, 'w') as f:
        json.dump(data, f, indent=4)

# Load State
inv = load_json('inventory.json')
recipes = load_json('recipes.json')
profiles = {
    "Mom": "Low-FODMAP, no onion/garlic",
    "19yo": "High protein, high calorie, slow carbs",
    "Dad": "Calorie deficit, high volume veg",
    "Kids": "3 younger children, approachable flavors"
}

# --- STYLING ---
st.markdown("""
    <style>
    .stMetric { background-color: #f0f2f6; padding: 15px; border-radius: 10px; border: 1px solid #d1d5db; }
    .stTabs [data-baseweb="tab-list"] { gap: 24px; }
    .stTabs [data-baseweb="tab"] { height: 50px; white-space: pre-wrap; background-color: #f9fafb; border-radius: 5px; padding: 10px; }
    </style>
    """, unsafe_allow_html=True)

# --- MAIN NAVIGATION ---
st.title("🔥 Vesta Kitchen Ops")
tabs = st.tabs(["🗓️ Weekly Planner", "📋 Inventory Control", "🧪 Recipe Lab", "🧾 Receipt Import"])

# --- TAB 1: WEEKLY PLANNER (The Front Door) ---
with tabs[0]:
    st.header("Plan Your Week")
    
    col_a, col_b = st.columns([2, 1])
    
    with col_b:
        st.subheader("Budget & Stats")
        budget = st.number_input("Target Budget (£)", value=150)
        st.info(f"Active Profiles: {', '.join(profiles.keys())}")

    with col_a:
        days = ["Wednesday (Delivery)", "Thursday", "Friday", "Saturday", "Sunday", "Monday", "Tuesday"]
        weekly_plan = {}
        
        # Ensure recipes is a list
        recipe_names = [r['name'] for r in recipes] if isinstance(recipes, list) else []
        
        for day in days:
            weekly_plan[day] = st.selectbox(f"{day}", ["---"] + recipe_names, key=f"plan_{day}")

    st.divider()
    
    if st.button("🚀 Generate Smart Shopping List"):
        planned_meals = [r for r in recipes if r['name'] in weekly_plan.values()]
        
        if not planned_meals:
            st.warning("Please select at least one meal to generate a list.")
        else:
            current_total_cost = sum([m.get('cost', 0) for m in planned_meals])
            
            # 1. Aggregate Required Ingredients
            needed_ingredients = {}
            for m in planned_meals:
                for ing in m.get('ingredients', []):
                    needed_ingredients[ing] = needed_ingredients.get(ing, 0) + 1

            # 2. Compare with Inventory
            to_buy = []
            st.subheader("🛒 Your Optimized Shopping List")
            
            # Recipe Needs
            for item, qty_needed in needed_ingredients.items():
                in_stock = inv.get(item, {}).get('qty', 0)
                if in_stock < qty_needed:
                    search_term = inv.get(item, {}).get('search_term', item)
                    to_buy.append(search_term)

            # Essentials Check (Min Stock)
            for item, data in inv.items():
                if data.get('qty', 0) < data.get('min_stock', 0):
                    st_term = data.get('search_term', item)
                    if st_term not in to_buy:
                        to_buy.append(st_term)

            # Display Results
            c1, c2 = st.columns(2)
            c1.metric("Est. Meal Cost", f"£{current_total_cost}", delta=f"£{budget - current_total_cost} left")
            
            with c2:
                st.write("**Waitrose Multi-Search Block:**")
                st.code("\n".join(to_buy))
                st.caption("Paste this into Waitrose/Ocado Quick Add.")

# --- TAB 2: INVENTORY CONTROL ---
with tabs[1]:
    st.header("Smart Pantry Management")
    
    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        if st.button("🧹 Tuesday Reset", help="Clear all perishables for audit"):
            for item in inv:
                if inv[item].get('category') == 'Perishable':
                    inv[item]['qty'] = 0.0
            save_json('inventory.json', inv)
            st.rerun()
            
    with col2:
        if st.button("💾 Save Changes"):
            save_json('inventory.json', inv)
            st.toast("Inventory Saved")

    # Interactive Editor
    df_inv = pd.DataFrame.from_dict(inv, orient='index').reset_index().rename(columns={'index': 'Item'})
    if not df_inv.empty:
        # Define column order and visibility
        edited_df = st.data_editor(df_inv, use_container_width=True, num_rows="dynamic", key="inv_editor_v2")
        
        if st.button("Apply Table Changes"):
            new_inv = {}
            for _, row in edited_df.iterrows():
                new_inv[row['Item']] = {
                    "qty": row.get('qty', 0),
                    "unit": row.get('unit', 'units'),
                    "category": row.get('category', 'Staple'),
                    "est_price": row.get('est_price', 0),
                    "search_term": row.get('search_term', row['Item']),
                    "min_stock": row.get('min_stock', 0)
                }
            save_json('inventory.json', new_inv)
            st.success("Inventory updated!")
            st.rerun()

# --- TAB 3: RECIPE LAB ---
with tabs[2]:
    st.header("Recipe Analysis & Library")
    sub1, sub2 = st.tabs(["Analyze New Recipe", "Browse Library"])
    
    with sub1:
        recipe_input = st.text_area("Paste recipe text, URL, or list:")
        if st.button("Analyze with Vesta AI"):
            if not recipe_input:
                st.error("Please provide recipe text.")
            else:
                with st.spinner("AI checking nutritional compliance..."):
                    try:
                        res = engine.verify_recipe(recipe_input, str(profiles))
                        st.session_state['last_analysis'] = res
                    except Exception as e:
                        st.error(f"AI Error: {e}")
        
        if 'last_analysis' in st.session_state:
            res = st.session_state['last_analysis']
            # Check if the AI returned a valid dictionary (not a string error)
            if isinstance(res, dict) and "name" in res:
                st.success(f"Analysis Complete: {res.get('name', 'New Recipe')}")
                c1, c2, c3 = st.columns(3)
                c1.metric("Est. Cost", f"£{res.get('cost', 0)}")
                c2.metric("Low FODMAP", "✅" if res.get('low_fodmap') else "❌")
                c3.metric("19yo Protein", str(res.get('protein_score', 'N/A')).upper())
            
                st.write(f"**Sanity Summary:** {res.get('sanity_summary', '')}")
            
                if st.button("💾 Save to Library"):
                    if not isinstance(recipes, list): 
                        recipes = []
                    recipes.append(res)
                    save_json('recipes.json', recipes)
                    st.success("Recipe added to library!")
                    del st.session_state['last_analysis']
                    st.rerun()
            else:
                st.error(f"Vesta AI returned an invalid format or error. Response: {res}")

    with sub2:
        if recipes and isinstance(recipes, list):
            for i, r in enumerate(recipes):
                with st.expander(f"{r.get('name', 'Unknown')} (£{r.get('cost', 0)})"):
                    st.write(f"**Ingredients:** {', '.join(r.get('ingredients', []))}")
                    if st.button("Delete", key=f"del_rec_{i}"):
                        recipes.pop(i)
                        save_json('recipes.json', recipes)
                        st.rerun()
        else:
            st.info("No recipes found in your library.")

# --- TAB 4: RECEIPT IMPORT ---
with tabs[3]:
    st.header("Post-Shop Receipt Import")
    uploaded_file = st.file_uploader("Upload Receipt Image", type=['jpg', 'jpeg', 'png'])
    
    if uploaded_file:
        with st.spinner("Processing Receipt..."):
            try:
                items = engine.process_receipt(uploaded_file)
                st.subheader("Items Found")
                receipt_df = pd.DataFrame(items)
                st.table(receipt_df)
                
                if st.button("Update Inventory with these Items"):
                    for item in items:
                        name = item['item_name']
                        # Match to existing key or create new
                        if name in inv:
                            inv[name]['qty'] += item['quantity']
                            inv[name]['est_price'] = item['price']
                        else:
                            inv[name] = {
                                "qty": item['quantity'], 
                                "unit": "units", 
                                "category": "Perishable", 
                                "est_price": item['price'],
                                "search_term": name,
                                "min_stock": 0
                            }
                    save_json('inventory.json', inv)
                    st.success("Inventory updated and prices synchronized!")
            except Exception as e:
                st.error(f"Error processing receipt: {e}")
