from bs4 import BeautifulSoup
import requests
import pandas as pd
import smtplib
from email.message import EmailMessage
from datetime import date

def main():

    url = "https://www.shopwilsons.com/inventory.html?filterid=a2b1c6d13e111q0-10x0-0-0"
    response = requests.get(url)

    soup = BeautifulSoup(response.text, "html.parser")

    # Get title of search for verification
    searchTitle = soup.find(name="div", class_="makeModelYear").get_text()

    # Get links to car pages
    links = []
    carLink = soup.find_all(name="a", class_="carTitle shrink-grow")
    for link in carLink:
        links.append('https://www.shopwilsons.com' + link["href"])

    # Get car make
    makes = []
    carMake = soup.find_all(name="span", class_="divMake")
    for make in carMake:
        makes.append(make.get_text())

    # Get car model
    models = []
    carModelYear = soup.find_all(name="span", class_="divModelYear")
    for model in carModelYear:
        models.append(model.get_text())

    # Get car description
    descriptions = []
    carDescription = soup.find_all(name="span", class_="divTrim")
    for description in carDescription:
        descriptions.append(description.get_text())

    # Get stock #
    stocks = []
    carStock = soup.find_all(name="div", class_="divStockTextSelect")
    for stock in carStock:
        stocks.append(stock.get_text().split(" ")[1].split("V")[0])

    # Get VIN #
    vins = []
    for vin in carStock:
        vins.append(vin.get_text().split(" ")[2])

    # Get price
    prices = []
    carPrice = soup.find_all(name="span", class_="dollarsigned p-base")
    for price in carPrice:
        prices.append('$' + price.get_text())

    # Get kms
    kms = []
    carKms = soup.find_all(name="span", class_="s-km")
    for km in carKms:
        kms.append(km.get_text().split(" ")[0])

    # Get colour
    colours = []
    carColour = soup.find_all(name="span", class_="s-desc")
    for colour in carColour:
        colours.append(colour.get_text().split(":")[1].split(',')[0])

    # Create dataframe of all results
    df = pd.DataFrame()
    df['Make'] = makes
    df['Year & Model'] = models
    df['Description'] = descriptions
    df['Stock #'] = stocks
    df['Price'] = prices
    df['Kms'] = kms
    df['Colour'] = colours
    df['More Info'] = links

    # Clear shelf in case of version confusion
    # with shelve.open('cars') as shelf:
    #     shelf.clear()

    df = df.sort_values(by="Year & Model", ascending=False)

    # with shelve.open('cars') as shelf:
    #     try:
    #         old_data = shelf['cars']
    #         if old_data == links:
    #             check = "no new listings"
    #     except KeyError:
    #         shelf['cars'] = links
    #         check = "NEW CHANGES"

    # Send email
    def send_mail():
        with smtplib.SMTP("smtp.gmail.com", port=587) as connection:
            connection.starttls()
            connection.login(user="cam.python.test@gmail.com", password="zyvnmqcsbkgxqoao")
            html_content = (f"""<p>Hi Kait and Cam!<br><br>See below for all the Volkswagen Tiguans Wilson's has in stock today.<br></p>
                            {df.to_html(index=False).replace('<th>','<th style = "background-color: black; text-align:center; color:white">')}""")
            msg = EmailMessage()
            msg['Subject'] = f"{date.today()} - {searchTitle} - {len(links)} results!"
            msg['From'] = 'cam.python.test@gmail.com'
            msg['To'] = 'kaitbabin@gmail.com, cameron.hare.19@gmail.com'
            msg.set_content(html_content,subtype="html")
            connection.send_message(msg)

    send_mail()

from flask import Flask
import logging

app = Flask(__name__)

@app.route("/")
def run():
    logging.info("Trigger received")
    main()
    return "Success", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)