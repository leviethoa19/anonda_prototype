# Anonymous Dating App

This is an anonymous web dating application built with Python (Flask). 
This was intended to be an Android/IOS app using Flutter and Firebase. This website version project is just an MVP (Minimum Viable Product).
Users can: - Register anonymously with information such as age, occupation, interests, and a photo. 
           - Get randomly paired and chat anonymously. 
           - Calculate compatibility score based on age, occupation, and interests (match if \>70%). 
           - Manual Match: Both users must agree to view each other's information.
           - Another compatibility score factor is the length of the conversation and how well the convesation goes. However this feature is still being developed.

## How to run the project

1.  Install Python 3.12+.
2.  Install dependencies: `pip install -r Requirements.txt`.
3.  Run the server: `python app.py`.
4.  Access: http://127.0.0.1:5000.
5.  Test with two browser tabs (1 normal, 1 Incognito).

## Structure

-   `app.py`: Flask backend with routes (register, match, chat, pairing).
-   `templates/index.html`: Frontend HTML with form and chat.

## Technologies

-   Python, Flask
-   HTML, CSS, JavaScript

## Author

\[Le Viet Hoa\] 
