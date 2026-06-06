## Project Overview
This project was created as a way of deeping my toes into the waters of AI but also as a way of introducing myself to the django library and it's capabilities. 
I remember taking a brief tutorial on the django library where we created an ML app for categorising flowers. We used the scikit-learn library (iris datatset) to train a model that classified flowers.

It was really fun so I wanted to create something using the Django library. But how I ended with this particular project was I learnt of the LSA Summarizer and I was really impressed with its speed and capabilities. Even with a potato PC like mine, it still manage to produce extremely decent results in milliseconds.

It dawned on me that I could build a simple project that implemented both ideas. I call it the AI Summarizer and Quiz Generator. Could it benefit from a better name, maybe, but this is the best I could come up with (I suck at naming things). 
It is used to summarize moderately long paragraphs of text and generate quizzes from the summaries if the user wishes.

Here are some screenshots 
![A screenshot of the homepage](pictures/Homepage.png)
![A screenshot of the summary page](pictures/Summarypage.png)
Forgive the boring background :)

## Tech Stack
- nltk 
- sumy
- scikit-learn
- django
- python-dotenv

## Prerequisites
Python3 or higher installed on your machine

## Installation & setup
### 1. Clone the repository
```bash 
git clone https://github.com/Brownomobola/quizproject.git
``` 
### 2. Navigate to the project directory using
```bash
cd quizproject
```
### 3. Create a virtual environment 
```bash
python -m venv {venv_name}
``` 
You might have to replace `python` with `python3` if you're using linux or WSL2 like me. Also, replace {venv_name} with the name you would like to give the virtual environment, I usually use `.venv`

### 4. Activate the virtual environment using 

**Mac/Linux/WSL2**
```bash
source .venv/bin/activate
```
**Windows**
```powershell
.venv\Scripts\activate
```
### 5. Install the dependencies 
```bash
pip install -r requirements.txt
``` 
### 6. Copy the environment variables file and fill with your values
```bash
cd quiz_project
cp .env.example .env
```
### 7. Generate a secret key and add it to your .env file 
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

## Running the Server
1. Ensure you are in the base directory, same directory as `manage.py`.
- ### Create the database tables
```bash
python manage.py migrate
```
- ### Start the  development server using 
```bash 
python manage.py runserver
``` 
Navigate to `http://localhost:8000` to use the application.

## Project Layout
```
quizproject/
├── quiz_project/        # Django project configuration (settings, urls, wsgi)
├── summarizer/          # Main application logic (models, views, urls)
├── templates/summarizer/  # HTML templates for each page
├── summarizer.py        # CLI usage
├── manage.py
└── requirements.txt
```

## CLI Usage
Run 
```bash
python summarizer.py
```
Copy the text you want to summarize and paste in the terminal as one line.

## License
This project is under the MIT License. See the [LICENSE](LICENSE) file for more details