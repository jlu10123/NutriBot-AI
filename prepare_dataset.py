"""
prepare_dataset.py
Consolidates FOOD-DATA-GROUP1.csv to FOOD-DATA-GROUP5.csv into a unified,
clean, and standardized dataset: food_nutrition_dataset.csv
"""

import os
import glob
import pandas as pd

def build_unified_dataset():
    # Use the directory where this script lives, not the working directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    files = sorted(glob.glob(os.path.join(script_dir, "FOOD-DATA-GROUP*.csv")))
    if not files:
        raise FileNotFoundError(f"No FOOD-DATA-GROUP*.csv files found in: {script_dir}")
    
    dfs = []
    summary_records = []
    
    group_labels = {
        "1": "Dairy, Soups & Prepared Dishes",
        "2": "Beverages, Bakery & Confectionery",
        "3": "Meats, Poultry & Legumes",
        "4": "Desserts, Juices, Nuts & Snacks",
        "5": "Produce, Vegetables, Grains & Condiments"
    }
    
    for f in files:
        group_id = os.path.basename(f).replace("FOOD-DATA-GROUP", "").replace(".csv", "")
        df = pd.read_csv(f)
        
        # Remove unnamed index artifact columns
        cols_to_drop = [c for c in df.columns if "Unnamed" in c or c.strip() == ""]
        df = df.drop(columns=cols_to_drop)
        
        # Add metadata columns
        df["Food Group ID"] = f"Group {group_id}"
        df["Food Group Category"] = group_labels.get(group_id, f"Group {group_id}")
        
        # Strip string whitespace in food names
        df["food"] = df["food"].astype(str).str.strip()
        
        dfs.append(df)
        summary_records.append({
            "File": f,
            "Group": f"Group {group_id}",
            "Category Label": group_labels.get(group_id, f"Group {group_id}"),
            "Rows": len(df),
            "Columns": len(df.columns)
        })
        print(f"Loaded {f}: {len(df)} items.")

    combined_df = pd.concat(dfs, ignore_index=True)
    
    # Reorder columns so food and group are at the front
    front_cols = ["food", "Food Group ID", "Food Group Category"]
    other_cols = [c for c in combined_df.columns if c not in front_cols]
    combined_df = combined_df[front_cols + other_cols]
    
    # Save clean dataset
    output_path = os.path.join(script_dir, "food_nutrition_dataset.csv")
    combined_df.to_csv(output_path, index=False)
    print(f"\nUnified dataset created: '{output_path}'")
    print(f"Total Rows: {len(combined_df):,}")
    print(f"Total Columns: {len(combined_df.columns)}")
    print(f"Unique Food Items: {combined_df['food'].nunique():,}")
    
    return combined_df

if __name__ == "__main__":
    build_unified_dataset()

