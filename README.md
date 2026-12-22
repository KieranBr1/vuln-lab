# vuln-lab
----- vuln-lab -----
This is my vulnerable web app for learning common web security flaws. Each challenge has a flag, comes with tiered hints and a walkthrough. It also has a secure version and a fix explained for each vulnerability. This is for educational use only.

----- Challenges -----
Challenge 1. Easy
Challenge 2. Medium
Challenge 3. Hard

Each challenge has a brief, a hint page, a walkthrough and a fix. Try to complete each challenge first with only the brief.
Do not check the source code nor the walkthrough or fix as these contain the flags/answers.

----- Setting up -----
You need to have Docker desktop running for one command set-up. Install from: https://www.docker.com/products/docker-desktop

Run the following lines in PowerShell or your command line:
git clone https://github.com/kieranbrookes07/vuln-lab.git
cd vuln-lab
docker compose up --build

The vulnerable lab can be accessed on your browser with URL: http://127.0.0.1:5000
The secure lab can be accessed on your browser with URL: http://127.0.0.1:5001

Stop running with Ctrl+C and then type into your command line:
docker compose down

Alternatively, without Docker run:
pip install -r requirements.txt
py app/app.py
py app_secure/app.py
(and if this doesn't work try python instead of py)


----- How to use -----
Set up as shown above
Open http://127.0.0.1:5000 in a private window (Ctrl+Shift+n)
Read challenge 1 brief and try the challenge, using hints if necessary
Once you've found the flag read the walkthrough and the fix.
Try the same attack on the secure version on http://127.0.0.1:5001
Repeat for all challenges

----- Limitations
-- Spoilers
The source code contains both the login details and the flags so this provides spoilers. Ensure you try the challenges before reading the code.

-- The secret key
The default secret key is visible in the repo. Anyone running the default setup could forge a session cookie. A real deployment must set secret key (SECRET_KEY) to a secure string. This can be done manually.

-- Not fixed in the secure version 
Passwords would need to be hashed instead of plaintext.
Login rate limiting would be necessary to prevent brute force attacks.
The app would need to be run over HTTPS for a secure cookie.
	* I may update the program in the future with additional exploit challenges based off these and their relevant fixes.

----- What I learned building this -----
Chained flaws - While testing, I found my SQL injection could access the flag for the IDOR challenge in two separate fashions (logging in but also by combining tables). Hence, I closed this by re-fetching the user with a parameterised query. This shows that vulnerabilities can stack and chain to form routes to access even more data. 
Flask and Docker - I learned some of the basics for these and feel more confident using them in the future.
Writing for beginners - Hints and walkthroughs are meant for users with very little technical knowledge and so I had to learn how to explain technical concepts simply.



  
