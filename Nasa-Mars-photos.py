from requests import get
from PIL import Image
from io import BytesIO
from menu import Menu
import sys

"""
Description: Assignment 2 Nasa-Mars-Photos app. To learn more about using API's, Data structures, Menus and photos
Author: Caden Jackson
Date: September 6th 2025
"""

API_KEY = "Y5l1RDCZsCbSOtjrwPak4Zk4vCvJhLqL3aSSehQ9"

# Creating Empty variables for use later
selected_rover = None
selected_date = None
photos = []
page = 0
per_page = 10

# Creates the function to exit the application
def exit_app():
    print("Thanks for using the NASA Mars Rover Photo App!")
    sys.exit()

# Creates a function that will display the requested image
def display_photo(url):
    img_resp = get(url)
    img = Image.open(BytesIO(img_resp.content))
    img.show()
    img.close()

# Creates a function that gathers all the available rovers
def get_rover_info():
    url = f"https://api.nasa.gov/mars-photos/api/v1/rovers?api_key={API_KEY}"
    res = get(url)
    if res.status_code != 200:
        print("Error fetching rover list.")
        return []
    return res.json()["rovers"]

# Gathers all the photos for the respective rover
def get_photos(rover, date):
    url = (
        f"https://api.nasa.gov/mars-photos/api/v1/rovers/{rover}/photos"
        f"?earth_date={date}&api_key={API_KEY}"
    )
    res = get(url)
    if res.status_code != 200:
        print("Error fetching photos.")
        return []
    return res.json()["photos"]

# Creates the main menu
def main_menu():
    menu = Menu(title="NASA Mars Rover Photo App")
    menu.set_options([
        ("Start", select_rover_menu),
        ("Exit", exit_app)
    ])
    menu.open()

# Creates the rover select menu, Displays the rovers and asks the user for input
def select_rover_menu():
    global selected_rover
    rovers = get_rover_info()
    if not rovers:
        print("No rovers available.")
        return

    rover_menu = Menu(title="Select a Mars Rover")

    options = []
    for rover in rovers:
        name = rover['name']
        landing = rover['landing_date']
        ending = rover['max_date']
        status = rover['status']
        label = (
            f"{name} (Active: {landing} to Present)"
            if status == 'active'
            else f"{name} (Mission: {landing} to {ending})"
        )
        options.append((label, lambda r=name: set_rover(r)))

    options.append(("Back to Main Menu", main_menu))
    options.append(("Exit", exit_app))
    rover_menu.set_options(options)
    rover_menu.open()

# Sets the global rover variable to the desired rover
def set_rover(rover):
    global selected_rover
    selected_rover = rover
    print(f"\nYou selected: {rover}")
    select_date_menu()

# Creates the select date menu
def select_date_menu():
    global selected_date
    date = input("\nEnter Earth date (YYYY-MM-DD) or 'back' to change rover: ").strip()
    if date.lower() == 'back':
        select_rover_menu()
        return
    if len(date) == 10 and date[4] == '-' and date[7] == '-':
        selected_date = date
        load_photos()
        show_photos_menu()
    else:
        print("Invalid date format.")
        select_date_menu()

# Loads the photos according to the selected date and time
def load_photos():
    global photos, selected_rover, selected_date, page
    photos = get_photos(selected_rover, selected_date)
    page = 0
    if not photos:
        print("No photos found for that date.")
        select_date_menu()

# Creates the photos menu
def show_photos_menu():
    global page, photos

    # Calculates how many pages and how many images per page
    total_pages = (len(photos) - 1) // per_page + 1
    start = page * per_page
    end = min(start + per_page, len(photos))
    page_photos = photos[start:end]

    # Displays photos & info
    photo_menu = Menu(title=f"Photos for {selected_rover} on {selected_date} (Page {page + 1} of {total_pages})")

    # Gives user option on what photo to open
    options = [
        (f"ID {photo['id']} | {photo['camera']['full_name']}", lambda p=photo: open_photo(p))
        for photo in page_photos
    ]

    if end < len(photos):
        options.append(("Next Page", next_page))
    if page > 0:
        options.append(("Previous Page", previous_page))

    options.extend([
        ("Change Date", select_date_menu),
        ("Change Rover", select_rover_menu),
        ("Exit", exit_app)
    ])

    photo_menu.set_options(options)
    photo_menu.open()

# Next page function
def next_page():
    global page
    page += 1
    show_photos_menu()

# Previous page Function
def previous_page():
    global page
    page -= 1
    show_photos_menu()

# code for the terminal when user opens a photo
def open_photo(photo):
    print(f"\nOpening photo ID {photo['id']} from {photo['camera']['full_name']}...")
    display_photo(photo["img_src"])
    input("Press Enter to return to photo menu...")
    show_photos_menu()

## Runs the app
if __name__ == "__main__":
    main_menu()
