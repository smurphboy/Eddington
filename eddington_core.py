import fitparse
from datetime import datetime

def get_activity_data(file_path):
    """
    Parses a .fit file and returns the date and total distance in meters.
    Returns (date_obj, distance_meters) or None if failed/no data.
    """
    try:
        fitfile = fitparse.FitFile(file_path)
        
        # We look for the 'session' message which usually contains the summary
        for record in fitfile.get_messages('session'):
            # Get total distance (usually in meters)
            total_distance_meters = record.get_value('total_distance')
            timestamp = record.get_value('start_time')
            sport = record.get_value('sport')
            
            if sport != 'cycling':
                return None
            
            if total_distance_meters is not None and timestamp is not None:
                return timestamp.date(), total_distance_meters
                
    except Exception as e:
        # print(f"Error parsing {file_path}: {e}")
        return None

    return None

def calculate_eddington_number(daily_distances):
    """
    Calculates the Eddington number from a list of daily distances.
    """
    # Sort distances in descending order
    sorted_distances = sorted(daily_distances, reverse=True)
    
    e_num = 0
    for i, distance in enumerate(sorted_distances):
        # i+1 is the number of days with distance >= distance
        # We want the maximum E such that E days have >= E distance
        day_count = i + 1
        if distance >= day_count:
            e_num = day_count
        else:
            break
            
    return e_num

def calculate_needed_for_next(daily_distances, current_e):
    """
    Calculates how many more rides of distance >= (current_e + 1) are needed
    to reach the next Eddington number.
    """
    target_e = current_e + 1
    # Count how many days we already have with distance >= target_e
    count = sum(1 for d in daily_distances if d >= target_e)
    
    needed = target_e - count
    return max(0, needed)
