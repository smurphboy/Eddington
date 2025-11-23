import os
import argparse
from collections import defaultdict
from tqdm import tqdm
from eddington_core import get_activity_data, calculate_eddington_number, calculate_needed_for_next

def main():
    parser = argparse.ArgumentParser(description='Calculate Eddington Number from Garmin .fit files.')
    parser.add_argument('directory', help='Directory containing .fit files')
    args = parser.parse_args()
    
    if not os.path.isdir(args.directory):
        print(f"Error: Directory '{args.directory}' not found.")
        return

    daily_totals_meters = defaultdict(float)
    
    print(f"Scanning {args.directory} for .fit files...")
    
    # First, collect all fit files to know the total for tqdm
    fit_files = []
    for root, dirs, files in os.walk(args.directory):
        for file in files:
            if file.lower().endswith('.fit'):
                fit_files.append(os.path.join(root, file))
    
    if not fit_files:
        print("No .fit files found.")
        return

    print(f"Found {len(fit_files)} files. Processing...")

    file_count = 0
    # Use tqdm for progress bar
    with tqdm(total=len(fit_files), unit="file") as pbar:
        for file_path in fit_files:
            result = get_activity_data(file_path)
            if result:
                date, meters = result
                daily_totals_meters[date] += meters
                file_count += 1
            
            # Update progress bar
            pbar.update(1)
            pbar.set_postfix({"Activities": file_count, "Days": len(daily_totals_meters)})

    print(f"\nProcessed {file_count} valid activity files.")
    print(f"Found {len(daily_totals_meters)} unique days with activity.")
    
    if not daily_totals_meters:
        print("No valid data found.")
        return

    # Convert to miles and km
    # 1 meter = 0.000621371 miles
    # 1 meter = 0.001 km
    
    daily_miles = [m * 0.000621371 for m in daily_totals_meters.values()]
    daily_km = [m * 0.001 for m in daily_totals_meters.values()]
    
    e_number_miles = calculate_eddington_number(daily_miles)
    needed_miles = calculate_needed_for_next(daily_miles, e_number_miles)
    
    e_number_km = calculate_eddington_number(daily_km)
    needed_km = calculate_needed_for_next(daily_km, e_number_km)
    
    print(f"\nYour Eddington Number (Miles) is: {e_number_miles}")
    print(f"(You have cycled {e_number_miles} miles on {e_number_miles} days)")
    print(f"To reach {e_number_miles + 1}, you need {needed_miles} more days of {e_number_miles + 1} miles or more.")
    
    print(f"\nYour Eddington Number (Km) is: {e_number_km}")
    print(f"(You have cycled {e_number_km} km on {e_number_km} days)")
    print(f"To reach {e_number_km + 1}, you need {needed_km} more days of {e_number_km + 1} km or more.")

if __name__ == "__main__":
    main()
