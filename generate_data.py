import os
import datetime
from fit_tool.fit_file_builder import FitFileBuilder
from fit_tool.profile.messages.file_id_message import FileIdMessage
from fit_tool.profile.messages.session_message import SessionMessage
from fit_tool.profile.profile_type import Sport, Manufacturer, FileType

def create_fit_file(filename, distance_meters, date_obj):
    """Creates a simple .fit file with a session message containing distance."""
    
    builder = FitFileBuilder(auto_define=True, min_string_size=50)

    # File ID message
    file_id_message = FileIdMessage()
    file_id_message.type = FileType.ACTIVITY
    file_id_message.manufacturer = Manufacturer.DEVELOPMENT
    file_id_message.product = 0
    file_id_message.serial_number = 0
    file_id_message.time_created = round(date_obj.timestamp() * 1000)
    builder.add(file_id_message)

    # Session message
    session_message = SessionMessage()
    session_message.start_time = round(date_obj.timestamp() * 1000)
    session_message.total_elapsed_time = 3600.0 # 1 hour
    session_message.total_timer_time = 3600.0
    session_message.total_distance = float(distance_meters)
    session_message.sport = Sport.CYCLING
    session_message.sub_sport = 0 # Generic
    builder.add(session_message)

    fit_file = builder.build()
    
    fit_file.to_file(filename)

def main():
    output_dir = "testdata"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    print(f"Generating test files in {output_dir}...")
    
    # Target Eddington Number (Miles) = 5
    # We need 5 rides >= 5 miles
    # 1 mile = 1609.34 meters
    
    base_date = datetime.datetime(2023, 1, 1, 12, 0, 0)
    
    # Generate 5 rides of 5.1 miles
    for i in range(5):
        dist_miles = 5.1
        dist_meters = dist_miles * 1609.34
        date = base_date + datetime.timedelta(days=i)
        filename = os.path.join(output_dir, f"ride_5miles_{i}.fit")
        create_fit_file(filename, dist_meters, date)
        print(f"Created {filename}: {dist_miles} miles")

    # Generate 1 ride of 4.9 miles (should not count for E=5)
    dist_miles = 4.9
    dist_meters = dist_miles * 1609.34
    date = base_date + datetime.timedelta(days=10)
    filename = os.path.join(output_dir, "ride_4.9miles.fit")
    create_fit_file(filename, dist_meters, date)
    print(f"Created {filename}: {dist_miles} miles")
    
    # Generate 1 ride of 100 miles (counts for E=5)
    dist_miles = 100.0
    dist_meters = dist_miles * 1609.34
    date = base_date + datetime.timedelta(days=11)
    filename = os.path.join(output_dir, "ride_100miles.fit")
    create_fit_file(filename, dist_meters, date)
    print(f"Created {filename}: {dist_miles} miles")

    # Total rides >= 5 miles: 5 (from first loop) + 1 (100 miles) = 6 rides
    # So E should be 6? 
    # Wait:
    # Rides: 5.1, 5.1, 5.1, 5.1, 5.1, 4.9, 100
    # Sorted: 100, 5.1, 5.1, 5.1, 5.1, 5.1, 4.9
    # i=0: 100 >= 1 (ok)
    # i=1: 5.1 >= 2 (ok)
    # i=2: 5.1 >= 3 (ok)
    # i=3: 5.1 >= 4 (ok)
    # i=4: 5.1 >= 5 (ok)
    # i=5: 5.1 >= 6 (No! 5.1 < 6)
    # So E should be 5.
    
    print("\nExpected Result:")
    print("Eddington Number (Miles) should be 5.")

if __name__ == "__main__":
    main()
