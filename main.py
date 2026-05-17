# Final Project: Book Word Counter App
# Name: Tarannum Hossain
# Date: May 17, 2026
# Description: This is a Tkinter window program that downloads books from a URL link or looks up old title files from a database. Then it counts the words and prints the top 10 on the screen.

from tkinter import *
from tkinter import messagebox
import requests
import re
from collections import Counter
import database

# Common words to skip
STOP_WORDS = [
    'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', "you're", 
    "you've", "you'll", "you'd", 'your', 'yours', 'yourself', 'yourselves', 'he', 
    'him', 'his', 'himself', 'she', "she's", 'her', 'hers', 'herself', 'it', "it's", 
    'its', 'itself', 'they', 'them', 'their', 'theirs', 'themselves', 'what', 'which', 
    'who', 'whom', 'this', 'that', "that'll", 'these', 'those', 'am', 'is', 'are', 
    'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'having', 'do', 
    'does', 'did', 'doing', 'a', 'an', 'the', 'and', 'but', 'if', 'or', 'because', 
    'as', 'until', 'while', 'of', 'at', 'by', 'for', 'with', 'about', 'against', 
    'between', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 
    'to', 'from', 'up', 'down', 'in', 'out', 'on', 'off', 'over', 'under', 'again', 
    'further', 'then', 'once', 'here', 'there', 'when', 'where', 'why', 'how', 
    'all', 'any', 'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such', 
    'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 
    's', 't', 'll', 'can', 'will', 'just', 'don', "don't", 'should', "should've", 'now',
    'said', 'back', 'came', 'went', 'looked', 'thought', 'told', 'gave', 'project', 
    'gutenberg', 'ebook', 'upon', 'one', 'two', 'three', 'could', 'would', 'should',
    'them', 'also', 'many', 'must', 'into', 'made', 'like', 'little', 'shall', 'great',
    'man', 'time', 'good', 'see', 'never', 'much', 'old', 'know', 'now', 'come', 'day', 
    'away', 'way', 'didnt', 'didn', 'got', 'get', 'new', 'house', 'eyes', 'mr',
    'mrs', 'miss', 'car', 'go', 'room', 'going', 'well'
]

def search_click():
    # Grab the text out of the input box
    user_title = db_entry.get().strip()
    
    # Check if they left the search bar blank
    if user_title == "":
        messagebox.showwarning("Oops!", "Please type a title to search first!")
        return
        
    # Get the data from the database module
    results = database.get_book_data(user_title)
    
    # Clear out the text box entirely
    output.config(state=NORMAL)
    output.delete("1.0", END)
    
    # Check if the database had any data stored for that title
    if results:
        output.insert(END, "Book: " + user_title.upper() + "\n")
        for item in results:
            word = item[0]
            count = item[1]
            output.insert(END, word + " : " + str(count) + "\n")
    else:
        # Exact message format for when the file isn't found
        output.insert(END, "Book was not found\n")
        
    output.config(state=DISABLED)

def scrape_click():
    # Grab the link out of the url box
    user_url = url_entry.get().strip()
    
    # Error window if the box is totally empty
    if user_url == "":
        messagebox.showwarning("Oops!", "Please paste a link first!")
        return
        
    try:
        # Download the website text
        web_data = requests.get(user_url, timeout=10)
        web_data.raise_for_status()
        text = web_data.text
        
        # Split text into lines to look for the title tag line
        book_name = "Gutenberg Book"
        lines = text.split("\n")
        for line in lines:
            if line.startswith("Title:"):
                book_name = line.replace("Title:", "").strip()
                break
            
        # Switch letters to lowercase
        lower_text = text.lower()
        words = re.findall(r'\b[a-z]{2,}\b', lower_text)
        
        # Filter out everything that is in the stop words list
        cleaned_words = []
        for word in words:
            if word not in STOP_WORDS:
                cleaned_words.append(word)
                
        # Count the absolute most common words up to 10 items
        counts = Counter(cleaned_words)
        top_words = counts.most_common(10)
        
        # Stop if the book has no countable words
        if len(top_words) == 0:
            messagebox.showerror("Error", "Could not count any text values.")
            return
            
        # Send the clean data to the database module to save it
        database.save_book_data(book_name, top_words)
        
        # Clear text box and print out the new word counts line by line
        output.config(state=NORMAL)
        output.delete("1.0", END)
        output.insert(END, "Book: " + book_name + "\n")
        for item in top_words:
            word = item[0]
            count = item[1]
            output.insert(END, word + " : " + str(count) + "\n")
        output.config(state=DISABLED)
        
        messagebox.showinfo("Yay!", "Book processed and saved successfully!")
        
    except Exception as err:
        messagebox.showerror("Error", "Failed to read data link")

# --- Interface Setup ---
window = Tk()
window.title("Gutenberg Book Analyzer")
window.geometry("520x520")
window.configure(bg="pink")

# Make sure tables are ready to go
database.init_db()

# Section A: Database Search Area
lbl1 = Label(window, text="Search Saved Books:", bg="pink", fg="black", font=("Times New Roman", 12, "bold"))
lbl1.grid(row=0, column=0, sticky=W, padx=25, pady=(20, 2))

db_entry = Entry(window, width=45, font=("Times New Roman", 12), bg="white")
db_entry.grid(row=1, column=0, sticky=W, padx=25, pady=5)

btn_db = Button(window, text="SEARCH DATABASE", width=18, bg="hotpink", fg="white", font=("Times New Roman", 10, "bold"), command=search_click)
btn_db.grid(row=2, column=0, sticky=W, padx=25, pady=5)

# Section B: Web URL Downloader Area
lbl2 = Label(window, text="Search By URL:", bg="pink", fg="black", font=("Times New Roman", 12, "bold"))
lbl2.grid(row=3, column=0, sticky=W, padx=25, pady=(20, 2))

url_entry = Entry(window, width=45, font=("Times New Roman", 12), bg="white")
url_entry.grid(row=4, column=0, sticky=W, padx=25, pady=5)

btn_url = Button(window, text="SEARCH FOR URL", width=18, bg="hotpink", fg="white", font=("Times New Roman", 10, "bold"), command=scrape_click)
btn_url.grid(row=5, column=0, sticky=W, padx=25, pady=5)

# Section C: Screen Output Block
lbl3 = Label(window, text="Word Count Results:", bg="pink", fg="black", font=("Times New Roman", 12, "bold"))
lbl3.grid(row=6, column=0, sticky=W, padx=25, pady=(20, 2))
    
output = Text(window, width=50, height=10, font=("Times New Roman", 12), bg="white", fg="black", wrap=WORD, state=DISABLED)
output.grid(row=7, column=0, columnspan=2, sticky=W, padx=25, pady=5)

window.mainloop()
