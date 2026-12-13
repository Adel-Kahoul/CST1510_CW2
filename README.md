# COVID-19 Country Data App
A web app where you can register, log in and explore data from COVID-19 for countries all over the world
Made for CST1510.
**Data:** COVID-19 statistics by country from the disease.sh API, https://disease.sh/v3/covid-19/countries
## Run it

Install the packages:

    python -m pip install -r requirements.txt

Get the data from the API:

    python fetch_data.py

Put it in the database:

    python load_data.py

Start the app:

    streamlit run main.py

Then click Register to make an account and log in.

To run the tests:

    python -m pytest tests